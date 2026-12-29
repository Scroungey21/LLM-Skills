# sound_lab.gd - The game's side of the sound lab: does what the mixer page beside it asks for.
# WHAT:      only in the web build with the custom feature "soundlab". The game plays its own sounds; the page sends
#            each changed mix and the settings, and can start the game over, play any event and press the test buttons
#            in ACTIONS. The page gets the sound table, the list of settings and the kind of place the player is in.
# TALKS TO:  mix_board.html (messages both ways), the sound player (ROWS, replace, climbs, space), the Events autoload
#            (signal sound), the game's restart. ROWS must be a var: replace() changes a row, and a const is read-only.
# ADD IT:    where the game starts:  if OS.has_feature("soundlab"): var lab := preload(".../sound_lab.gd").new();
#            lab.player = <the sound player>; add_child(lab)
# EDIT HERE: ACTIONS and press(), the shortcuts that take the owner straight to a sound.
extends Node

## The test buttons of the mixer's panel: what each one says, and what comes back when it is pressed.
## Examples: {label = "+100,000 coins", ask = "coins"}, {label = "Stone", ask = "ground", sound = "dig_stone"}.
const ACTIONS: Array[Dictionary] = []

var player: Node                   # the sound player (sound_player.gd): ROWS, replace, relevel, card, moving, space
var _heard: JavaScriptObject       # kept: without it the page's messages stop arriving
var _shown := {}                   # the place last told to the page


func _ready() -> void:
	_heard = JavaScriptBridge.create_callback(_on_message)
	JavaScriptBridge.get_interface("window").addEventListener("message", _heard)
	_tell({soundlab = "table", rows = player.ROWS, actions = ACTIONS, schema = player.space.schema()})


# The page hears where the player is, for tuning the surroundings.
func _process(_delta: float) -> void:
	if player.space.here != _shown:
		_shown = player.space.here.duplicate()
		_tell({soundlab = "here", type = _shown.type, family = _shown.family})


func _tell(message: Dictionary) -> void:
	JavaScriptBridge.eval("parent.postMessage(%s, location.origin)" % JSON.stringify(message))


func _on_message(arguments: Array) -> void:
	var message: JavaScriptObject = arguments[0]
	# Only from the page that this game is served beside.
	if message.origin != JavaScriptBridge.eval("location.origin") or not message.data is String:
		return
	var asked: Variant = JSON.parse_string(message.data)
	if asked is Dictionary:
		answer(asked)


## One thing the page asks for.
func answer(asked: Dictionary) -> void:
	match asked.get("ask"):
		"layers":
			player.replace(StringName(asked.mix), asked.layers.map(_layer))
		"level":
			player.relevel(StringName(asked.mix), asked.layers)
		"card":
			player.card(StringName(asked.mix), asked)
		"speed":
			player.moving(StringName(asked.mix), asked.value)
		"settings":
			player.space.apply(asked.values)
		"climb":
			player.climbs = asked.on
		"play":
			Events.sound.emit(StringName(asked.event), 0, 1.0)   # the game's own sound event
		"new":
			get_tree().reload_current_scene()                    # or the game's "new game", which also clears the save
		_:
			press(asked)


## A button of ACTIONS. Give coins, lay a material under the player, jump to a level: whatever makes a sound
## happen at once.
func press(asked: Dictionary) -> void:
	match asked.get("ask"):
		_:
			push_warning("sound lab: nothing does %s yet" % asked.get("ask"))


# A layer as the page renders it: {takes: [base 64], db, loud, loops, channels, delay}. db is the gain to play at,
# loud how loud that is heard.
func _layer(sent: Dictionary) -> Dictionary:
	return {takes = sent.takes.map(_stream.bind(sent.loops, int(sent.channels))), loud = sent.loud,
		recorded = sent.loud - sent.db, delay = sent.delay}


# A take the page rendered: 16 bit, 44.1 kHz, mono or stereo, in base 64.
func _stream(text: String, loops: bool, channels: int) -> AudioStreamWAV:
	var made := AudioStreamWAV.new()
	made.format = AudioStreamWAV.FORMAT_16_BITS
	made.mix_rate = 44100
	made.stereo = channels == 2
	made.data = Marshalls.base64_to_raw(text)
	if loops:
		made.loop_mode = AudioStreamWAV.LOOP_FORWARD
		made.loop_end = made.data.size() / (2 * channels)
	return made
