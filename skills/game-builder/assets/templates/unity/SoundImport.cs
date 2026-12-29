// SoundImport.cs - Imports the mix's files as they sounded on the board. Goes under Assets/Editor.
// WHAT:      uncompressed, because compressed audio leaves a gap at the seam of a loop (in a web build most of all)
//            and changes what the owner tuned. Only long files (music) stay compressed.
// TALKS TO:  SoundPlayer.cs (the folder of the mix).
// EDIT HERE: LongBytes.
using System.IO;
using UnityEditor;
using UnityEngine;

public class SoundImport : AssetPostprocessor
{
    const long LongBytes = 1000000;       // a file on disk bigger than this is music: Vorbis at full quality

    void OnPreprocessAudio()
    {
        if (!assetPath.Contains("Resources/" + SoundPlayer.Folder + "/")) return;
        var importer = (AudioImporter)assetImporter;
        var settings = importer.defaultSampleSettings;
        bool isLong = new FileInfo(assetPath).Length > LongBytes;
        settings.loadType = isLong ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
        settings.compressionFormat = isLong ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.PCM;
        settings.quality = 1f;
        importer.defaultSampleSettings = settings;
    }
}
