"""import_sounds.py - Brings the mix's files into an Unreal project, with each layer's level and looping set.

WHAT:      reads mix_table.json, written by apply_mix.py into a folder outside Content, and imports every file as a
           Sound Wave under MIX. The game plays a layer by picking one of its waves (name_0, name_1, ...) in a Sound
           Cue or MetaSound; engine, wind, ambience and music already loop. What a wave cannot hold (a layer's delay,
           the pitch and volume of a moving sound, how far music goes down under a voice) is printed, to be wired there.
TALKS TO:  apply_mix.py (the files and the table).
EDIT HERE: MIX.
usage: with the Python Editor Script Plugin on, in the editor (Tools > Execute Python Script) or
       UnrealEditor-Cmd.exe Game.uproject -run=pythonscript -script="import_sounds.py <folder of the mix>"
"""
import json
import sys
from pathlib import Path

import unreal

MIX = "/Game/Audio/Mix"


def imported(path):
    task = unreal.AssetImportTask()
    for name, value in (("filename", str(path)), ("destination_path", MIX), ("automated", True),
                        ("replace_existing", True), ("save", False)):
        task.set_editor_property(name, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    wave = unreal.EditorAssetLibrary.load_asset(f"{MIX}/{path.stem}")
    if wave is None:
        raise RuntimeError(f"{path.name} did not import")
    return wave


def main(folder):
    table = json.loads((folder / "mix_table.json").read_text(encoding="utf-8"))
    for name, layer in table["layers"].items():
        for file in layer["files"]:
            wave = imported(folder / file)
            wave.set_editor_property("volume", 10 ** ((layer["loud"] - layer["recorded"]) / 20))
            wave.set_editor_property("looping", layer.get("loop", False))
            unreal.EditorAssetLibrary.save_asset(f"{MIX}/{Path(file).stem}")
        if layer.get("delay"):
            unreal.log(f"sound mix: {name} waits {layer['delay']} s before it sounds")
    for name, card in table["cards"].items():
        numbers = {key: card[key] for key in ("pitch", "gain", "duck") if key in card}
        if numbers:
            unreal.log(f"sound mix: {name}: {numbers}")
    if table["unpicked"]:
        unreal.log_warning("sound mix: not picked by the owner: " + ", ".join(table["unpicked"]))


main(Path(sys.argv[1]).resolve())
