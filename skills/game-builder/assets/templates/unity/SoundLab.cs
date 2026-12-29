// SoundLab.cs - The game's side of the sound lab (Unity, WebGL): does what the mixer page beside it asks for.
// WHAT:      only in a WebGL build with the scripting define SOUNDLAB, where it adds itself. The game plays its own
//            sounds; the page sends each changed mix, and can start the game over, play any event and press the test
//            buttons of Actions. The page gets the list of events. Settings of the whole game's sound are not listed.
// TALKS TO:  mix_board.html (messages both ways, through SoundLab.jslib), SoundPlayer.cs.
// ADD IT:    Assets/Plugins/SoundLab.jslib, then build WebGL with SOUNDLAB into the folder sound_lab.py serves.
// EDIT HERE: Actions and Press(), the shortcuts that take the owner straight to a sound.
#if SOUNDLAB
using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.SceneManagement;
#pragma warning disable 0649   // fields that JsonUtility fills

public class SoundLab : MonoBehaviour
{
    // The test buttons of the mixer's panel, as JSON: {"label":"+100,000 coins","ask":"coins"}
    static readonly string[] Actions = { };

    [Serializable] class SentLayer { public string[] takes; public float db, loud, delay; public bool loops; public int channels; }
    [Serializable] class Asked
    {
        public string ask, mix, @event;
        public bool on;
        public float value, duck;
        public float[] pitch, gain;
        public SentLayer[] layers;
    }

    [DllImport("__Internal")] static extern void SoundLabListen(string gameObjectName);
    [DllImport("__Internal")] static extern void SoundLabTell(string json);

    // The samples of every layer the page sent: a later change of level alone builds the clips again from these.
    readonly Dictionary<string, List<SentLayer>> sent = new Dictionary<string, List<SentLayer>>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Add()
    {
        var lab = new GameObject("SoundLab");
        DontDestroyOnLoad(lab);
        lab.AddComponent<SoundLab>();
    }

    void Start()
    {
        SoundLabListen(gameObject.name);
        var rows = string.Join(",", SoundPlayer.Instance.Rows.Select(row => "\"" + row.Key + "\":{\"bed\":" + (row.Value.bed ? "true" : "false") + "}"));
        SoundLabTell("{\"soundlab\":\"table\",\"rows\":{" + rows + "},\"actions\":[" + string.Join(",", Actions) + "],\"schema\":[]}");
    }

    // One thing the page asks for (SoundLab.jslib sends it here).
    public void Answer(string json)
    {
        var asked = JsonUtility.FromJson<Asked>(json);
        var player = SoundPlayer.Instance;
        switch (asked.ask)
        {
            case "layers":
                sent[asked.mix] = asked.layers.ToList();
                player.Replace(asked.mix, sent[asked.mix].Select((layer, i) => Held(asked.mix, i, layer)).ToList());
                break;
            case "level":
                if (!sent.TryGetValue(asked.mix, out var had)) return;
                for (int i = 0; i < had.Count && i < asked.layers.Length; i++)
                {
                    had[i].db = asked.layers[i].db;
                    had[i].loud = asked.layers[i].loud;
                    had[i].delay = asked.layers[i].delay;
                }
                player.Replace(asked.mix, had.Select((layer, i) => Held(asked.mix, i, layer)).ToList());
                break;
            case "card":
                if (!player.Cards.TryGetValue(asked.mix, out var card)) return;
                if (asked.pitch != null && asked.pitch.Length == 2) card.pitch = asked.pitch;
                if (asked.gain != null && asked.gain.Length == 2) card.gain = asked.gain;
                if (json.Contains("\"duck\"")) card.duck = asked.duck;
                break;
            case "speed": player.Moving(asked.mix, asked.value); break;
            case "climb": player.climbs = asked.on; break;
            case "play": player.Play(asked.@event); break;
            case "new": SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex); break;
            case "settings": break;
            default: Press(asked.ask); break;
        }
    }

    // A button of Actions: give coins, lay a material under the player, jump to a level.
    void Press(string ask)
    {
        Debug.LogWarning("sound lab: nothing does " + ask + " yet");
    }

    // A layer as the page renders it: 16 bit takes at 44.1 kHz in base 64, db the gain to play them at. An AudioSource
    // cannot play louder than its clip, so gain above 0 dB goes into the samples.
    SoundPlayer.Held Held(string mix, int layer, SentLayer from)
    {
        float into = Mathf.Max(from.db, 0f), by = Mathf.Pow(10f, into / 20f);
        var clips = from.takes.Select((text, i) =>
        {
            var bytes = Convert.FromBase64String(text);
            var samples = new float[bytes.Length / 2];
            for (int n = 0; n < samples.Length; n++)
                samples[n] = Mathf.Clamp((short)(bytes[2 * n] | bytes[2 * n + 1] << 8) / 32768f * by, -1f, 1f);
            var clip = AudioClip.Create(mix + " " + layer + " " + i, samples.Length / from.channels, from.channels, 44100, false);
            clip.SetData(samples, 0);
            return clip;
        }).ToArray();
        return new SoundPlayer.Held { clips = clips, loud = from.loud, recorded = from.loud - (from.db - into), delay = from.delay };
    }
}
#endif
