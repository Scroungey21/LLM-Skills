// SoundPlayer.cs - The one place the game makes sound: the mix's files, how each event plays, loops, music, voice.
// WHAT:      loads what apply_mix.py --unity wrote (mix_table.json and the files beside it, under Resources). Rows says
//            how each event plays (references/sound-mixing.md). SoundPlayer.Instance.Play("dig_soil") plays one;
//            Moving() follows a speed (engine, wind); a music card goes round until Stop(); a voice line turns the
//            music down while it speaks. Rooms, reverb and the mixer are Unity's own: none of that is here.
// TALKS TO:  SoundLab.cs in the lab build.
// ADD IT:    one GameObject with this component, in the first scene.
// EDIT HERE: Folder, Rows and the numbers below.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
#pragma warning disable 0649   // fields that JsonUtility fills

public class SoundPlayer : MonoBehaviour
{
    public const string Folder = "Audio/Mix";     // under a Resources folder

    // A row names mix (one layer, with the layers added to it on the board) or card (every layer of a card).
    // moving: the card's loops follow Moving(). bed: a loop that lasts while the event keeps coming. gap is in
    // milliseconds, delay in seconds. The other fields: references/sound-mixing.md.
    public class Row
    {
        public string mix, card, tail;
        public int gap, most = 16;
        public float tailChance = 1f, semitones;
        public float? step, spread, softer;
        public Vector2 delay;
        public Vector2Int every;
        public bool byStrength, bed, always, moving;
    }

    public readonly Dictionary<string, Row> Rows = new Dictionary<string, Row>
    {
        // ["dig_soil"] = new Row { mix = "soil_body", gap = 40, most = 4, tail = "dig_crumbs", tailChance = 0.35f },
        // ["engine"] = new Row { card = "engine", moving = true },
        // ["theme"] = new Row { card = "theme" },
    };

    public int voices = 16;                       // sounds at the same time
    public float semitonesPerStep = 0.15f;
    public int highestPitchStep = 24;
    public float quietestDecibels = -12f;         // how much softer the weakest hit of a byStrength row is
    public float randomDecibels = 1.5f;
    public float pitchSpread = 0.4f;
    public float bedHoldSeconds = 0.3f, bedFadeSeconds = 0.6f;

    public static SoundPlayer Instance { get; private set; }

    public class Held { public AudioClip[] clips; public float loud, recorded, delay; public float[] at = { 0f, 1f }; }
    public class Card { public string kind; public List<string> layers; public float[] pitch, gain; public float duck; }

    [Serializable] class LayerData { public string name; public string[] files; public float loud, recorded, delay; public float[] at; }
    [Serializable] class ExtraData { public string @base; public string[] names; }
    [Serializable] class CardData { public string name, kind; public string[] layers; public float[] pitch, gain; public float duck; }
    [Serializable] class Table { public LayerData[] layers; public ExtraData[] extras; public CardData[] cards; public bool climbs; }

    class Loop { public AudioSource source; public string rowName, card; public float fade; }

    public readonly Dictionary<string, Held> Takes = new Dictionary<string, Held>();
    public readonly Dictionary<string, List<Held>> Extras = new Dictionary<string, List<Held>>();
    public readonly Dictionary<string, Card> Cards = new Dictionary<string, Card>();
    public bool climbs;

    readonly List<AudioSource> sources = new List<AudioSource>();
    readonly Dictionary<AudioSource, string> playingRow = new Dictionary<AudioSource, string>();
    readonly Dictionary<string, Loop> loops = new Dictionary<string, Loop>();
    readonly Dictionary<string, float> values = new Dictionary<string, float>();   // moving card -> 0 rest to 1 full
    readonly Dictionary<string, float> beds = new Dictionary<string, float>();     // event -> seconds it still has
    readonly Dictionary<string, (float time, float strength)> last = new Dictionary<string, (float, float)>();
    readonly Dictionary<string, int> wait = new Dictionary<string, int>();         // event -> calls to let pass
    readonly Dictionary<string, List<int>> bags = new Dictionary<string, List<int>>();
    float ducked, speaking;

    void Awake()
    {
        Instance = this;
        var table = JsonUtility.FromJson<Table>(Resources.Load<TextAsset>(Folder + "/mix_table").text);
        foreach (var layer in table.layers)
            Takes[layer.name] = new Held
            {
                clips = layer.files.Select(file => Resources.Load<AudioClip>(Folder + "/" + file)).ToArray(),
                loud = layer.loud, recorded = layer.recorded, delay = layer.delay,
                at = layer.at != null && layer.at.Length == 2 ? layer.at : new[] { 0f, 1f },
            };
        foreach (var extra in table.extras) Extras[extra.@base] = extra.names.Select(name => Takes[name]).ToList();
        foreach (var card in table.cards)
            Cards[card.name] = new Card { kind = card.kind, layers = card.layers.ToList(), pitch = card.pitch, gain = card.gain, duck = card.duck };
        climbs = table.climbs;
        SetVoices(voices);
    }

    /// One event of the game. step: how far along a run it is. strength: 0 to 1. spot: where it happens, none at the ears.
    public void Play(string rowName, int step = 0, float strength = 1f, Vector3? spot = null)
    {
        if (!Rows.TryGetValue(rowName, out var row)) return;
        if (row.moving) { Moving(row.card, values.TryGetValue(row.card, out var held) ? held : 0.5f, rowName); return; }
        if (row.bed || (row.card != null && Cards.TryGetValue(row.card, out var its) && its.kind == "music"))
        {
            if (row.bed) beds[rowName] = bedHoldSeconds;
            foreach (var mix in MixesOf(row)) StartLoop(mix, rowName, row.card);
            return;
        }
        float now = Time.unscaledTime;
        if (last.TryGetValue(rowName, out var before) && now - before.time < row.gap / 1000f && strength <= before.strength) return;
        if (row.every.y > 0)
        {
            wait.TryGetValue(rowName, out var left);
            wait[rowName] = left > 0 ? left - 1 : UnityEngine.Random.Range(row.every.x, row.every.y + 1) - 1;
            if (left > 0) return;
        }
        if (sources.Count(source => source.isPlaying && playingRow.TryGetValue(source, out var of) && of == rowName) >= row.most) return;
        last[rowName] = (now, strength);
        float later = UnityEngine.Random.Range(row.delay.x, row.delay.y);
        foreach (var mix in MixesOf(row))
        {
            var layers = new List<Held>();
            if (Takes.TryGetValue(mix, out var own)) layers.Add(own);
            if (Extras.TryGetValue(mix, out var added)) layers.AddRange(added);
            foreach (var layer in layers)
                if (layer.clips.Length > 0) Sound(rowName, row, mix, layer, step, strength, spot, later + layer.delay);
        }
        if (row.tail != null && UnityEngine.Random.value <= row.tailChance) Play(row.tail, step, strength, spot);
    }

    IEnumerable<string> MixesOf(Row row)
    {
        if (row.mix != null) return new[] { row.mix };
        return row.card != null && Cards.TryGetValue(row.card, out var card) ? card.layers : Enumerable.Empty<string>();
    }

    // Every take once, in a new order each round.
    AudioClip Take(string mix, AudioClip[] clips)
    {
        if (!bags.TryGetValue(mix, out var bag) || bag.Count == 0 || bag.Any(index => index >= clips.Length))
            bags[mix] = bag = Enumerable.Range(0, clips.Length).OrderBy(_ => UnityEngine.Random.value).ToList();
        int next = bag[bag.Count - 1];
        bag.RemoveAt(bag.Count - 1);
        return clips[next];
    }

    static float Linear(float decibels) => Mathf.Min(1f, Mathf.Pow(10f, decibels / 20f));

    void Sound(string rowName, Row row, string mix, Held layer, int step, float strength, Vector3? spot, float later)
    {
        var source = sources.FirstOrDefault(one => !one.isPlaying);
        if (source == null)
        {
            if (!row.always) return;
            source = sources[UnityEngine.Random.Range(0, sources.Count)];
        }
        float semitones = row.semitones + UnityEngine.Random.Range(-1f, 1f) * (row.spread ?? pitchSpread);
        if (climbs) semitones += Mathf.Min(step, highestPitchStep) * (row.step ?? semitonesPerStep);
        float level = layer.loud - layer.recorded - UnityEngine.Random.value * (row.softer ?? randomDecibels);
        if (row.byStrength) level += Mathf.Lerp(quietestDecibels, 0f, Mathf.Clamp01(strength));
        source.clip = Take(mix, layer.clips);
        source.pitch = Mathf.Pow(2f, semitones / 12f);
        source.volume = Linear(level);
        source.spatialBlend = spot.HasValue ? 1f : 0f;
        if (spot.HasValue) source.transform.position = spot.Value;
        playingRow[source] = rowName;
        if (Cards.Values.Any(card => card.kind == "voice" && card.layers.Contains(mix)))
            speaking = Mathf.Max(speaking, later + source.clip.length / source.pitch);
        if (later > 0f) source.PlayDelayed(later); else source.Play();
    }

    /// A loop that follows a value from 0 to 1: engine revs, wind or tyre noise with speed. Call it as the value changes.
    public void Moving(string card, float value, string rowName = null)
    {
        values[card] = Mathf.Clamp01(value);
        if (!Cards.TryGetValue(card, out var its)) return;
        foreach (var mix in its.layers) StartLoop(mix, rowName ?? card, card);
    }

    /// Ends the loops of an event's row, or of a card: music, a moving sound.
    public void Stop(string name)
    {
        foreach (var mix in loops.Keys.ToList())
            if (loops[mix].rowName == name || loops[mix].card == name) EndLoop(mix);
    }

    public bool Looping(string mix) => loops.ContainsKey(mix);
    public AudioSource LoopSource(string mix) => loops.TryGetValue(mix, out var loop) ? loop.source : null;

    void StartLoop(string mix, string rowName, string card)
    {
        if (loops.ContainsKey(mix) || !Takes.TryGetValue(mix, out var layer) || layer.clips.Length == 0) return;
        var source = NewSource(mix);
        source.clip = layer.clips[0];
        source.loop = true;
        source.volume = 0f;
        source.Play();
        loops[mix] = new Loop { source = source, rowName = rowName, card = card, fade = Rows.TryGetValue(rowName, out var row) && row.bed ? 0f : 1f };
    }

    void EndLoop(string mix)
    {
        Destroy(loops[mix].source.gameObject);
        loops.Remove(mix);
    }

    // How much of a loop is heard at `value`: all of it inside [from, to], crossfading over a tenth at each edge.
    // The mixer page does the same (weight in mix_board_sound.js).
    static float Weight(float value, float[] at)
    {
        float rise = at[0] <= 0f ? 1f : Mathf.Clamp01((value - at[0]) * 10f + 0.5f);
        float fall = at[1] >= 1f ? 1f : Mathf.Clamp01((at[1] - value) * 10f + 0.5f);
        return Mathf.Sqrt(rise * fall);
    }

    void Update() => Tick(Time.unscaledDeltaTime);

    public void Tick(float delta)
    {
        speaking = Mathf.Max(0f, speaking - delta);
        float by = Cards.Values.Max(card => (float?)card.duck) ?? 0f;
        float want = speaking > 0f ? -by : 0f;
        ducked = Mathf.MoveTowards(ducked, want, delta * (want < ducked ? 80f : 20f));
        // A hitch is not time without calls: one long frame must not end a bed.
        foreach (var rowName in beds.Keys.ToList()) beds[rowName] -= Mathf.Min(delta, 0.1f);
        foreach (var mix in loops.Keys.ToList())
        {
            var loop = loops[mix];
            var layer = Takes[mix];
            float level = layer.loud - layer.recorded, gate = 1f;
            Cards.TryGetValue(loop.card ?? "", out var card);
            if (card != null && card.kind == "moving")
            {
                values.TryGetValue(loop.card, out var value);
                if (card.pitch != null && card.pitch.Length == 2) loop.source.pitch = Mathf.Pow(2f, Mathf.Lerp(card.pitch[0], card.pitch[1], value) / 12f);
                if (card.gain != null && card.gain.Length == 2) level += Mathf.Lerp(card.gain[0], card.gain[1], value);
                gate = Weight(value, layer.at);
            }
            else if (card != null && card.kind == "music") level += ducked;
            if (Rows.TryGetValue(loop.rowName, out var row) && row.bed)
            {
                bool alive = beds.TryGetValue(loop.rowName, out var left) && left > 0f;
                loop.fade = Mathf.MoveTowards(loop.fade, alive ? 1f : 0f, delta / bedFadeSeconds);
                if (loop.fade <= 0f && !alive) { EndLoop(mix); continue; }
                gate *= loop.fade;
            }
            loop.source.volume = Linear(level) * gate;
        }
    }

    AudioSource NewSource(string name)
    {
        var holder = new GameObject("sound " + name);
        holder.transform.SetParent(transform, false);
        var source = holder.AddComponent<AudioSource>();
        source.playOnAwake = false;
        return source;
    }

    public void SetVoices(int count)
    {
        foreach (var source in sources) Destroy(source.gameObject);
        sources.Clear();
        playingRow.Clear();
        for (int i = 0; i < count; i++) sources.Add(NewSource("voice " + i));
    }

    // ---------- what the sound lab changes while the game runs ----------

    /// New takes for a layer, its added layers after it.
    public void Replace(string mix, List<Held> layers)
    {
        if (Takes.TryGetValue(mix, out var had)) layers[0].at = had.at;
        Takes[mix] = layers[0];
        Extras[mix] = layers.Skip(1).ToList();
        bags.Remove(mix);
        if (!loops.TryGetValue(mix, out var loop)) return;
        EndLoop(mix);
        StartLoop(mix, loop.rowName, loop.card);
    }

    /// The layer and the ones added to it, in the order of Replace().
    public List<Held> LayersOf(string mix)
    {
        var held = new List<Held> { Takes[mix] };
        if (Extras.TryGetValue(mix, out var added)) held.AddRange(added);
        return held;
    }
}
