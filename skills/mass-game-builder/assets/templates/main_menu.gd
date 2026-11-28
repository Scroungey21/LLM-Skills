# main_menu.gd - The first screen. Add the real buttons (Play / Host / Join / Quit) in main_menu.tscn and wire them here.
# WHAT:     start of the game.
# TALKS TO: State (resets it), and Net (online games) through the room screen.
# EDIT HERE: the buttons are Button nodes in main_menu.tscn; _ready() only connects them. ui/room/room.gd and ui/hud/hud.gd are the neighbouring screens.
extends Control


func _ready() -> void:
	State.reset()
	print("%s booted." % ProjectSettings.get_setting("application/config/name"))
