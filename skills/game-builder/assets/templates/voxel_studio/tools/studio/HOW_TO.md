# The studio

An editor for the pictures and models of the game. Start it: double-click `_project\studio.cmd`.

It has three parts. Hold the mouse over a button to read what it does. `Help` shows all keys.
Everywhere: `Ctrl+Z` one step back, `Ctrl+Y` one step forward, `Ctrl+S` save. A star on a tab means that something is not saved.

## Scenes: banners, store pictures, logo

1. Choose the picture at the top left, or press `New`.
2. Click a thing and drag. `Move`, `Turn` and `Size` change what a drag does. Hold `Ctrl` for even steps.
3. Click a character again on one of its parts or on its tool. Now you pose that part.
4. On the right you change the face, the colours, the tool, and the size of the tool. The page `Picture` has the size, the view, the background, the title and the light.
5. Double-click a model at the bottom left to put it into the picture.
6. `Quick picture` shows a rough render and changes no file. `Final render` makes the finished picture. It asks before it writes over the old one.

The right mouse button lets you look around the scene. Press `C` to go back to the picture. `Use this view` gives the picture the view that you see.

A title can be a scene too (`title_scenes` in the config). If you change one, render it first and then the pictures that show it.

## Models: everything made of cubes

1. Choose a model on the left. The right mouse button turns it.
2. `Paint`, `Add` and `Remove` work on single cubes. Make the brush bigger on the right. `Both sides at once` does the same on the other side.
3. Take a colour with the picker, by its number, from the small squares, or with the pipette from anywhere on the screen.
4. `Save` keeps your change. `Apply to game` puts it into the game. `Original` takes it away again.

## Pictures: tiles, buttons, icons

Pencil, eraser, fill, line, box, and a frame to move pixels. `Side by side` on the right shows if the edges of a tile fit together.
`Save` writes the picture and the game shows it. `Original` takes the first picture back.

A picture that a script draws is drawn anew when that script runs, and your change is gone from it. Models keep their change if the script calls `_project\art\edits.py`.

## New files

When the project has a new model, picture or scene, the studio asks at the start if you want it. It remembers a no. The list is `registry.json`. Take a line out and it asks again.

## The files

| Files | What they are |
|---|---|
| `studio_config.json` | All of the game is in here: folders, characters and their parts, tools, colours, picture sizes, where Blender is. |
| `lettering.json` | The letters (A to Z) and looks of the title. |
| `registry.json` | The studio makes it. It is not part of the template. |
| `glb.gd`, `voxel_file.gd` | Read and write the models. |
| `_project\art\voxels.py`, `_project\art\edits.py` | Make models with Blender, and put painted changes on them when they are made anew. |
| `_project\studio.cmd` | Starts the studio. The line `GODOT` says where Godot is. |

It is tested with Godot 4.7 and Blender 5. Without Blender everything but `Quick picture` and `Final render` works. Leave `tools/*` out of every export of the game.
