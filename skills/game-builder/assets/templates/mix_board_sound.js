// mix_board_sound.js - What the board plays and what it sends the game: takes, shaping, equaliser, levels, loops.
// WHAT:      SOUND: take -> cut and fades -> pitch -> 20 equaliser bands -> layer volume -> max volume -> output.
//            Nothing else: no compressor and no limiter, so the level heard here is the level in the game.
//            EQUALISER: 20 peaking (bell) biquads in series (Audio EQ Cookbook, Web Audio type "peaking"), Q 2.9,
//            about half an octave apart at the frequencies in FREQS, each -12 to +12 dB.
// TALKS TO:  mix_board_page.js (the state `mix`, layersOf, cardState), DATA (make_mix_board.py fills it in).
//            scripts/mix_audio.py does the same shaping, equaliser and level measure for the game's files.
// EDIT HERE: how a loop behaves in work(), tour() and continuous(); how a layer is rendered in rendered().

const FREQS = [31, 44, 62, 87, 120, 170, 240, 330, 460, 630, 880, 1200, 1700, 2400, 3400, 4700, 6600, 9200, 13000, 18000];
const Q = 2.9, RANGE = 12, RATE = 44100;
// Kind of level -> [window in seconds, 0 for the whole take; target in dB]. As in scripts/mix_audio.py.
const LEVELS = DATA.levels === "old"
  ? {hit: [0.03, -17], bed: [0, -26], track: [0, -22], line: [0.4, -19]}
  : {hit: [0.1, -19.5], bed: [0, -26], track: [0, -22], line: [0.4, -19]};
const CONTINUOUS = ["bed", "moving", "music"];          // card kinds whose layers go round and round
const HOLD_SECONDS = DATA.timing.hold, TAP_SECONDS = DATA.timing.tap;   // the game's own times
const cards = DATA.groups.flatMap(group => group.sounds);
const layerKey = (card, layer) => card.id + "." + layer.id;
const dbOf = v => (v - 80) * 0.5;
const gainOf = v => v <= 0 ? 0 : Math.pow(10, dbOf(v) / 20);
const fromDb = db => Math.pow(10, db / 20);
const ratioOf = semitones => Math.pow(2, semitones / 12);
const rand = (a, b) => a + Math.random() * (b - a);
const bytesOf = text => Uint8Array.from(atob(text), c => c.charCodeAt(0));
function base64(bytes) {
  const view = new Uint8Array(bytes);
  let text = "";
  for (let i = 0; i < view.length; i += 0x8000) text += String.fromCharCode(...view.subarray(i, i + 0x8000));
  return btoa(text);
}

// ---------- the way out ----------

let ctx, master, musicBus, meter;
const chains = {};                // layer key -> {input, bands, out}

function audio() {
  if (!ctx) {
    ctx = new AudioContext();
    master = ctx.createGain();
    musicBus = ctx.createGain();  // music passes here, so that a voice can turn it down
    meter = ctx.createAnalyser();
    meter.fftSize = 2048;
    musicBus.connect(master).connect(meter).connect(ctx.destination);
    master.gain.value = gainOf(mix.master);
    watchPeak();
  }
  if (ctx.state !== "running") ctx.resume();
  return ctx;
}

// The loudest sample of the last moment, shown in the header: over 0 dB the output cuts it off.
function watchPeak() {
  const samples = new Float32Array(meter.fftSize), shown = document.getElementById("peak");
  let held = 0, since = 0;
  const look = now => {
    meter.getFloatTimeDomainData(samples);
    const peak = samples.reduce((most, x) => Math.max(most, Math.abs(x)), 0);
    if (peak >= held || now - since > 1500) { held = peak; since = now; }
    const db = 20 * Math.log10(held || 1e-9);
    shown.textContent = db < -60 ? "" : db > 0 ? `Peak +${db.toFixed(1)} dB: this clips` : `Peak ${db.toFixed(1)} dB`;
    shown.classList.toggle("over", db > 0);
    requestAnimationFrame(look);
  };
  requestAnimationFrame(look);
}

// A layer's own equaliser and volume, made the first time it is heard.
function chain(key, card) {
  if (chains[key]) return chains[key];
  audio();
  const input = ctx.createGain(), out = ctx.createGain();
  const bands = FREQS.map(frequency => new BiquadFilterNode(ctx, {type: "peaking", frequency, Q, gain: 0}));
  [input, ...bands, out].reduce((from, to) => (from.connect(to), to));
  out.connect(card.kind === "music" ? musicBus : master);
  chains[key] = {input, bands, out};
  mix.sounds[key].eq.forEach((gain, i) => bands[i].gain.value = gain);
  out.gain.value = gainOf(mix.sounds[key].volume);
  return chains[key];
}

// The chain follows its layer's state; a layer that is gone loses its chain.
function tune(key) {
  const made = chains[key], set = mix.sounds[key];
  if (!made) return;
  if (!set) { made.out.disconnect(); delete chains[key]; return; }
  made.bands.forEach((band, i) => band.gain.setTargetAtTime(set.eq[i], ctx.currentTime, 0.015));
  made.out.gain.setTargetAtTime(gainOf(set.volume), ctx.currentTime, 0.015);
}

// Music steps back while a line is spoken.
function duck(seconds) {
  const by = Math.max(0, ...cards.filter(card => card.kind === "music").map(card => cardState(card).duck));
  if (!by) return;
  musicBus.gain.cancelScheduledValues(ctx.currentTime);
  musicBus.gain.setTargetAtTime(fromDb(-by), ctx.currentTime, 0.05);
  musicBus.gain.setTargetAtTime(1, ctx.currentTime + seconds, 0.2);
}

// ---------- how loud ----------

function biquad(samples, [b0, b1, b2, a1, a2]) {
  const out = new Float32Array(samples.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < samples.length; i++) {
    const x = samples[i], y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
    out[i] = y; x2 = x1; x1 = x; y2 = y1; y1 = y;
  }
  return out;
}

// The K-weighting of ITU-R BS.1770 at this sample rate: a high shelf, then a high-pass.
function weighted(samples, rate) {
  let k = Math.tan(Math.PI * 1681.974450955533 / rate), q = 0.7071752369554196;
  const high = Math.pow(10, 3.999843853973347 / 20), band = Math.pow(high, 0.4996667741545416), a0 = 1 + k / q + k * k;
  const shelf = [(high + band * k / q + k * k) / a0, 2 * (k * k - high) / a0, (high - band * k / q + k * k) / a0,
    2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0];
  k = Math.tan(Math.PI * 38.13547087602444 / rate); q = 0.5003270373238773;
  const top = 1 + k / q + k * k;
  return biquad(biquad(samples, shelf), [1, -2, 1, 2 * (k * k - 1) / top, (1 - k / q + k * k) / top]);
}

// The loudest window of a kind of level, in dB, the channels added.
function loudness(channels, rate, kind) {
  const [window] = LEVELS[kind], power = new Float64Array(channels[0].length);
  for (const channel of channels) (DATA.levels === "old" ? channel : weighted(channel, rate)).forEach((x, i) => power[i] += x * x);
  const size = window ? Math.floor(rate * window) : power.length;
  let sum = 0, most = 0;
  for (let i = 0; i < power.length; i++) {
    sum += power[i];
    if (i >= size) sum -= power[i - size];
    most = Math.max(most, sum / size);
  }
  return 10 * Math.log10(Math.max(most, 1e-12));
}

// ---------- takes ----------

const decoder = new OfflineAudioContext(1, 1, RATE);   // decodes at the rate of the game's files
const own = new Map();            // your own files: key -> {key, name, bytes, split, source, takes: [[from, to]]}
const decoded = {};               // recording -> promise of its takes
const shapes = new WeakMap();     // take -> its cut and faded copies

function decode(name) {
  return decoded[name] ||= DATA.options[name].mine
    ? decoder.decodeAudioData(own.get(name).bytes.slice(0)).then(all => own.get(name).takes.map(([a, b]) => takeFrom(all, a, b)))
    : Promise.all(DATA.options[name].takes.map(text => decoder.decodeAudioData(bytesOf(text).buffer)));
}

// One take of your own file: mono, cut at its times and levelled as make_mix_board.py levels the others.
function takeFrom(all, from, to) {
  const start = Math.floor(from * all.sampleRate), length = Math.max(64, Math.floor(to * all.sampleRate) - start);
  const made = audio().createBuffer(1, length, all.sampleRate), out = made.getChannelData(0);
  for (let c = 0; c < all.numberOfChannels; c++) {
    const data = all.getChannelData(c);
    for (let i = 0; i < length; i++) out[i] += (data[start + i] || 0) / all.numberOfChannels;
  }
  const fadeIn = Math.min(Math.floor(0.002 * all.sampleRate), length / 3 | 0), fadeOut = Math.min(Math.floor(0.04 * all.sampleRate), length / 3 | 0);
  for (let i = 0; i < fadeIn; i++) out[i] *= i / fadeIn;
  for (let i = 0; i < fadeOut; i++) out[length - fadeOut + i] *= (1 - i / fadeOut) ** 2;
  const peak = out.reduce((most, x) => Math.max(most, Math.abs(x)), 1e-6);
  const gain = Math.min(fromDb(LEVELS.hit[1] - loudness([out], all.sampleRate, "hit")), fromDb(-1.5) / peak);
  for (let i = 0; i < length; i++) out[i] *= gain;
  return made;
}

// The takes of a layer: those of its recording and of the ones added to it. id is "recording:number".
async function allTakes(set) {
  if (!set.choice) return [];
  const names = [set.choice, ...set.more];
  const lists = await Promise.all(names.map(decode));
  return lists.flatMap((list, n) => list.map((buffer, i) => ({id: names[n] + ":" + i, name: names[n], number: i, buffer})));
}
const keptTakes = async set => (await allTakes(set)).filter(take => !set.skip.includes(take.id));
const takeCount = set => [set.choice, ...set.more].reduce((sum, name) => sum + (DATA.options[name]?.takes.length || 0), 0)
  - set.skip.length;

// The samples played `ratio` times as fast: a windowed sinc, so that the page sounds like the baked file.
function resampled(data, ratio) {
  const out = new Float32Array(Math.ceil(data.length / ratio)), cutoff = Math.min(1, 1 / ratio), reach = 16 / cutoff;
  // The sinc is looked up from a table, or a long loop would take seconds.
  const fine = 512, table = new Float32Array(Math.ceil(reach * fine) + 2);
  for (let j = 0; j < table.length; j++) {
    const d = j / fine, x = Math.PI * cutoff * d;
    table[j] = d < reach ? cutoff * (x ? Math.sin(x) / x : 1) * (0.5 + 0.5 * Math.cos(Math.PI * d / reach)) : 0;
  }
  for (let i = 0; i < out.length; i++) {
    const centre = i * ratio, last = Math.min(data.length - 1, Math.floor(centre + reach));
    let sum = 0;
    for (let k = Math.max(0, Math.ceil(centre - reach)); k <= last; k++) sum += data[k] * table[Math.round(Math.abs(centre - k) * fine)];
    out[i] = sum;
  }
  return out;
}

// A take as this layer wants it: cut at its ends, at its pitch, faded.
function shaped(take, set) {
  if (!(set.start || set.end || set.fadeIn || set.fadeOut || set.pitch)) return take;
  const want = [set.start, set.end, set.fadeIn, set.fadeOut, set.pitch].join();
  if (!shapes.has(take)) shapes.set(take, {});
  if (shapes.get(take)[want]) return shapes.get(take)[want];
  const rate = take.sampleRate, from = Math.min(Math.floor(set.start / 1000 * rate), Math.max(0, take.length - 64));
  const length = Math.min(take.length - from, Math.max(64, take.length - from - Math.floor(set.end / 1000 * rate)));
  const channels = [...Array(take.numberOfChannels).keys()].map(c => {
    const data = take.getChannelData(c).slice(from, from + length);
    return set.pitch ? resampled(data, ratioOf(set.pitch)) : data;
  });
  const made = audio().createBuffer(channels.length, channels[0].length, rate);
  channels.forEach((data, c) => {
    const a = Math.min(data.length, Math.floor(set.fadeIn / 1000 * rate)), b = Math.min(data.length, Math.floor(set.fadeOut / 1000 * rate));
    for (let i = 0; i < a; i++) data[i] *= i / a;
    for (let i = 0; i < b; i++) data[data.length - b + i] *= 1 - (i + 1) / b;
    made.copyToChannel(data, c);
  });
  return shapes.get(take)[want] = made;
}

const bags = {};
// Every take once, in a new order each round, never the same one twice in a row.
function nextTake(key, count) {
  const bag = bags[key] ||= {left: [], last: -1};
  if (!bag.left.length || bag.left.some(i => i >= count)) {
    bag.left = [...Array(count).keys()].map(i => [Math.random(), i]).sort((a, b) => a[0] - b[0]).map(pair => pair[1]);
    if (count > 1 && bag.left[0] === bag.last) bag.left.push(bag.left.shift());
  }
  return bag.last = bag.left.shift();
}

// ---------- playing ----------

// take: that one and no other. exact: nothing random. Returns the seconds until it has been heard.
async function play(card, layer, {delay = 0, gain = 1, semitones = 0, exact = false, take, started} = {}) {
  const key = layerKey(card, layer), set = mix.sounds[key];
  if (!set?.choice) return 0;
  const takes = await keptTakes(set);
  const buffer = take || takes[nextTake(key, takes.length)]?.buffer;
  if (!buffer) return 0;
  const source = audio().createBufferSource(), level = ctx.createGain();
  const loose = !exact && !take && document.getElementById("wobble").checked;
  source.buffer = shaped(buffer, set);
  source.playbackRate.value = ratioOf(semitones) * (loose ? rand(0.975, 1.025) : 1);
  level.gain.value = gain * (loose ? fromDb(rand(-2, 0)) : 1);
  source.connect(level).connect(chain(key, card).input);
  const wait = delay + set.delay / 1000, seconds = wait + source.buffer.duration / source.playbackRate.value;
  source.start(ctx.currentTime + wait);
  if (card.kind === "voice") duck(seconds);
  started?.(source);
  return seconds;
}

const playAll = (card, how) => card && layersOf(card).forEach(layer => play(card, layer, how));

// ---------- loops that behave like the game ----------

const loops = new Map();          // key -> {stop(), follow?()}
const moved = {};                 // card id -> where its speed slider stands, 0 to 1
const toolCard = cards.find(card => card.kind === "tool");
const pace = () => Number(document.getElementById("tool").value) || 1;
const role = (card, name) => layersOf(card).filter(layer => layer.role === name);

// A chain of timeouts that can be stopped. step() plays something and says how many seconds to wait.
function repeat(step) {
  let timer, alive = true;
  const go = async () => { if (!alive) return; const wait = await step(); timer = setTimeout(go, wait * 1000); };
  go();
  return {stop() { alive = false; clearTimeout(timer); }};
}

// One swing of a digging player: the tool and the material together, crumbs now and then, a piece breaking free.
function swing(card, state, gain = 1) {
  state.combo = Math.min(24, (state.combo || 0) + 1);
  const climb = document.getElementById("rise").checked ? state.combo * 0.15 : 0;
  playAll(toolCard, {gain});          // a project without a shared tool has none
  for (const layer of role(card, "hit")) play(card, layer, {gain, semitones: climb});
  state.until -= 1;
  const breaks = state.until <= 0;
  if (breaks) {
    for (const layer of role(card, "break")) play(card, layer, {gain, delay: 0.015});
    state.until = Math.round(rand(3, 7));
  }
  if (breaks || Math.random() < 0.35)
    for (const layer of role(card, "tail")) play(card, layer, {gain: gain * rand(0.5, 1), delay: rand(0.06, 0.17)});
  return breaks;
}

// Holding a finger down, lifting it, tapping: what a player does.
function work(card) {
  const state = {until: 4, run: Math.round(rand(10, 26)), taps: 0};
  const player = repeat(async () => {
    swing(card, state);
    if (--state.run <= 0) {
      state.run = Math.round(rand(10, 26));
      state.combo = 0;
      state.taps = Math.random() < 0.3 ? Math.round(rand(3, 6)) : 0;
      return rand(0.35, 1.0);
    }
    if (state.taps > 0) { state.taps--; return TAP_SECONDS * pace() * rand(1.3, 2.4); }
    return HOLD_SECONDS * pace() * rand(0.92, 1.15);
  });
  const others = [];
  if (document.getElementById("crew").checked)
    for (let i = 0; i < 3; i++) {
      const theirs = {until: 3 + i};
      others.push(repeat(async () => { swing(card, theirs, 0.22); return HOLD_SECONDS * rand(1.4, 2.6); }));
    }
  return {stop() { player.stop(); others.forEach(other => other.stop()); }};
}

// How much of a loop is heard at `value`: all of it inside [from, to], crossfading over a tenth at each edge.
function weight(value, [from, to] = [0, 1]) {
  const clamp = x => Math.max(0, Math.min(1, x));
  const rise = from <= 0 ? 1 : clamp((value - from) * 10 + 0.5), fall = to >= 1 ? 1 : clamp((to - value) * 10 + 0.5);
  return Math.sqrt(rise * fall);
}

// Beds, music and loops that follow a value: every layer's first take, round and round.
function continuous(card) {
  const voices = [];
  let alive = true;
  const follow = () => {
    const value = moved[card.id] ?? 0, state = cardState(card), moving = card.kind === "moving";
    for (const {source, level, key, layer} of voices) {
      const set = mix.sounds[key];
      if (!set) continue;
      const along = ([rest, full]) => rest + (full - rest) * value;
      source.playbackRate.setTargetAtTime(ratioOf(moving ? along(state.pitch) : 0), ctx.currentTime, 0.05);
      level.gain.setTargetAtTime(moving ? weight(value, layer.at) * fromDb(along(state.gain)) : 1, ctx.currentTime, 0.05);
    }
  };
  layersOf(card).forEach(async layer => {
    const key = layerKey(card, layer), set = mix.sounds[key];
    const takes = await keptTakes(set);
    if (!alive || !takes.length) return;
    const source = audio().createBufferSource(), level = ctx.createGain();
    source.buffer = shaped(takes[0].buffer, set);
    source.loop = true;
    level.gain.value = 0;
    source.connect(level).connect(chain(key, card).input);
    voices.push({source, level, key, layer});
    follow();
    source.start();
  });
  return {follow, stop() { alive = false; voices.forEach(voice => voice.source.stop()); voices.length = 0; }};
}

function layerLoop(card, layer) {
  return repeat(async () => {
    const seconds = await play(card, layer);
    if (card.kind === "action" || card.kind === "tool") return layer.role === "hit" ? HOLD_SECONDS * pace() * rand(0.92, 1.15) : rand(0.3, 0.8);
    return card.kind === "voice" ? seconds + 0.8 : rand(...(card.every || [1, 2]));
  });
}

function loopOf(card) {
  if (card.kind === "action") return work(card);
  if (CONTINUOUS.includes(card.kind)) return continuous(card);
  let line = 0;
  return repeat(async () => {
    if (card.kind === "voice") {      // one line after another
      const lines = layersOf(card);
      return await play(card, lines[line++ % lines.length]) + 0.6;
    }
    playAll(card);
    return card.kind === "tool" ? HOLD_SECONDS * pace() * rand(0.92, 1.15) : rand(...(card.every || [1, 2]));
  });
}

// Each material for a few seconds, with what REWARDS names when a piece comes free.
function tour() {
  const materials = cards.filter(card => card.kind === "action");
  const state = {until: 4};
  let at = -1, left = 0;
  const light = id => document.querySelectorAll(".card").forEach(box => box.classList.toggle("playing", box.dataset.id === id));
  const loop = repeat(async () => {
    if (left <= 0) {
      at = (at + 1) % materials.length;
      left = Math.round(rand(18, 30));
      light(materials[at].id);
    }
    const broke = swing(materials[at], state);
    const prize = DATA.rewards[materials[at].id];
    if (broke && prize) playAll(cards.find(card => card.id === prize), {delay: rand(0.12, 0.3)});
    left -= 1;
    return left === 0 ? rand(0.5, 1.1) : HOLD_SECONDS * pace() * rand(0.92, 1.15);
  });
  return {stop() { loop.stop(); light(""); }};
}

// ---------- what the game gets ----------

// One layer as apply_mix.py would write it: its takes in 16 bit (base 64), the gain to play them at (db) and how
// loud they are then heard (loud). fit and heard stay, so that a volume change needs no new takes.
async function rendered(card, set) {
  const loops_ = CONTINUOUS.includes(card.kind);
  const silent = {takes: [], fit: 0, heard: -80, loops: loops_, channels: 1};
  if (!set.choice || set.volume <= 0 || mix.master <= 0) return silent;
  const takes = await keptTakes(set);
  if (!takes.length) return silent;
  // An equalised take rings on a little: 80 ms are added and the last 20 faded, as in scripts/mix_audio.py.
  const rings = !loops_ && set.eq.some(v => v);
  const made = await Promise.all(takes.map(async ({buffer}) => {
    const take = shaped(buffer, set), length = take.length;
    // A loop goes round twice and keeps the second pass, so that its end meets its beginning.
    const off = new OfflineAudioContext(take.numberOfChannels, loops_ ? 2 * length : length + (rings ? Math.round(RATE * 0.08) : 0), RATE);
    const source = new AudioBufferSourceNode(off, {buffer: take, loop: loops_});
    FREQS.reduce((from, frequency, i) => {
      if (!set.eq[i]) return from;
      const band = new BiquadFilterNode(off, {type: "peaking", frequency, Q, gain: set.eq[i]});
      from.connect(band);
      return band;
    }, source).connect(off.destination);
    source.start();
    const out = await off.startRendering();
    return [...Array(out.numberOfChannels).keys()].map(c => {
      const channel = loops_ ? out.getChannelData(c).slice(length) : out.getChannelData(c);
      const fade = rings ? Math.round(RATE * 0.02) : 0;
      for (let i = 0; i < fade; i++) channel[channel.length - fade + i] *= 1 - (i + 1) / fade;
      return channel;
    });
  }));
  const peak = made.flat().reduce((top, channel) => channel.reduce((most, x) => Math.max(most, Math.abs(x)), top), 1e-9);
  const fit = Math.min(0, -1.5 - 20 * Math.log10(peak)), gain = fromDb(fit);
  made.flat().forEach(channel => channel.forEach((x, i) => channel[i] = x * gain));
  const kind = card.kind === "music" ? "track" : loops_ ? "bed" : DATA.options[set.choice].kind;
  const heard = made.reduce((sum, channels) => sum + loudness(channels, RATE, kind), 0) / made.length;
  const packed = made.map(channels => {
    const samples = new Int16Array(channels.length * channels[0].length);
    channels.forEach((channel, c) => channel.forEach((x, i) => samples[i * channels.length + c] = x * 32767));
    return base64(samples.buffer);
  });
  return {takes: packed, fit, heard, loops: loops_, channels: made[0].length};
}
