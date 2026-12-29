# sound_player.gd - The one place the game makes sound: the mix's files, how each event plays, loops, music, voice.
# WHAT:      loads what apply_mix.py wrote (mix_table.json and the files beside it). ROWS says how each event plays
#            (references/sound-mixing.md). Events.sound plays one; moving() follows a speed (engine, wind); a music
#            card goes round until stop(); a voice line turns the music down while it speaks.
# TALKS TO:  the Events autoload (signal sound), sound_space.gd beside this file (where a sound goes and how loud it
#            is), sound_lab.gd in the lab build.
# ADD IT:    one node, as an autoload or in the main scene. Set space.listener and space.ray for the surroundings.
# EDIT HERE: MIX, ROWS and the numbers below.
extends Node

const MIX := "res://audio/mix/"

## Sounds at the same time.
@export var voices := 16
@export var semitones_per_step := 0.15
@export var highest_pitch_step := 24
@export var quietest_decibels := -12.0       # how much softer the weakest hit of a by_strength row is
@export var random_decibels := 1.5
@export var pitch_spread := 0.4
@export var bed_hold_seconds := 0.3          # a bed goes on this long after its last call
@export var bed_fade_seconds := 0.6

## event -> how it plays. A row names `mix` (one layer of the mix, with the layers added to it on the board) or
## `card` (every layer of a card together). moving = true: the card's loops follow moving(). bed = true: a loop that
## lasts while the event keeps coming. The other keys: references/sound-mixing.md.
var ROWS := {
	# &"dig_soil": {mix = &"soil_body", gap = 40, most = 4, tail = &"dig_crumbs", tail_chance = 0.35},
	# &"crash": {card = &"crash", gap = 200},
	# &"engine": {card = &"engine", moving = true},
	# &"theme": {card = &"theme"},
}

var climbs := false                # pitch rises with `step` along a run (the mix says so)
var space: RefCounted
var takes := {}                    # mix -> {takes, loud, recorded, delay, at}
var extras := {}                   # mix -> [the same, of the layers added on the board]
var cards := {}                    # card -> {kind, layers, pitch, gain, duck}
var _voices: Array[AudioStreamPlayer] = []
var _twins: Array[AudioStreamPlayer] = []   # the same sound once more, to the reverb of the place
var _loops := {}                   # mix -> {voice, event, card, fade}
var _values := {}                  # moving card -> 0 (at rest) to 1 (full)
var _beds := {}                    # event -> seconds it still has
var _last := {}                    # event -> [msec, strength]
var _wait := {}                    # event -> calls to let pass (rows with `every`)
var _bags := {}                    # mix -> takes not yet played
var _ducked := 0.0                 # dB the music is turned down now
var _speaking := 0.0               # seconds a voice line still runs


func _ready() -> void:
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MIX + "mix_table.json"))
	for mix: String in table.layers:
		takes[StringName(mix)] = _read(table.layers[mix])
	for base: String in table.extras:
		extras[StringName(base)] = table.extras[base].map(func(name: String) -> Dictionary: return takes[StringName(name)])
	for name: String in table.cards:
		cards[StringName(name)] = table.cards[name]
	climbs = table.climbs
	set_voices(voices)
	space = preload("sound_space.gd").new(self)
	space.apply(table.settings)
	Events.sound.connect(play)


func _read(row: Dictionary) -> Dictionary:
	var streams: Array = row.files.map(func(file: String) -> AudioStream: return load(MIX + file))
	if row.get("loop", false):
		for stream: AudioStream in streams:
			if stream is AudioStreamOggVorbis:
				stream.loop = true
	return {takes = streams, loud = row.loud, recorded = row.recorded, delay = row.get("delay", 0.0), at = row.get("at", [0.0, 1.0])}


## One event of the game. step: how far along a run it is. strength: 0 to 1. spot: where it happens, null at the ears.
func play(event: StringName, step := 0, strength := 1.0, spot: Variant = null) -> void:
	var row: Dictionary = ROWS.get(event, {})
	if row.is_empty():
		return
	var card := StringName(row.get("card", &""))
	if row.get("moving", false):
		moving(card, _values.get(card, 0.5), event)
		return
	if row.get("bed", false) or cards.get(card, {}).get("kind", "") == "music":
		if row.get("bed", false):
			_beds[event] = bed_hold_seconds
		for mix: StringName in _mixes(row):
			_loop(mix, event, card)
		return
	var now := Time.get_ticks_msec()
	if _last.has(event) and now - _last[event][0] < row.get("gap", 0) and strength <= _last[event][1]:
		return
	if row.has("every"):
		var left: int = _wait.get(event, 0)
		_wait[event] = left - 1 if left > 0 else randi_range(row.every[0], row.every[1]) - 1
		if left > 0:
			return
	if _voices.filter(func(voice: AudioStreamPlayer) -> bool: return voice.playing and voice.get_meta(&"event", &"") == event).size() >= row.get("most", 16):
		return
	_last[event] = [now, strength]
	var later: float = randf_range(row.delay[0], row.delay[1]) if row.has("delay") else 0.0
	for mix: StringName in _mixes(row):
		for layer: Dictionary in [takes.get(mix, {})] + extras.get(mix, []):
			if not layer.get("takes", []).is_empty():
				_sound(event, row, mix, layer, step, strength, spot, later + layer.delay)
	if row.has("tail") and randf() <= row.get("tail_chance", 1.0):
		play(row.tail, step, strength, spot)


func _mixes(row: Dictionary) -> Array:
	if row.has("mix"):
		return [StringName(row.mix)]
	return cards.get(StringName(row.card), {}).get("layers", []).map(func(name: String) -> StringName: return StringName(name))


# Every take once, in a new order each round.
func _take(mix: StringName, streams: Array) -> AudioStream:
	var bag: Array = _bags.get(mix, [])
	if bag.is_empty() or bag.any(func(index: int) -> bool: return index >= streams.size()):
		bag = range(streams.size())
		bag.shuffle()
	var index: int = bag.pop_back()
	_bags[mix] = bag
	return streams[index]


func _sound(event: StringName, row: Dictionary, mix: StringName, layer: Dictionary, step: int, strength: float, spot: Variant, later: float) -> void:
	var at := -1
	for index in _voices.size():
		if not _voices[index].playing and not _voices[index].has_meta(&"held"):
			at = index
			break
	if at < 0:
		if not row.get("always", false):
			return
		at = randi() % _voices.size()
	var voice := _voices[at]
	var way: Dictionary = space.route(event, spot)
	var semitones: float = row.get("semitones", 0.0) + randf_range(-1.0, 1.0) * row.get("spread", pitch_spread)
	if climbs:
		semitones += mini(step, highest_pitch_step) * row.get("step", semitones_per_step)
	voice.stream = _take(mix, layer.takes)
	voice.pitch_scale = pow(2.0, semitones / 12.0)
	voice.bus = way.dry
	voice.volume_db = layer.loud - layer.recorded + space.level(event, layer) + way.level_db \
		- randf() * row.get("softer", random_decibels)
	if row.get("by_strength", false):
		voice.volume_db += lerpf(quietest_decibels, 0.0, clampf(strength, 0.0, 1.0))
	voice.set_meta(&"event", event)
	var twin := _twins[at]
	twin.stream = voice.stream
	twin.pitch_scale = voice.pitch_scale
	twin.volume_db = voice.volume_db + way.send_db
	twin.bus = way.wet if way.wet != &"" else &"Master"
	if _kind_of(mix) == "voice":
		_speaking = maxf(_speaking, later + voice.stream.get_length() / voice.pitch_scale)
	if later > 0.0:
		voice.set_meta(&"held", true)
		await get_tree().create_timer(later).timeout
		if not is_instance_valid(voice):
			return
		voice.remove_meta(&"held")
	voice.play()
	if way.wet != &"":
		twin.play()


func _kind_of(mix: StringName) -> String:
	for card: Dictionary in cards.values():
		if card.layers.has(String(mix)):
			return card.kind
	return ""


## A loop that follows a value from 0 to 1: engine revs, wind or tyre noise with speed. Call it as the value changes.
func moving(card: StringName, value: float, event := &"") -> void:
	_values[card] = clampf(value, 0.0, 1.0)
	for name: String in cards.get(card, {}).get("layers", []):
		_loop(StringName(name), event if event != &"" else card, card)


## Ends the loops of an event's row, or of a card: music, a moving sound.
func stop(event: StringName) -> void:
	for mix: StringName in _loops.keys():
		if _loops[mix].event == event or _loops[mix].card == event:
			_loops[mix].voice.queue_free()
			_loops.erase(mix)


func _loop(mix: StringName, event: StringName, card: StringName) -> void:
	if _loops.has(mix) or takes.get(mix, {}).get("takes", []).is_empty():
		return
	var voice := AudioStreamPlayer.new()
	voice.stream = takes[mix].takes[0]
	voice.bus = space.route(event).dry if ROWS.has(event) else &"Game"
	voice.volume_db = -80.0
	add_child(voice)
	voice.play()
	_loops[mix] = {voice = voice, event = event, card = card, fade = 0.0 if ROWS.get(event, {}).get("bed", false) else 1.0}


# How much of a loop is heard at `value`: all of it inside [from, to], crossfading over a tenth at each edge.
# The mixer page does the same (weight in mix_board_sound.js).
func _weight(value: float, at: Array) -> float:
	var rise := 1.0 if at[0] <= 0.0 else clampf((value - at[0]) * 10.0 + 0.5, 0.0, 1.0)
	var fall := 1.0 if at[1] >= 1.0 else clampf((at[1] - value) * 10.0 + 0.5, 0.0, 1.0)
	return sqrt(rise * fall)


func _process(delta: float) -> void:
	_speaking = maxf(0.0, _speaking - delta)
	var by := 0.0
	for card: Dictionary in cards.values():
		by = maxf(by, card.get("duck", 0.0))
	var want := -by if _speaking > 0.0 else 0.0
	_ducked = move_toward(_ducked, want, delta * (80.0 if want < _ducked else 20.0))
	for event: StringName in _beds.keys():
		_beds[event] -= minf(delta, 0.1)   # a hitch is not time without calls: one long frame must not end a bed
	for mix: StringName in _loops.keys():
		var loop: Dictionary = _loops[mix]
		var layer: Dictionary = takes[mix]
		var voice: AudioStreamPlayer = loop.voice
		var level: float = layer.loud - layer.recorded + space.get_value("sound.%s.trim_db" % loop.event) if ROWS.has(loop.event) \
			else layer.loud - layer.recorded
		var card: Dictionary = cards.get(loop.card, {})
		if card.get("kind", "") == "moving":
			var value: float = _values.get(loop.card, 0.0)
			voice.pitch_scale = pow(2.0, lerpf(card.pitch[0], card.pitch[1], value) / 12.0)
			level += lerpf(card.gain[0], card.gain[1], value) + linear_to_db(maxf(_weight(value, layer.at), 0.0001))
		elif card.get("kind", "") == "music":
			level += _ducked
		if ROWS.get(loop.event, {}).get("bed", false):
			var alive: bool = _beds.get(loop.event, 0.0) > 0.0
			loop.fade = move_toward(loop.fade, 1.0 if alive else 0.0, delta / bed_fade_seconds)
			level += linear_to_db(maxf(loop.fade, 0.0001))
			if loop.fade == 0.0 and not alive:
				voice.queue_free()
				_loops.erase(mix)
				continue
		voice.volume_db = level


func set_voices(count: int) -> void:
	for voice: AudioStreamPlayer in _voices + _twins:
		voice.queue_free()
	_voices.clear()
	_twins.clear()
	for index in count:
		for pool: Array[AudioStreamPlayer] in [_voices, _twins]:
			var voice := AudioStreamPlayer.new()
			add_child(voice)
			pool.append(voice)


# ---------- what the sound lab changes while the game runs ----------

## New takes for a layer, its added layers after it.
func replace(mix: StringName, layers: Array) -> void:
	layers[0].at = takes.get(mix, {}).get("at", [0.0, 1.0])
	takes[mix] = layers[0]
	extras[mix] = layers.slice(1)
	_bags.erase(mix)
	if _loops.has(mix):
		var loop: Dictionary = _loops[mix]
		loop.voice.queue_free()
		_loops.erase(mix)
		_loop(mix, loop.event, loop.card)


## Only louder, softer or later: [{db, loud, delay}], in the order of replace().
func relevel(mix: StringName, layers: Array) -> void:
	var held: Array = [takes[mix]] + extras.get(mix, [])
	for index in mini(held.size(), layers.size()):
		held[index].loud = layers[index].loud
		held[index].recorded = layers[index].loud - layers[index].db
		held[index].delay = layers[index].delay


## A card's own numbers: {pitch: [rest, full], gain: [rest, full]} of a moving card, {duck} of music.
func card(name: StringName, numbers: Dictionary) -> void:
	for key: String in ["pitch", "gain", "duck"]:
		if numbers.get(key) != null and cards.has(name):
			cards[name][key] = numbers[key]
