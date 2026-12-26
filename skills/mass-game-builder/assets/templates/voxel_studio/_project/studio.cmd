@echo off
rem studio.cmd - Starts the asset and scene editor. Double-click it.
rem WHAT:      opens tools\studio in a window of its own. It is a tool for making the game, not a part of the game.
rem            studio.cmd --render name_of_scene    makes finished pictures without a window to click
rem            studio.cmd --render all                            makes all of them
rem TALKS TO:  tools\studio\studio.tscn (Godot). Raw files go to temp\studio.
rem EDIT HERE: GODOT: where Godot is. An environment variable GODOT wins.
setlocal
if not defined GODOT set "GODOT=C:\Godot\Godot.exe"
cd /d "%~dp0.."
if not exist "%GODOT%" (
	echo Godot was not found: %GODOT%
	echo Set the environment variable GODOT, or change the line GODOT in _project\studio.cmd.
	pause
	exit /b 1
)
if not exist temp\studio\appdata mkdir temp\studio\appdata
set "TEMP=%CD%\temp\studio"
set "TMP=%TEMP%"
set "APPDATA=%TEMP%\appdata"
if /i "%~1"=="--render" (
	start "Studio" /wait /min "%GODOT%" --path "%CD%" --rendering-method forward_plus --audio-driver Dummy --log-file "%TEMP%\render.log" res://tools/studio/studio.tscn -- %*
	type "%TEMP%\render.log"
) else (
	start "Studio" "%GODOT%" --path "%CD%" --rendering-method forward_plus --audio-driver Dummy res://tools/studio/studio.tscn -- %*
)
