# sound_space.gd - How the whole game sounds: one equaliser and effect chain over everything, a loudness balancer,
#                  and reverb, echo and muffling that follow the place each sound comes from.
# WHAT:      every number of the game's sound is a row of schema() with its range and default. The mix board shows
#            that list as it is, and apply() takes the owner's changes. The sound player asks route() where a sound
#            goes and level() how much to level it (references/sound-mixing.md, section 4).
# TALKS TO:  the sound player (var ROWS, set_voices, its numbers in PLAYER_KEYS), the game's look around it (the
#            Callables below), the saved "settings" of the mix, sound_lab.gd.
# ADD IT:    space = preload(".../sound_space.gd").new(self)   # in the sound player
#            space.listener = ...; space.ray = ...; space.apply(saved_settings)
# EDIT HERE: GAME_SETTINGS (every audio number only this game has), PLACES, FAMILIES, SCREEN_SOUNDS.
extends RefCounted

## Where the ears are: () -> Vector2 (2D, in the game's units) or Vector3.
var listener: Callable
## One look around: (from, way, reach) -> {distance, family, sky}. distance = reach and family "" when nothing is
## hit, sky true when the ray leaves into the open. Without it there are no surroundings.
var ray: Callable
## Optional: (spot) -> "water", "room" or "", for places the rays cannot tell.
var kind: Callable
## Optional: (ear, spot) -> units of wall between them.
var between: Callable
## Optional: (spot) -> how deep, in units.
var depth: Callable
## Optional: (key, value), called for each GAME_SETTINGS row when the settings are applied.
var changed: Callable

## THIS GAME'S OWN AUDIO NUMBERS: [key, label, least, most, step, default]. Every one the game has goes here, so
## that the board can tune it: music crossfade, engine pitch per gear, footstep rate, duck under speech...
const GAME_SETTINGS := [
	# ["game.engine_pitch_per_gear", "Engine: pitch per gear (semitones)", 0.0, 12.0, 0.1, 3.0],
]
## Sounds that belong to the screen, not to the world: no place is put on them unless the owner asks for it.
const SCREEN_SOUNDS: Array[StringName] = [&"button", &"buy", &"hint"]
## What the walls are made of -> [reverb times, damping added].
const FAMILIES := {"stone": [1.2, -0.15], "earth": [0.7, 0.2], "sand": [0.45, 0.35], "wood": [0.8, 0.1], "metal": [1.3, -0.3]}
## The kinds of place, and what each does to a sound. Columns: SPACE_KEYS. An echo time of 0 is no echo.
const PLACES := {
	"open": [-60.0, 0.0, 0.2, 0.8, 1.0, 0.0, 20.0, 0.0, 0.0, -30.0, 0.0, -30.0],
	"tunnel": [-9.0, 0.7, 0.2, 0.7, 0.6, 0.2, 20.0, 0.25, 0.0, -30.0, 0.0, -30.0],
	"cave": [-7.0, 0.8, 0.55, 0.45, 1.0, 0.15, 40.0, 0.3, 0.0, -30.0, 0.0, -30.0],
	"cavern": [-6.0, 0.85, 0.85, 0.35, 1.0, 0.1, 70.0, 0.35, 330.0, -12.0, 610.0, -19.0],
	"room": [-12.0, 0.6, 0.3, 0.65, 0.8, 0.2, 20.0, 0.15, 0.0, -30.0, 0.0, -30.0],
	"water": [-10.0, 0.6, 0.4, 0.9, 1.0, 0.0, 30.0, 0.2, 0.0, -30.0, 0.0, -30.0],
}
const SPACE_KEYS := {"send_db": [-60.0, 6.0, 0.5], "wet": [0.0, 1.0, 0.01], "room_size": [0.0, 1.0, 0.01],
	"damping": [0.0, 1.0, 0.01], "spread": [0.0, 1.0, 0.01], "hipass": [0.0, 1.0, 0.01], "predelay_msec": [20.0, 500.0, 1.0],
	"predelay_feedback": [0.0, 0.98, 0.01], "echo_ms": [0.0, 1500.0, 1.0], "echo_db": [-60.0, 0.0, 0.5],
	"echo2_ms": [0.0, 1500.0, 1.0], "echo2_db": [-60.0, 0.0, 0.5]}
## The global chain, in the order the sound passes it. Property: [default, least, most, step].
const GLOBAL := {
	"highpass": ["AudioEffectHighPassFilter", {"cutoff_hz": [40.0, 10.0, 2000.0, 1.0], "resonance": [0.5, 0.0, 1.0, 0.01]}],
	"lowshelf": ["AudioEffectLowShelfFilter", {"cutoff_hz": [200.0, 20.0, 2000.0, 1.0], "gain": [1.0, 0.0, 4.0, 0.01]}],
	"eq": ["AudioEffectEQ21", {}],
	"highshelf": ["AudioEffectHighShelfFilter", {"cutoff_hz": [6000.0, 1000.0, 20000.0, 10.0], "gain": [1.0, 0.0, 4.0, 0.01]}],
	"lowpass": ["AudioEffectLowPassFilter", {"cutoff_hz": [20000.0, 200.0, 20500.0, 10.0], "resonance": [0.5, 0.0, 1.0, 0.01]}],
	"distortion": ["AudioEffectDistortion", {"mode": [0, 0, 4, 1], "pre_gain": [0.0, -60.0, 60.0, 0.5],
		"drive": [0.0, 0.0, 1.0, 0.01], "post_gain": [0.0, -80.0, 24.0, 0.5], "keep_hf_hz": [16000.0, 1.0, 20500.0, 10.0]}],
	"chorus": ["AudioEffectChorus", {"voice_count": [2, 1, 4, 1], "dry": [1.0, 0.0, 1.0, 0.01], "wet": [0.3, 0.0, 1.0, 0.01]}],
	"phaser": ["AudioEffectPhaser", {"range_min_hz": [440.0, 10.0, 10000.0, 1.0], "range_max_hz": [1600.0, 10.0, 10000.0, 1.0],
		"rate_hz": [0.5, 0.01, 20.0, 0.01], "feedback": [0.7, 0.1, 0.9, 0.01], "depth": [1.0, 0.1, 4.0, 0.01]}],
	"delay": ["AudioEffectDelay", {"dry": [1.0, 0.0, 1.0, 0.01], "tap1_delay_ms": [250.0, 0.0, 1500.0, 1.0],
		"tap1_level_db": [-12.0, -60.0, 0.0, 0.5], "tap1_pan": [0.2, -1.0, 1.0, 0.01], "tap2_delay_ms": [500.0, 0.0, 1500.0, 1.0],
		"tap2_level_db": [-18.0, -60.0, 0.0, 0.5], "tap2_pan": [-0.4, -1.0, 1.0, 0.01]}],
	"reverb": ["AudioEffectReverb", {"room_size": [0.4, 0.0, 1.0, 0.01], "damping": [0.5, 0.0, 1.0, 0.01],
		"spread": [1.0, 0.0, 1.0, 0.01], "hipass": [0.0, 0.0, 1.0, 0.01], "dry": [1.0, 0.0, 1.0, 0.01],
		"wet": [0.15, 0.0, 1.0, 0.01], "predelay_msec": [20.0, 20.0, 500.0, 1.0], "predelay_feedback": [0.2, 0.0, 0.98, 0.01]}],
	"stereo": ["AudioEffectStereoEnhance", {"pan_pullout": [1.0, 0.0, 4.0, 0.01], "time_pullout_ms": [0.0, 0.0, 50.0, 0.5],
		"surround": [0.0, 0.0, 1.0, 0.01]}],
	"compressor": ["AudioEffectCompressor", {"threshold": [-12.0, -60.0, 0.0, 0.5], "ratio": [3.0, 1.0, 48.0, 0.1],
		"attack_us": [20.0, 20.0, 2000.0, 1.0], "release_ms": [250.0, 20.0, 2000.0, 1.0], "gain": [0.0, -20.0, 20.0, 0.5],
		"mix": [1.0, 0.0, 1.0, 0.01]}],
}
## The centres of the 21 bands of the global equaliser.
const BANDS := [22, 32, 44, 63, 90, 125, 175, 250, 350, 500, 700, 1000, 1400, 2000, 2800, 4000, 5600, 8000, 11000, 16000, 22000]
## The play rules of a row the board may change: [default, least, most, step]. one value: a switch.
const ROW_KEYS := {"gap": [0, 0, 5000, 1], "most": [1, 1, 16, 1], "spread": [0.4, 0.0, 12.0, 0.05],
	"semitones": [0.0, -12.0, 12.0, 0.1], "step": [0.15, 0.0, 2.0, 0.01], "softer": [1.5, 0.0, 18.0, 0.5],
	"tail_chance": [1.0, 0.0, 1.0, 0.01], "always": [false], "by_strength": [false], "every_from": [0, 0, 20, 1],
	"every_to": [0, 0, 20, 1], "delay_from": [0.0, 0.0, 2.0, 0.01], "delay_to": [0.0, 0.0, 2.0, 0.01]}
## The sound player's exported numbers; those it does not have are left out.
const PLAYER_KEYS := {"semitones_per_step": [0.0, 2.0, 0.01], "highest_pitch_step": [0, 48, 1],
	"quietest_decibels": [-40.0, 0.0, 0.5], "random_decibels": [0.0, 12.0, 0.1], "pitch_spread": [0.0, 12.0, 0.05],
	"bed_hold_seconds": [0.0, 3.0, 0.05], "bed_fade_seconds": [0.05, 3.0, 0.05]}

## The owner's changes, key -> value; a key that is not here has its default.
var values := {}
## The kind of place around the listener, last heard, for the sound lab to show.
var here := {type = "open", family = "earth"}

## The rows and the player's numbers as written, kept once: a restart must not take changed ones for the defaults.
static var _written_rows := {}
static var _written_player := {}
static var _written_voices := 0

var _player: Node
var _defaults := {}
var _baseline := -20.0
var _loudness := {}  # stream -> its loudest 30 ms, dB
var _probed := {}    # coarse spot -> [until msec, what was found]


func _init(player: Node) -> void:
	_player = player
	if _written_rows.is_empty():
		_written_rows = player.ROWS.duplicate(true)
		for name: String in PLAYER_KEYS:
			if player.get(name) != null:
				_written_player[name] = player.get(name)
		_written_voices = player.get_child_count()
	var louds: Array = _written_rows.values().filter(func(row: Dictionary) -> bool: return row.has("loud")).map(
		func(row: Dictionary) -> float: return row.loud)
	louds.sort()
	if not louds.is_empty():
		_baseline = louds[louds.size() / 2]
	for group: Dictionary in schema():
		for row: Array in group.rows:
			_defaults[row[0]] = row[5]


func get_value(key: String) -> Variant:
	return values.get(key, _defaults.get(key))


## Every setting, grouped, for the mixer: {title, rows: [[key, label, least, most, step, default]]}.
func schema() -> Array:
	var groups := [{title = "Surroundings and balance: on or off", rows = [
		["global.on", "Whole-game equaliser and effects", 0, 1, 1, true],
		["balance.on", "Loudness balancer", 0, 1, 1, true],
		["space.on", "Reverb and echo from the surroundings", 0, 1, 1, true]]}]
	if not GAME_SETTINGS.is_empty():
		groups.append({title = "This game", rows = GAME_SETTINGS})
	groups.append({title = "Loudness balancer", rows = [
		["balance.strength", "Pull towards the usual loudness", 0.0, 1.0, 0.01, 0.6],
		["balance.offset_db", "Usual loudness, higher or lower (dB)", -12.0, 12.0, 0.5, 0.0],
		["balance.max_cut_db", "Most it may lower a sound (dB)", 0.0, 30.0, 0.5, 10.0],
		["balance.max_boost_db", "Most it may raise a quiet sound (dB)", 0.0, 18.0, 0.5, 0.0]]})
	groups.append({title = "Whole game: volume and limiter", rows = [
		["global.volume_db", "Volume of the whole game (dB)", -40.0, 12.0, 0.5, 0.0],
		["global.limiter.on", "Limiter", 0, 1, 1, true], ["global.limiter.pre_gain_db", "Limiter input (dB)", -12.0, 24.0, 0.5, 0.0],
		["global.limiter.ceiling_db", "Limiter ceiling (dB)", -24.0, 0.0, 0.1, -0.5],
		["global.limiter.release", "Limiter release (s)", 0.01, 3.0, 0.01, 0.1]]})
	for effect: String in GLOBAL:
		var rows := [["global.%s.on" % effect, "On", 0, 1, 1, false]]
		if effect == "eq":
			for band in BANDS.size():
				rows.append(["global.eq.%d" % band, "%d Hz" % BANDS[band], -24.0, 24.0, 0.5, 0.0])
		for property: String in GLOBAL[effect][1]:
			var limits: Array = GLOBAL[effect][1][property]
			rows.append(["global.%s.%s" % [effect, property], property.capitalize(), limits[1], limits[2], limits[3], limits[0]])
		groups.append({title = "Whole game: " + ("equaliser" if effect == "eq" else effect), rows = rows})
	groups.append({title = "Surroundings: how a place is told", rows = [
		["detect.rays", "Directions looked in", 4, 64, 1, 16], ["detect.reach", "How far it looks (units)", 2, 200, 1, 28],
		["detect.tunnel_below", "A tunnel when walls are nearer than (units)", 0.5, 50.0, 0.1, 3.2],
		["detect.cavern_above", "A cavern when walls are farther than (units)", 2.0, 150.0, 0.5, 11.0],
		["detect.open_share", "Open air when this share of it sees the sky", 0.0, 1.0, 0.01, 0.35],
		["detect.cell", "Looks again when the source moves (units)", 0.25, 20.0, 0.25, 3.0],
		["detect.refresh_ms", "Looks again after (ms)", 100, 2000, 50, 400],
		["space.amount", "All reverb and echo, more or less (dB)", -30.0, 12.0, 0.5, 0.0],
		["space.depth_db_per_100", "More reverb with depth, per 100 units (dB)", 0.0, 3.0, 0.05, 0.0],
		["space.depth_max_db", "Most depth adds (dB)", 0.0, 12.0, 0.5, 4.0]]})
	var made_of := []
	for family: String in FAMILIES:
		made_of.append(["space.%s.wet" % family, family.capitalize() + " around: reverb times", 0.0, 2.0, 0.01, FAMILIES[family][0]])
		made_of.append(["space.%s.damping" % family, family.capitalize() + " around: damping plus", -0.6, 0.6, 0.01, FAMILIES[family][1]])
	groups.append({title = "Surroundings: what the walls are made of", rows = made_of})
	for place: String in PLACES:
		var rows := []
		var at := 0
		for key: String in SPACE_KEYS:
			var limits: Array = SPACE_KEYS[key]
			rows.append(["space.%s.%s" % [place, key], key.capitalize(), limits[0], limits[1], limits[2], PLACES[place][at]])
			at += 1
		groups.append({title = "Place: " + place, rows = rows})
	groups.append({title = "Walls and distance", rows = [
		["wall.on", "Walls between muffle a sound", 0, 1, 1, true], ["wall.db_per_unit", "Each unit of wall (dB)", -6.0, 0.0, 0.1, -1.0],
		["wall.max_db", "Most a wall takes away (dB)", -40.0, 0.0, 0.5, -10.0], ["wall.muffle_from", "Muffled from this much wall (units)", 0.5, 30.0, 0.5, 3.0],
		["wall.muffle_hz", "Muffled: highest sound kept (Hz)", 200.0, 20500.0, 10.0, 1800.0],
		["water.muffle_hz", "Under water: highest sound kept (Hz)", 100.0, 20500.0, 10.0, 750.0],
		["distance.free", "Full volume up to (units)", 0, 200, 1, 8], ["distance.db_per_unit", "Then, per unit (dB)", -2.0, 0.0, 0.01, -0.2],
		["distance.max_db", "Most distance takes away (dB)", -40.0, 0.0, 0.5, -12.0]]})
	var rules := []
	if _player.has_method("set_voices"):
		rules.append(["player.voices", "Sounds at the same time", 2, 64, 1, _written_voices])
	for name: String in _written_player:
		var limits: Array = PLAYER_KEYS[name]
		rules.append(["player." + name, name.capitalize(), limits[0], limits[1], limits[2], _written_player[name]])
	groups.append({title = "All sounds: play rules", rows = rules})
	for event: StringName in _written_rows:
		var written: Dictionary = _written_rows[event]
		var rows := [["sound.%s.space" % event, "Takes the surroundings (0 to 1)", 0.0, 1.0, 0.05, 0.0 if event in SCREEN_SOUNDS else 1.0],
			["sound.%s.trim_db" % event, "Louder or softer (dB)", -30.0, 12.0, 0.5, 0.0],
			["sound.%s.balance" % event, "Loudness balancer for this sound", 0, 1, 1, not written.get("bed", false)]]
		for key: String in ROW_KEYS:
			var limits: Array = ROW_KEYS[key]
			var usual: Variant = written.get(key, _written_player.get("random_decibels" if key == "softer" else
				"pitch_spread" if key == "spread" else "", limits[0]))
			if key in ["every_from", "every_to"] and written.has("every"):
				usual = written.every[0 if key == "every_from" else 1]
			elif key in ["delay_from", "delay_to"] and written.has("delay") and written.delay is Array:
				usual = written.delay[0 if key == "delay_from" else 1]
			rows.append(["row.%s.%s" % [event, key], key.capitalize()]
				+ ([limits[1], limits[2], limits[3], usual] if limits.size() > 1 else [0, 1, 1, usual]))
		groups.append({title = "Sound: " + String(event).replace("_", " "), rows = rows})
	return groups


## The owner's settings, all at once: what is left out goes back to its default.
func apply(given: Dictionary) -> void:
	values = given.duplicate()
	for name: String in _written_player:
		_player.set(name, get_value("player." + name))
	if _player.has_method("set_voices"):
		_player.set_voices(get_value("player.voices"))
	for event: StringName in _written_rows:
		var row: Dictionary = _player.ROWS[event]
		var written: Dictionary = _written_rows[event]
		for key: String in ["gap", "most", "spread", "semitones", "step", "softer", "tail_chance", "always", "by_strength", "every", "delay"]:
			if written.has(key):
				row[key] = written[key]
			else:
				row.erase(key)
		for key: String in ROW_KEYS:
			var name := "row.%s.%s" % [event, key]
			if not values.has(name):
				continue
			if key.begins_with("every") or key.begins_with("delay"):
				var span := key.get_slice("_", 0)
				var from: float = get_value("row.%s.%s_from" % [event, span])
				var to: float = maxf(from, get_value("row.%s.%s_to" % [event, span]))
				if to > 0.0:
					row[span] = [int(from), int(to)] if span == "every" else [from, to]
				else:
					row.erase(span)
			else:
				row[key] = values[name]
	if changed.is_valid():
		for row: Array in GAME_SETTINGS:
			changed.call(row[0], get_value(row[0]))
	_probed.clear()
	_build()


# The buses anew, with the numbers as they are now.
func _build() -> void:
	for index in range(AudioServer.bus_count - 1, 0, -1):
		var name := AudioServer.get_bus_name(index)
		if name.begins_with("Space ") or name.begins_with("Muffle "):
			AudioServer.remove_bus(index)
	var game := _bus("Game", "Master")
	AudioServer.set_bus_volume_db(game, get_value("global.volume_db"))
	if get_value("global.on"):
		for effect: String in GLOBAL:
			if get_value("global.%s.on" % effect):
				AudioServer.add_bus_effect(game, _global_effect(effect))
	var limiter: AudioEffectHardLimiter = null
	for index in AudioServer.get_bus_effect_count(0):
		if AudioServer.get_bus_effect(0, index) is AudioEffectHardLimiter:
			limiter = AudioServer.get_bus_effect(0, index)
			AudioServer.set_bus_effect_enabled(0, index, get_value("global.limiter.on"))
	if limiter == null and get_value("global.limiter.on"):
		limiter = AudioEffectHardLimiter.new()
		AudioServer.add_bus_effect(0, limiter)
	if limiter:
		limiter.pre_gain_db = get_value("global.limiter.pre_gain_db")
		limiter.ceiling_db = get_value("global.limiter.ceiling_db")
		limiter.release = get_value("global.limiter.release")


func _global_effect(effect: String) -> AudioEffect:
	var made: AudioEffect = ClassDB.instantiate(GLOBAL[effect][0])
	if effect == "eq":
		for band in BANDS.size():
			(made as AudioEffectEQ21).set_band_gain_db(band, get_value("global.eq.%d" % band))
	for property: String in GLOBAL[effect][1]:
		made.set(property, get_value("global.%s.%s" % [effect, property]))
	if effect == "delay":
		made.set(&"tap1_active", true)
		made.set(&"tap2_active", true)
		made.set(&"feedback_active", false)
	return made


# The bus of this name, emptied; made when missing.
func _bus(name: String, to: String) -> int:
	var index := AudioServer.get_bus_index(name)
	if index < 0:
		AudioServer.add_bus()
		index = AudioServer.bus_count - 1
		AudioServer.set_bus_name(index, name)
		AudioServer.set_bus_send(index, to)
	else:
		for effect in range(AudioServer.get_bus_effect_count(index) - 1, -1, -1):
			AudioServer.remove_bus_effect(index, effect)
	return index


func _muffle_bus(why: String) -> StringName:
	var name := "Muffle " + why
	if AudioServer.get_bus_index(name) < 0:
		var filter := AudioEffectLowPassFilter.new()
		filter.cutoff_hz = get_value("water.muffle_hz" if why == "water" else "wall.muffle_hz")
		AudioServer.add_bus_effect(_bus(name, "Game"), filter)
	return name


# Only what comes back from the walls: the direct sound goes its own way (dry).
func _space_bus(place: String, family: String) -> StringName:
	var name := "Space %s %s" % [place, family]
	if AudioServer.get_bus_index(name) < 0:
		var index := _bus(name, "Game")
		var reverb := AudioEffectReverb.new()
		for key: String in ["room_size", "spread", "hipass", "predelay_msec", "predelay_feedback"]:
			reverb.set(key, get_value("space.%s.%s" % [place, key]))
		reverb.damping = clampf(get_value("space.%s.damping" % place) + get_value("space.%s.damping" % family), 0.0, 1.0)
		reverb.wet = clampf(get_value("space.%s.wet" % place) * get_value("space.%s.wet" % family), 0.0, 1.0)
		reverb.dry = 0.0
		AudioServer.add_bus_effect(index, reverb)
		if get_value("space.%s.echo_ms" % place) > 0.0:
			var echo := AudioEffectDelay.new()
			echo.feedback_active = false
			echo.tap1_delay_ms = get_value("space.%s.echo_ms" % place)
			echo.tap1_level_db = get_value("space.%s.echo_db" % place)
			echo.tap2_active = get_value("space.%s.echo2_ms" % place) > 0.0
			echo.tap2_delay_ms = get_value("space.%s.echo2_ms" % place)
			echo.tap2_level_db = get_value("space.%s.echo2_db" % place)
			AudioServer.add_bus_effect(index, echo)
	return name


## Where a sound goes now: {dry, wet ("" for none), send_db, level_db}. `spot`: where it happens, or null for
## where the listener is.
func route(event: StringName, spot: Variant = null) -> Dictionary:
	var way := {dry = &"Game", wet = &"", send_db = 0.0, level_db = 0.0}
	var share: float = get_value("sound.%s.space" % event)
	if not get_value("space.on") or share <= 0.0 or not ray.is_valid() or not listener.is_valid():
		return way
	var ear: Variant = listener.call()
	var from: Variant = ear if spot == null else spot
	var found := probe(from)
	if spot == null:
		here = found
	var send: float = get_value("space.%s.send_db" % found.type)
	if send > -60.0:
		way.wet = _space_bus(found.type, found.family)
		way.send_db = send + get_value("space.amount") + linear_to_db(share)
		if depth.is_valid():
			way.send_db += minf(get_value("space.depth_max_db"),
				maxf(0.0, depth.call(from)) / 100.0 * get_value("space.depth_db_per_100"))
	if found.type == "water":
		way.dry = _muffle_bus("water")
	if spot != null:
		var far := maxf(0.0, ear.distance_to(from) - get_value("distance.free"))
		way.level_db = maxf(get_value("distance.max_db"), far * get_value("distance.db_per_unit"))
		if get_value("wall.on") and between.is_valid():
			var wall: float = between.call(ear, from)
			way.level_db += maxf(get_value("wall.max_db"), wall * get_value("wall.db_per_unit"))
			if wall >= get_value("wall.muffle_from"):
				way.dry = _muffle_bus("wall")
	return way


## What kind of place a spot is: {type, family}.
func probe(spot: Variant) -> Dictionary:
	var cell: float = get_value("detect.cell")
	var key: Variant = (spot / cell).floor()
	var now := Time.get_ticks_msec()
	if _probed.has(key) and _probed[key][0] > now:
		return _probed[key][1]
	var rays: int = get_value("detect.rays")
	var reach: float = get_value("detect.reach")
	var total := 0.0
	var walls := {}  # family -> hits
	var sky := 0
	for index in rays:
		var seen: Dictionary = ray.call(spot, _way(spot, index, rays), reach)
		total += seen.distance
		if seen.sky:
			sky += 1
		elif seen.family != "":
			walls[seen.family] = walls.get(seen.family, 0) + 1
	var most := "earth"
	for family: String in walls:
		if FAMILIES.has(family) and walls[family] > walls.get(most, 0):
			most = family
	var found := {type = "cave", family = most}
	var told: String = kind.call(spot) if kind.is_valid() else ""
	if told != "":
		found.type = told
	elif float(sky) / rays >= get_value("detect.open_share"):
		found.type = "open"
	elif total / rays < get_value("detect.tunnel_below"):
		found.type = "tunnel"
	elif total / rays > get_value("detect.cavern_above"):
		found.type = "cavern"
	_probed[key] = [now + int(get_value("detect.refresh_ms")), found]
	return found


# Direction `index` of `rays`: round the circle in 2D, over the sphere in 3D.
func _way(spot: Variant, index: int, rays: int) -> Variant:
	if spot is Vector2:
		return Vector2.from_angle(TAU * (index + 0.5) / rays)
	var up := 1.0 - 2.0 * (index + 0.5) / rays
	var turn := 2.399963 * index  # the golden angle spreads them evenly
	return Vector3(cos(turn), 0.0, sin(turn)) * sqrt(1.0 - up * up) + Vector3(0.0, up, 0.0)


## dB to add to a take so that it sounds about as loud as the game's usual sound.
func level(event: StringName, layer: Dictionary, stream: AudioStream) -> float:
	var trim: float = get_value("sound.%s.trim_db" % event)
	if not get_value("balance.on") or not get_value("sound.%s.balance" % event):
		return trim
	# A take of the game says how loud it is heard; one the sound lab sends is measured.
	var heard: float = layer.loud
	if layer.recorded == 0.0 and stream is AudioStreamWAV:
		heard += loudness(stream as AudioStreamWAV)
	if heard < -60.0:  # silence, or next to it, is not raised
		return trim
	var wanted: float = _baseline + get_value("balance.offset_db")
	return trim + clampf((wanted - heard) * get_value("balance.strength"),
		-get_value("balance.max_cut_db"), get_value("balance.max_boost_db"))


## The loudest 30 ms of a 16 bit take, in dB below full scale.
func loudness(stream: AudioStreamWAV) -> float:
	if not _loudness.has(stream):
		var data := stream.data
		var window := int(stream.mix_rate * 0.03)
		var most := 1e-9
		var sum := 0.0
		var count := 0
		for at in range(0, data.size() - 1, 4 if stream.stereo else 2):
			var x := data.decode_s16(at) / 32768.0
			sum += x * x
			count += 1
			if count == window:
				most = maxf(most, sum / window)
				sum = 0.0
				count = 0
		if count > 0:
			most = maxf(most, sum / window)
		_loudness[stream] = 10.0 * log(most) / log(10.0)
	return _loudness[stream]
