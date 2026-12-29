// mix_board_page.js - The page: what the owner chose and picked, the cards, own files, undo and A/B, the game.
// WHAT:      `mix` is the whole state: max volume, settings, per card (engine pitch, music under voice) and per layer.
//            A layer is "picked" only when the owner pressed Pick on the sound it has now. The game beside the mixer
//            plays its own sounds; every change is rendered and sent into it.
// TALKS TO:  mix_board_sound.js (playing and rendering), scripts/apply_mix.py (reads the saved mix),
//            scripts/sound_lab.py (serves page and game), the game by postMessage (references/sound-mixing.md).
// EDIT HERE: the sections below. Which sounds and cards exist: the project's recordings.py.

const KEY = "sound_mix:" + DATA.title, EARLIER = KEY + ":earlier";
const NEW_VOLUME = 74;
const EQ_NOTE = "20 peaking (bell) biquads in series (Audio EQ Cookbook / Web Audio type 'peaking'), Q 2.9, one at each eq_hz, gain eq_db (-12 to +12). Order: take (cut, fades, pitch) -> eq -> the layer's db -> max_volume_db.";
const RIDE_WORDS = {hit: "with each swing", tail: "with the crumbs", break: "with a break"};
// The sliders of "Shape": field, label, least, most, step, unit. A loop has only its pitch.
const SHAPE = [["pitch", "Pitch", -12, 12, 0.5, "semitones"], ["start", "Cut from the start", 0, 500, 5, "ms"],
  ["end", "Cut from the end", 0, 1000, 10, "ms"], ["fadeIn", "Fade in", 0, 200, 1, "ms"], ["fadeOut", "Fade out", 0, 500, 5, "ms"],
  ["delay", "Later by", 0, 500, 5, "ms"]];
// A layer's field on the board -> its name in a saved mix.
const SAVED = {choice: "recording", volume: "volume", eq: "eq_db", more: "more", skip: "skip", pitch: "pitch", start: "start_ms",
  end: "end_ms", fadeIn: "fade_in_ms", fadeOut: "fade_out_ms", delay: "delay_ms", picked: "picked", role: "role", title: "title"};

const $ = id => document.getElementById(id);
const el = (tag, props = {}, ...inside) => { const made = Object.assign(document.createElement(tag), props); made.append(...inside); return made; };
const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
const write = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* a browser that keeps nothing: Save still works */ } };
const signed = v => (v > 0 ? "+" : "") + v;
const flat = () => FREQS.map(() => 0);
const clean = eq => FREQS.map((_, i) => Math.max(-RANGE, Math.min(RANGE, Number(eq?.[i]) || 0)));

// ---------- the state ----------

let mix;

const blank = () => ({choice: "", volume: NEW_VOLUME, eq: flat(), more: [], skip: [], pitch: 0, start: 0, end: 0,
  fadeIn: 0, fadeOut: 0, delay: 0, picked: false});
const fromSaved = saved => Object.fromEntries(Object.entries(SAVED).filter(([, name]) => saved?.[name] !== undefined)
  .map(([field, name]) => [field, saved[name]]));

// A layer's state, whole and safe: `set` over `base`. A recording that no longer exists gives way to the base's.
function sane(set, base = {}) {
  const made = {...blank(), ...base, ...set};
  made.eq = clean(made.eq);
  if (made.choice === "off") made.choice = "";
  if (made.choice && !DATA.options[made.choice]) Object.assign(made, {choice: DATA.options[base.choice] ? base.choice : "", picked: false});
  made.more = made.more.filter(name => DATA.options[name]);
  made.skip = [...made.skip];
  return made;
}

// The mix that is in the game: the config's choices, and over them what apply_mix.py wrote.
function gameState() {
  const made = {stamp: DATA.stamp, master: DATA.master, rise: DATA.rise, settings: {...DATA.settings},
    cards: structuredClone(DATA.cards), sounds: {}};
  for (const card of cards) for (const layer of card.layers) {
    const config = {choice: layer.choice || "", volume: layer.volume, ...(layer.extra ? {role: layer.role, title: layer.title} : {})};
    made.sounds[layerKey(card, layer)] = sane(fromSaved(layer.applied), config);
  }
  return made;
}

// A kept state over the game's: layers new to the config appear, sounds that are gone go.
function restored(kept) {
  const made = gameState();
  if (!kept) return made;
  Object.assign(made, {master: kept.master ?? made.master, rise: !!kept.rise, settings: {...kept.settings}, cards: structuredClone(kept.cards || {})});
  for (const [key, set] of Object.entries(made.sounds)) if (set.role && !kept.sounds[key]) delete made.sounds[key];
  for (const [key, set] of Object.entries(kept.sounds || {})) {
    if (!cards.some(card => key.startsWith(card.id + "."))) continue;
    if (made.sounds[key] || set.role) made.sounds[key] = sane(set, made.sounds[key]);
  }
  return made;
}

// A card's layers: those of the config, then the ones the owner added (they live in the mix).
function layersOf(card) {
  const own = card.layers.filter(layer => !layer.extra);
  const added = Object.entries(mix.sounds)
    .filter(([key]) => key.startsWith(card.id + ".") && !own.some(layer => layerKey(card, layer) === key))
    .map(([key, set]) => ({id: key.slice(card.id.length + 1), title: set.title || "Extra", role: set.role || "hit", options: [], extra: true}));
  return [...own, ...added];
}

// Engine pitch and volume along the way, or how far music steps back under a voice.
const cardState = card => ({pitch: card.pitch, gain: card.gain, duck: card.duck, ...mix.cards[card.id]});

// A new sound in a layer: what the owner said about the old one says nothing about it.
const newSound = (set, choice) => Object.assign(set, {choice, more: [], skip: [], picked: false});

// ---------- keeping, undo and A/B ----------

// Two versions of the whole mix, each with its own undo. `last` is what undo goes back to.
const versions = {A: {past: [], future: [], last: ""}, B: null};
let side = "A", timer;

function save() {
  write(KEY, mix);
  $("mixText").value = mixText();
  countPicks();
  sync();
  clearTimeout(timer);
  timer = setTimeout(remember, 500);      // a slider dragged is one step back, not fifty
}

function remember() {
  clearTimeout(timer);
  const version = versions[side], now = JSON.stringify(mix);
  if (now === version.last) return;
  version.past.push(version.last);
  if (version.past.length > 100) version.past.shift();
  Object.assign(version, {last: now, future: []});
  showHistory();
}

function step(back) {
  remember();
  const version = versions[side], from = back ? version.past : version.future, to = back ? version.future : version.past;
  if (!from.length) return;
  to.push(version.last);
  version.last = from.pop();
  adopt(JSON.parse(version.last));
}

// Puts a state on the page and into what is playing.
function adopt(state) {
  mix = state;
  if (master) master.gain.value = gainOf(mix.master);
  Object.keys(chains).forEach(tune);
  for (const card of cards) restart(card);
  showHeader();
  render();
  refreshSettings();
  showHistory();
  write(KEY, mix);
  $("mixText").value = mixText();
  sync();
}

// A whole new mix, one step of undo like any change.
function load(state) {
  remember();
  adopt(state);
  remember();
}

function flip(to) {
  if (to === side) return;
  remember();
  versions[to] ||= {past: [], future: [], last: versions[side].last};
  side = to;
  adopt(JSON.parse(versions[side].last));
}

function showHistory() {
  $("undo").disabled = !versions[side].past.length;
  $("redo").disabled = !versions[side].future.length;
  for (const name of ["A", "B"]) $("side" + name).setAttribute("aria-pressed", side === name);
}

// ---------- which sounds are not picked yet ----------

const unpicked = () => cards.flatMap(card => layersOf(card).map(layer => layerKey(card, layer))).filter(key => !mix.sounds[key].picked);
let shownPick = -1;

function countPicks() {
  const left = unpicked().length, button = $("toPick");
  button.textContent = left ? `${left} to pick: show next` : "All picked ✓";
  button.classList.toggle("on", left > 0);
  for (const card of cards) {
    const mark = document.querySelector(`.card[data-id="${card.id}"] .done`);
    if (mark) mark.hidden = layersOf(card).some(layer => !mix.sounds[layerKey(card, layer)].picked);
  }
}

function showNext() {
  const left = unpicked();
  if (!left.length) return;
  shownPick = (shownPick + 1) % left.length;
  flash(left[shownPick]);
}

function flash(key) {
  const box = document.querySelector(`.layer[data-key="${key}"]`);
  box.classList.add("flash");
  box.scrollIntoView({block: "center", behavior: "smooth"});
  setTimeout(() => box.classList.remove("flash"), 1200);
}

// ---------- loop buttons ----------

function toggle(key, button, make) {
  audio();
  if (loops.has(key)) { loops.get(key).stop(); loops.delete(key); }
  else loops.set(key, make());
  press(button, loops.has(key));
}

function press(button, on) {
  button.classList.toggle("on", on);
  button.textContent = on ? "Stop" : button.dataset.off;
}

function loopButton(label, key, make) {
  const button = el("button", {className: "loop"});
  button.dataset.off = label;
  press(button, loops.has(key));
  button.onclick = () => toggle(key, button, make);
  return button;
}

// What plays for a card starts again with its new sounds.
function restart(card) {
  if (CONTINUOUS.includes(card.kind) && loops.has(card.id)) {
    loops.get(card.id).stop();
    loops.set(card.id, continuous(card));
  }
  for (const key of loops.keys()) if (key.startsWith(card.id + ".") && !mix.sounds[key]) { loops.get(key).stop(); loops.delete(key); }
}

function stopAll() {
  loops.forEach(loop => loop.stop());
  loops.clear();
  document.querySelectorAll("button.loop.on").forEach(button => press(button, false));
}

// ---------- a layer ----------

const openPanels = new Set();     // "key panel" that are open: they stay open when a card is drawn again

// A button that opens a panel under its layer.
function panelButton(box, key, panel, label, name, build) {
  const id = key + " " + panel;
  const button = el("button", {textContent: label, ariaLabel: name + " " + panel});
  let shown;
  const show = () => {
    const open = openPanels.has(id);
    if (open && !shown) box.append(shown = build(button));
    if (shown) shown.hidden = !open;
    button.setAttribute("aria-expanded", open);
  };
  button.onclick = () => { openPanels[openPanels.has(id) ? "delete" : "add"](id); show(); };
  show();
  return button;
}

// What the 20 bands do together, drawn: the sum of the filters in dB.
function drawCurve(canvas, eq) {
  const draw = canvas.getContext("2d"), {width, height} = canvas, rate = 48000, top = 18;
  const y = db => height / 2 - Math.max(-top, Math.min(top, db)) / top * (height / 2 - 3);
  draw.clearRect(0, 0, width, height);
  draw.strokeStyle = "#ffffff30"; draw.lineWidth = 1;
  for (const db of [-12, 0, 12]) { draw.beginPath(); draw.moveTo(0, y(db)); draw.lineTo(width, y(db)); draw.stroke(); }
  draw.strokeStyle = "#ffc42e"; draw.lineWidth = 3; draw.beginPath();
  for (let x = 0; x <= width; x += 3) {
    const w = 2 * Math.PI * 22 * Math.pow(20000 / 22, x / width) / rate;
    const power = (a, b, c) => (a + b * Math.cos(w) + c * Math.cos(2 * w)) ** 2 + (b * Math.sin(w) + c * Math.sin(2 * w)) ** 2;
    let db = 0;
    eq.forEach((gain, i) => {
      if (!gain) return;
      const A = Math.pow(10, gain / 40), w0 = 2 * Math.PI * FREQS[i] / rate, alpha = Math.sin(w0) / (2 * Q), c = -2 * Math.cos(w0);
      db += 10 * Math.log10(power(1 + alpha * A, c, 1 - alpha * A) / power(1 + alpha / A, c, 1 - alpha / A));
    });
    x ? draw.lineTo(x, y(db)) : draw.moveTo(x, y(db));
  }
  draw.stroke();
}

// The 20 sliders of one layer: two rows of ten, so a thumb can hit them on a phone.
function equaliser(name, key, changed) {
  const set = mix.sounds[key];
  const canvas = el("canvas", {width: 600, height: 120});
  canvas.setAttribute("aria-hidden", "true");
  const panel = el("div", {className: "eq"}, canvas), sliders = [];
  const update = () => { drawCurve(canvas, set.eq); tune(key); changed(); save(); };
  for (const [first, words] of [[0, "Bass and low middle"], [10, "High middle and treble"]]) {
    const row = el("div", {className: "bands"});
    for (let i = first; i < first + 10; i++) {
      const hz = FREQS[i] < 1000 ? String(FREQS[i]) : FREQS[i] / 1000 + "k";
      const shown = el("b", {textContent: signed(set.eq[i])});
      const slider = el("input", {type: "range", min: -RANGE, max: RANGE, step: 1, value: set.eq[i], ariaLabel: `${name} ${hz} hertz, decibels`});
      slider.setAttribute("orient", "vertical");
      slider.oninput = () => { set.eq[i] = Number(slider.value); shown.textContent = signed(set.eq[i]); update(); };
      sliders.push(slider);
      row.append(el("label", {className: "band"}, shown, slider, el("span", {textContent: hz})));
    }
    panel.append(el("div", {className: "range"}, el("span", {textContent: words})), row);
  }
  const level = el("button", {textContent: "Reset EQ"});
  level.onclick = () => sliders.forEach(slider => { slider.value = 0; slider.oninput(); });
  panel.append(el("div", {className: "range"}, el("span", {textContent: "Hz along the bottom, dB above each slider"}), level));
  drawCurve(canvas, set.eq);
  return panel;
}

// A labelled slider of a panel; `say` words the number.
function slideLine(label, name, [least, most, step], value, say, moveTo, letGo) {
  const shown = el("span", {className: "db", textContent: say(value)});
  const slider = el("input", {type: "range", min: least, max: most, step, value, ariaLabel: name + ", " + label});
  slider.oninput = () => { const now = Number(slider.value); shown.textContent = say(now); moveTo(now); };
  if (letGo) slider.onchange = letGo;
  return el("label", {className: "line"}, el("span", {textContent: label}), slider, shown);
}

function shapePanel(card, key, name, changed) {
  const set = mix.sounds[key];
  const fields = CONTINUOUS.includes(card.kind) ? SHAPE.slice(0, 1) : SHAPE;
  return el("div", {className: "panel"}, ...fields.map(([field, label, least, most, step, unit]) =>
    slideLine(label, name, [least, most, step], set[field], v => (field === "pitch" ? signed(v) : v) + " " + unit,
      now => { set[field] = now; changed(); save(); }, () => restart(card))));
}

// Every take of the layer: hear it, drop it, or add the takes of another recording.
function takesPanel(card, layer, name) {
  const key = layerKey(card, layer), set = mix.sounds[key];
  const panel = el("div", {className: "panel"});
  const change = () => { set.picked = false; restart(card); redraw(card); save(); };
  allTakes(set).then(takes => {
    const kept = takes.filter(take => !set.skip.includes(take.id)).length;
    for (const take of takes) {
      const use = el("input", {type: "checkbox", checked: !set.skip.includes(take.id)});
      use.disabled = use.checked && kept === 1;       // a layer without a take is "Off"
      use.onchange = () => { set.skip = use.checked ? set.skip.filter(id => id !== take.id) : [...set.skip, take.id]; change(); };
      const once = el("button", {textContent: "▶", ariaLabel: `Play ${name} take ${take.number + 1} of ${DATA.options[take.name].label}`});
      once.onclick = () => { audio(); play(card, layer, {take: take.buffer}); };
      panel.append(el("div", {className: "take"}, once, el("label", {}, use,
        ` ${set.more.length ? DATA.options[take.name].label + ", " : ""}take ${take.number + 1} · ${take.buffer.duration.toFixed(2)} s`)));
    }
    if (!takes.length) return;
    const others = Object.keys(DATA.options).filter(id => id !== set.choice && !set.more.includes(id));
    const add = el("select", {ariaLabel: name + ": add the takes of another recording"},
      el("option", {value: "", textContent: "Also use the takes of…"}),
      ...others.map(id => el("option", {value: id, textContent: DATA.options[id].label})));
    add.onchange = () => { set.more = [...set.more, add.value]; change(); };
    panel.append(add);
    for (const id of set.more) {
      const remove = el("button", {textContent: "Remove the takes of " + DATA.options[id].label});
      remove.onclick = () => { set.more = set.more.filter(one => one !== id); set.skip = set.skip.filter(take => !take.startsWith(id + ":")); change(); };
      panel.append(remove);
    }
  });
  return panel;
}

// What a number can show to be wrong with a layer's sound.
function warningsOf(card, set) {
  if (!set.choice) return [];
  const found = [...new Set([set.choice, ...set.more].flatMap(name => DATA.options[name].warnings || []))];
  const takes = takeCount(set);
  if (["action", "tool", "shot"].includes(card.kind) && takes < 3) found.push(`only ${takes} take${takes > 1 ? "s" : ""}: repeats will be heard (3 or more wanted)`);
  return found;
}

// Which side a sound is from, said after its name.
const sideWords = id => ({coded: " [HQ coded]", recording: " [recording]"})[DATA.options[id].side] || "";

// Every layer the owner has not picked goes to one side: its first suggestion from it. "first" falls back to the other.
function useSide(want) {
  const [side, only] = want.split("-"), other = side === "coded" ? "recording" : "coded";
  stopAll();
  remember();
  let without = 0;
  for (const card of cards) for (const layer of layersOf(card)) {
    const set = mix.sounds[layerKey(card, layer)];
    if (set.picked) continue;
    const from = wanted => (layer.options || []).find(id => DATA.options[id]?.side === wanted);
    const choice = from(side) || (only ? undefined : from(other));
    if (choice) newSound(set, choice);
    else without++;
  }
  adopt(mix);
  remember();
  $("sideNote").textContent = without ? `${without} layer(s) have nothing on that side and were left as they were` : "";
}

function fillChoices(select, layer) {
  const ids = Object.keys(DATA.options), byLabel = (a, b) => DATA.options[a].label.localeCompare(DATA.options[b].label);
  const suggested = layer.options.filter(id => DATA.options[id]);
  const option = (id, words) => el("option", {value: id, textContent: (DATA.options[id].warnings?.length ? "⚠ " : "") + words});
  select.append(el("option", {value: "", textContent: "Off"}));
  for (const [label, list, numbered] of [["Suggested", suggested, true], ["Your sound files", ids.filter(id => id.startsWith("file:")), false],
      ["All recordings", ids.filter(id => !id.startsWith("file:") && !suggested.includes(id)).sort(byLabel), false]])
    if (list.length) select.append(el("optgroup", {label}, ...list.map((id, i) => option(id, (numbered ? `${i + 1}. ` : "") + DATA.options[id].label + sideWords(id)))));
}

// Copy puts this layer's sound and shaping on the other; swap trades them.
function send(from, to, isSwap) {
  const take = ({role, title, ...sound}) => structuredClone({...sound, picked: false});
  const mine = take(mix.sounds[from]), theirs = take(mix.sounds[to]);
  Object.assign(mix.sounds[to], mine);
  if (isSwap) Object.assign(mix.sounds[from], theirs);
  Object.keys(chains).forEach(tune);
  for (const card of cards) restart(card);
  render();
  save();
  flash(to);
}

function sendMenu(key, name) {
  const menu = el("select", {className: "send", ariaLabel: `Send ${name} to another layer`}, el("option", {value: "", textContent: "Send to…"}));
  menu.onblur = () => { menu.length = 1; };         // filled afresh at each opening: layers come and go
  menu.onpointerdown = menu.onfocus = () => {
    if (menu.options.length > 1) return;
    const others = cards.flatMap(card => layersOf(card).map(layer => [layerKey(card, layer), card.title + " · " + layer.title]))
      .filter(([other]) => other !== key);
    for (const [label, how] of [["Copy to", "copy"], ["Swap with", "swap"]])
      menu.append(el("optgroup", {label}, ...others.map(([other, words]) => el("option", {value: how + " " + other, textContent: words}))));
  };
  menu.onchange = () => { const [how, to] = menu.value.split(" "); menu.value = ""; if (to) send(key, to, how === "swap"); };
  return menu;
}

// An added layer also says when it is heard, and can be taken away again.
function extraControls(card, layer) {
  const key = layerKey(card, layer), set = mix.sounds[key];
  const line = el("div", {className: "row"});
  if (card.kind === "action") {
    const when = el("select", {ariaLabel: layer.title + " is heard"}, ...Object.entries(RIDE_WORDS).map(([value, textContent]) => el("option", {value, textContent})));
    when.value = set.role;
    when.onchange = () => { set.role = when.value; save(); };
    line.append(when);
  }
  const remove = el("button", {textContent: "Remove this layer"});
  remove.onclick = () => { delete mix.sounds[key]; tune(key); restart(card); redraw(card); save(); };
  line.append(remove);
  return line;
}

function layerRow(card, layer) {
  const key = layerKey(card, layer), set = mix.sounds[key], name = card.title + " " + layer.title;
  const box = el("div", {className: "layer"});
  box.dataset.key = key;
  const select = el("select", {ariaLabel: name + " recording"});
  fillChoices(select, layer);
  select.value = set.choice;
  select.onchange = () => {
    newSound(set, select.value);
    restart(card); redraw(card); save(); audio();
    if (!CONTINUOUS.includes(card.kind)) play(card, layer);
  };
  const volume = el("input", {type: "range", min: 0, max: 100, value: set.volume, ariaLabel: name + " volume"});
  const shown = el("span", {className: "db"});
  const tell = () => shown.textContent = set.volume <= 0 ? "mute" : signed(dbOf(set.volume)) + " dB";
  volume.oninput = () => { set.volume = Number(volume.value); tell(); tune(key); save(); };
  tell();
  const bottom = el("div", {className: "row"}, volume, shown);
  box.append(el("div", {className: "top"}, el("span", {className: "name", textContent: layer.title}), select), bottom);
  if (!CONTINUOUS.includes(card.kind)) {
    const once = el("button", {textContent: "▶", ariaLabel: "Play " + name + " once"});
    once.onclick = () => { audio(); play(card, layer); };
    bottom.append(once, loopButton("Loop", key, () => layerLoop(card, layer)));
  }
  const marked = (button, label, on) => { button.textContent = on ? label + " •" : label; button.classList.toggle("set", on); };
  const takes = panelButton(box, key, "takes", `Takes ${set.choice ? takeCount(set) : 0}`, name, () => takesPanel(card, layer, name));
  takes.disabled = !set.choice;
  const changedShape = () => SHAPE.some(([field]) => set[field]);
  const shape = panelButton(box, key, "shape", "Shape", name, button => shapePanel(card, key, name, () => marked(button, "Shape", changedShape())));
  marked(shape, "Shape", changedShape());
  const eq = panelButton(box, key, "equaliser", "EQ", name, button => equaliser(name, key, () => marked(button, "EQ", set.eq.some(v => v))));
  marked(eq, "EQ", set.eq.some(v => v));
  const pick = el("button", {className: "decide"});
  const showPick = () => { pick.textContent = set.picked ? "✓ Picked" : "Pick"; pick.setAttribute("aria-pressed", set.picked); };
  pick.onclick = () => { set.picked = !set.picked; showPick(); save(); };
  showPick();
  bottom.append(takes, shape, eq, sendMenu(key, name), pick);
  if (layer.extra) box.insertBefore(extraControls(card, layer), bottom.nextSibling);
  const about = set.choice ? [set.choice, ...set.more].map(id => DATA.options[id].source).join(" · ") : "";
  bottom.after(el("div", {className: "source", textContent: about}),
    ...warningsOf(card, set).map(words => el("div", {className: "warn", textContent: "⚠ " + words})));
  return box;
}

// ---------- the cards ----------

// What a whole card can be told: how an engine follows its speed, how far music steps back.
function cardControls(card) {
  const state = cardState(card);
  const keep = changes => { mix.cards[card.id] = {...mix.cards[card.id], ...changes}; loops.get(card.id)?.follow?.(); save(); };
  if (card.kind === "music")
    return el("div", {className: "panel"}, slideLine("Under a voice, quieter by", card.title, [0, 24, 1], state.duck, v => v + " dB", v => keep({duck: v})));
  const speed = slideLine("Speed (to listen)", card.title, [0, 100, 1], Math.round((moved[card.id] ?? 0) * 100), v => v + " %", v => {
    moved[card.id] = v / 100;
    loops.get(card.id)?.follow();
    if (rows) ask({ask: "speed", mix: card.id, value: v / 100});
  });
  const ends = [["pitch", 0, "Pitch at rest", [-24, 24, 0.5], " st"], ["pitch", 1, "Pitch at full", [-24, 24, 0.5], " st"],
    ["gain", 0, "Volume at rest", [-40, 0, 1], " dB"], ["gain", 1, "Volume at full", [-40, 6, 1], " dB"]];
  return el("div", {className: "panel"}, speed, ...ends.map(([field, end, label, range, unit]) =>
    slideLine(label, card.title, range, state[field][end], v => signed(v) + unit,
      v => { const both = [...cardState(card)[field]]; both[end] = v; keep({[field]: both}); })));
}

const cardBoxes = {};             // card id -> its box on the page

function cardBox(card) {
  const head = el("h3", {}, el("span", {textContent: card.title}), el("span", {className: "done", textContent: "✓ picked", hidden: true}));
  if (!CONTINUOUS.includes(card.kind) && card.kind !== "action") {
    const all = el("button", {textContent: "▶ All", ariaLabel: "Play every layer of " + card.title + " once"});
    all.onclick = () => { audio(); if (card.kind === "voice") toggle(card.id, loopOn, () => loopOf(card)); else playAll(card); };
    if (card.kind !== "voice") head.append(all);
  }
  const loopOn = loopButton(card.kind === "action" ? "Loop as played" : card.kind === "voice" ? "All lines" : "Loop", card.id, () => loopOf(card));
  head.append(loopOn);
  const box = el("div", {className: "card"}, head);
  box.dataset.id = card.id;
  if (card.kind === "moving" || card.kind === "music") box.append(cardControls(card));
  layersOf(card).forEach(layer => box.append(layerRow(card, layer)));
  if (["action", "tool", "shot"].includes(card.kind)) {
    const add = el("button", {className: "add", textContent: "+ Add a layer"});
    add.onclick = () => {
      let n = 1;
      while (mix.sounds[card.id + ".x" + n]) n++;
      mix.sounds[card.id + ".x" + n] = sane({role: "hit", title: "Extra " + n});
      redraw(card);
      save();
    };
    box.append(add);
  }
  return cardBoxes[card.id] = box;
}

function redraw(card) {
  cardBoxes[card.id].replaceWith(cardBox(card));
  countPicks();
}

function render() {
  $("groups").replaceChildren(...DATA.groups.flatMap(group =>
    [el("h2", {textContent: group.title}), el("div", {className: "grid"}, ...group.sounds.map(cardBox))]));
  countPicks();
}

// ---------- your own files ----------

let database;
const db = () => database ||= new Promise((done, failed) => {
  const request = indexedDB.open("sound_lab:" + DATA.title, 1);
  request.onupgradeneeded = () => request.result.createObjectStore("files", {keyPath: "key"});
  request.onsuccess = () => done(request.result);
  request.onerror = () => failed(request.error);
});
async function store(how, value) {
  const at = (await db()).transaction("files", how === "getAll" ? "readonly" : "readwrite").objectStore("files");
  return new Promise((done, failed) => {
    const request = at[how](value);
    request.onsuccess = () => done(request.result);
    request.onerror = () => failed(request.error);
  });
}
const fileNote = words => { $("fileNote").textContent = words; };
// A browser that cannot keep files still plays them until the page is closed; Save as file carries them.
const keep = (how, value, name) => store(how, value).then(() => true,
  () => { fileNote(`${name} is here until you close the page. This browser cannot keep it: use Save as file.`); return false; });

function offer(file) {
  own.set(file.key, file);
  delete decoded[file.key];
  DATA.options[file.key] = {label: file.name, source: "your own file", takes: file.takes, mine: true, kind: "hit",
    warnings: file.clipped ? ["clipped: the recording passes full scale and crackles"] : []};
}

// Where the separate sounds of a file are, in seconds. split false: the whole file, silence trimmed.
function cutTakes(all, split) {
  const size = Math.floor(all.sampleRate * 0.01), data = all.getChannelData(0), level = [];
  for (let at = 0; at < data.length; at += size) {
    let sum = 0;
    for (let i = at; i < Math.min(at + size, data.length); i++) sum += data[i] ** 2;
    level.push(Math.sqrt(sum / size));
  }
  const top = level.reduce((a, b) => Math.max(a, b), 0), on = top * 0.12, off = top * 0.035;
  const seconds = block => Math.min(block * 0.01, all.duration);
  if (!split) {
    let first = level.findIndex(v => v > off), last = level.length - 1;
    while (last > first && level[last] <= off) last--;
    return [[seconds(Math.max(0, first - 1)), seconds(last + 2)]];
  }
  const found = [];
  for (let at = 0; at < level.length; at++) {
    if (level[at] < on) continue;
    let start = at, end = at, quiet = 0;
    while (start > 0 && at - start < 3 && level[start - 1] >= off) start--;
    while (end < level.length - 1 && quiet < 4 && end - start < 150) { end++; quiet = level[end] < off ? quiet + 1 : 0; }
    if (end - start >= 7) found.push([seconds(start), seconds(end)]);
    at = end;
  }
  if (!found.length) return cutTakes(all, false);
  return found.length <= 8 ? found : [...Array(8).keys()].map(i => found[Math.floor(i * (found.length - 1) / 7)]);
}

// A run of 4 or more samples at or above 0.98 full scale, as make_mix_board.py looks for it.
function isClipped(all) {
  for (let c = 0; c < all.numberOfChannels; c++) {
    let run = 0;
    for (const x of all.getChannelData(c)) if ((run = Math.abs(x) >= 0.98 ? run + 1 : 0) === 4) return true;
  }
  return false;
}

async function addFiles(list) {
  for (const given of list) {
    let file;
    try {
      const bytes = await given.arrayBuffer();
      const all = await audio().decodeAudioData(bytes.slice(0));
      const split = all.duration > 2;
      file = {key: "file:" + given.name, name: given.name, bytes, split, source: "", takes: cutTakes(all, split), clipped: isClipped(all)};
    } catch {
      fileNote(given.name + " could not be read as sound.");
      continue;
    }
    offer(file);
    if (await keep("put", file, given.name)) fileNote(given.name + " added. It is in every list now.");
  }
  showFiles();
  render();
}

function showFiles() {
  $("files").replaceChildren(...[...own.values()].map(file => {
    const changed = () => { keep("put", file, file.name); offer(file); Object.keys(chains).forEach(tune); cards.forEach(restart); showFiles(); render(); save(); };
    const split = el("input", {type: "checkbox", checked: file.split});
    split.onchange = async () => {
      file.split = split.checked;
      file.takes = cutTakes(await audio().decodeAudioData(file.bytes.slice(0)), file.split);
      for (const set of Object.values(mix.sounds)) set.skip = set.skip.filter(id => !id.startsWith(file.key + ":"));
      changed();
    };
    const source = el("input", {type: "text", value: file.source, placeholder: "Where is it from? Licence?", ariaLabel: "Source and licence of " + file.name});
    source.onchange = () => { file.source = source.value; keep("put", file, file.name); };
    const remove = el("button", {textContent: "Remove"});
    remove.onclick = () => {
      if (!confirm("Remove " + file.name + " from the board?")) return;
      keep("delete", file.key, file.name);
      own.delete(file.key); delete DATA.options[file.key]; delete decoded[file.key];
      for (const set of Object.values(mix.sounds)) {
        if (set.choice === file.key) newSound(set, "");
        set.more = set.more.filter(id => id !== file.key);
      }
      cards.forEach(restart); showFiles(); render(); save();
    };
    return el("div", {className: "file"}, el("b", {textContent: file.name}), el("span", {textContent: file.takes.length + (file.takes.length > 1 ? " takes" : " take")}),
      el("label", {}, split, " Cut into separate hits"), source, remove);
  }));
}

// ---------- the game beside the mixer: it plays its own sounds, and what is changed here is sent into it ----------

let rows = null;                  // the game's sound table, sent when it starts
let inGame = {};                  // mix name -> what the running game has of it
let built = {};                   // the same for the sounds the game was built with: the board's starting values
let inGameSettings, waiting;

// The name of a layer in the game's table: card_layer, the card's name for its "sound" layer. An added layer rides
// on the card's layer of the same role (a material) or on the card, as apply_mix.py does it.
function mixName(card, layer) {
  if (!layer.extra) return layer.id === "sound" ? card.id : card.id + "_" + layer.id;
  const role = mix.sounds[layerKey(card, layer)].role;
  const first = card.kind === "action" && card.layers.find(one => !one.extra && one.role === role);
  return first ? card.id + "_" + first.id : card.id;
}

// mix name -> its card and the states of its layers, the card's own layer first.
function mixes() {
  const made = {};
  for (const card of cards) for (const layer of layersOf(card)) {
    const at = made[mixName(card, layer)] ||= {card, layers: []};
    at.layers[layer.extra ? "push" : "unshift"](mix.sounds[layerKey(card, layer)]);
  }
  return made;
}

// What makes a layer's takes, and what only says how loud and when.
const signature = layers => ({
  sound: JSON.stringify(layers.map(set => [set.choice, set.more, set.skip, set.eq, set.pitch, set.start, set.end, set.fadeIn, set.fadeOut, set.volume > 0 && mix.master > 0])),
  level: JSON.stringify([mix.master, layers.map(set => [set.volume, set.delay])]),
});

// How loud a rendered layer is played. An added layer without takes is not sent at all.
const levels = (made, layers) => made.map((one, i) => {
  const db = dbOf(layers[i].volume) + dbOf(mix.master) - one.fit;
  return {takes: one.takes, db, loud: one.takes.length ? one.heard + db : -80, loops: one.loops, channels: one.channels, delay: layers[i].delay / 1000};
}).filter((one, i) => i === 0 || one.takes.length);

const ask = message => $("gameFrame").contentWindow.postMessage(JSON.stringify(message), location.origin);

// Every mix that is not as the game has it is rendered and sent.
async function sendChanges() {
  if (!rows) return;
  // The settings first: they put every play rule anew, and the climb then has its say.
  const settings = JSON.stringify(mix.settings);
  if (settings !== inGameSettings) { inGameSettings = settings; ask({ask: "settings", values: mix.settings}); }
  ask({ask: "climb", on: mix.rise});
  for (const card of cards.filter(card => card.kind === "moving" || card.kind === "music")) {
    const text = JSON.stringify(cardState(card));
    if (text !== inGame["card " + card.id]) { inGame["card " + card.id] = text; ask({ask: "card", mix: card.id, ...cardState(card)}); }
  }
  for (const [name, {card, layers}] of Object.entries(mixes())) {
    const now = signature(layers), had = inGame[name];
    if (had && had.sound === now.sound && had.level === now.level) continue;
    inGame[name] = now;
    if (had?.made && had.sound === now.sound) {     // only louder, softer or later: no takes to send again
      now.made = had.made;
      ask({ask: "level", mix: name, layers: levels(now.made, layers).map(({takes, ...level}) => level)});
      continue;
    }
    const made = await Promise.all(layers.map(set => rendered(card, set)));
    if (inGame[name] !== now) continue;             // changed again meanwhile: that call sends it
    now.made = made;
    ask({ask: "layers", mix: name, layers: levels(made, layers)});
  }
}

const sync = () => { clearTimeout(waiting); waiting = setTimeout(sendChanges, 150); };

function startGame() {
  const frame = $("gameFrame"), note = words => { $("gameNote").textContent = words; };
  if (!location.protocol.startsWith("http")) {
    note("To play the game here, open this page with scripts/sound_lab.py. The mixer works as it is.");
    return;
  }
  fetch(DATA.game, {method: "HEAD"}).then(answer => {
    if (!answer.ok) { note("The game's sound lab build is not there yet. Build it, then reload this page."); return; }
    note("Click in the game once, so that it may play sound.");
    frame.hidden = false;
    frame.src = DATA.game;
  });
}

// The game says it is up: its sound table, and the test buttons it offers ({label, ask, ...}).
addEventListener("message", e => {
  if (e.source !== $("gameFrame").contentWindow || e.origin !== location.origin) return;
  if (e.data?.soundlab === "here") $("where").textContent = "You are now in: " + e.data.type + ", " + e.data.family + " around.";
  if (e.data?.soundlab !== "table") return;
  rows = e.data.rows;
  inGameSettings = null;
  if (e.data.schema?.length) showSettings(e.data.schema);
  inGame = {...built};
  $("gameActions").replaceChildren(...(e.data.actions || []).map(action => el("button", {textContent: action.label, onclick: () => ask(action)})));
  $("gameEvent").replaceChildren(...Object.keys(rows).sort().map(name => el("option", {value: name, textContent: name.replaceAll("_", " ")})));
  $("gameTools").hidden = false;
  sync();
});

// ---------- the whole game: every setting the game lists ----------

// A row: [key, label, least, most, step, default]. A default of true or false makes a switch.
let settingGroups = [], shownSchema = "";

function settingRow([key, label, least, most, step, usual]) {
  const isSwitch = typeof usual === "boolean";
  const line = el("div", {className: "set"});
  line.dataset.key = key;
  const input = el("input", isSwitch ? {type: "checkbox", ariaLabel: label} : {type: "range", min: least, max: most, step, ariaLabel: label});
  const number = isSwitch ? el("i") : el("input", {type: "number", min: least, max: most, step, ariaLabel: label + ", value"});
  const back = el("button", {textContent: "↺", title: "Back to default", ariaLabel: label + ": back to default"});
  const show = now => { if (isSwitch) input.checked = now; else input.value = number.value = now; };
  line.refresh = () => { show(mix.settings[key] ?? usual); line.classList.toggle("changed", key in mix.settings); };
  const hold = now => {
    if (isSwitch ? now === usual : Math.abs(now - usual) < 1e-6) delete mix.settings[key]; else mix.settings[key] = now;
    line.classList.toggle("changed", key in mix.settings);
    countChanged();
    save();
  };
  input.oninput = () => { const now = isSwitch ? input.checked : Number(input.value); if (!isSwitch) number.value = now; hold(now); };
  number.onchange = () => { const now = Math.max(least, Math.min(most, Number(number.value))); show(now); hold(now); };
  back.onclick = () => { show(usual); hold(usual); };
  line.append(el("span", {textContent: label}), input, number, back);
  line.refresh();
  return line;
}

function countChanged() {
  for (const {box, group} of settingGroups) {
    const n = group.rows.filter(([key]) => key in mix.settings).length;
    box.querySelector(".count").textContent = n ? "(" + n + " changed)" : "";
  }
}

function refreshSettings() {
  document.querySelectorAll("#settings .set").forEach(line => line.refresh());
  countChanged();
}

// The rows of a group are made when it is first opened.
function showSettings(schema = []) {
  if (JSON.stringify(schema) === shownSchema) return;
  shownSchema = JSON.stringify(schema);
  settingGroups = schema.map(group => {
    const box = el("details", {}, el("summary", {}, group.title + " ", el("span", {className: "count"})));
    const fill = () => { if (box.children.length === 1) group.rows.forEach(row => box.append(settingRow(row))); };
    box.ontoggle = () => { if (box.open) fill(); };
    return {box, group, fill};
  });
  if (settingGroups.length) { settingGroups[0].fill(); settingGroups[0].box.open = true; }
  $("settings").replaceChildren(...settingGroups.map(one => one.box));
  $("settingsPart").hidden = !settingGroups.length;
  countChanged();
}

function findSettings() {
  const words = $("find").value.toLowerCase().split(/\s+/).filter(Boolean);
  settingGroups.forEach(({box, group, fill}, i) => {
    const hits = new Set(group.rows.filter(([, label]) => words.every(word => (group.title + " " + label).toLowerCase().includes(word))).map(row => row[0]));
    box.hidden = !hits.size;
    if (words.length && hits.size) fill();
    box.open = words.length ? hits.size > 0 : i === 0;
    box.querySelectorAll(".set").forEach(line => { line.hidden = !hits.has(line.dataset.key); });
  });
}

// ---------- the mix as text ----------

function toSaved(set) {
  const usual = blank();
  const made = {recording: set.choice || "off", from: set.choice ? DATA.options[set.choice].source : "", volume: set.volume,
    db: dbOf(set.volume), eq_db: set.eq};
  for (const [field, name] of Object.entries(SAVED))
    if (!(name in made) && set[field] !== undefined && JSON.stringify(set[field]) !== JSON.stringify(usual[field])) made[name] = set[field];
  return made;
}

function mixText(files) {
  const lines = Object.entries(mix.sounds).map(([key, set]) => "  " + JSON.stringify(key) + ": " + JSON.stringify(toSaved(set)));
  return ["{",
    ` "max_volume": ${mix.master}, "max_volume_db": ${dbOf(mix.master)},`,
    ` "pitch_climbs_while_digging": ${mix.rise},`,
    ` "levels": ${JSON.stringify(DATA.levels)},`,
    ` "settings": ${JSON.stringify(mix.settings)},`,
    ` "cards": ${JSON.stringify(mix.cards)},`,
    ` "eq_design": ${JSON.stringify(EQ_NOTE)},`,
    ` "eq_hz": ${JSON.stringify(FREQS)},`,
    ...(files ? [` "files": ${JSON.stringify(files)},`] : []),
    ` "sounds": {`, lines.join(",\n"), " }", "}"].join("\n");
}

async function openMix(text) {
  const given = JSON.parse(text);
  if (!given.sounds) throw new Error("not a mix");
  for (const [key, file] of Object.entries(given.files || {})) {
    const made = {key, name: file.name, bytes: bytesOf(file.data).buffer, split: file.takes.length > 1, source: file.source || "", takes: file.takes};
    offer(made);
    await keep("put", made, file.name);
  }
  const kept = {master: given.max_volume ?? 80, rise: !!given.pitch_climbs_while_digging, settings: given.settings || {},
    cards: given.cards || {}, sounds: {}};
  for (const [key, saved] of Object.entries(given.sounds)) kept.sounds[key] = sane(fromSaved(saved));
  load(restored(kept));
  showFiles();
  $("copied").textContent = (given.levels || "old") === DATA.levels ? "Mix opened."
    : "Mix opened. It uses the other level measure: bake it with apply_mix.py and build the board again to hear it as the game will.";
}

// ---------- the page ----------

function showHeader() {
  $("master").value = mix.master;
  $("masterDb").textContent = mix.master <= 0 ? "mute" : signed(dbOf(mix.master)) + " dB";
  $("rise").checked = mix.rise;
}

async function start() {
  try { (await store("getAll")).forEach(offer); } catch { fileNote("This browser cannot keep your own files. Save as file carries them."); }
  mix = gameState();
  built = Object.fromEntries(Object.entries(mixes()).map(([name, {layers}]) => [name, signature(layers)]));
  for (const card of cards) if (card.kind === "moving" || card.kind === "music") built["card " + card.id] = JSON.stringify(cardState(card));
  const kept = read(KEY);
  if (kept && kept.stamp === DATA.stamp) mix = restored(kept);
  else if (kept) write(EARLIER, kept);
  versions.A.last = JSON.stringify(mix);

  document.title = $("title").textContent = DATA.title + ": sound mix board";
  $("tool").append(...DATA.speeds.map(([name, factor]) => el("option", {value: factor, textContent: name})));
  const digs = cards.some(card => card.kind === "action" || card.kind === "tool");
  for (const part of document.querySelectorAll(".digging")) part.hidden = !digs;
  $("tool").parentElement.hidden ||= DATA.speeds.length < 2;
  showHeader();
  render();
  showFiles();
  showSettings(DATA.schema);
  showHistory();

  $("find").oninput = findSettings;
  $("settingsReset").onclick = () => {
    if (!confirm("Put every setting of this part back to its default?")) return;
    mix.settings = {};
    refreshSettings();
    save();
  };
  $("rise").onchange = () => { mix.rise = $("rise").checked; save(); };
  $("master").oninput = () => { mix.master = Number($("master").value); if (master) master.gain.value = gainOf(mix.master); showHeader(); save(); };
  const tourButton = $("tour");
  tourButton.dataset.off = tourButton.textContent;
  tourButton.onclick = () => toggle("tour", tourButton, tour);
  $("stop").onclick = $("panic").onclick = stopAll;
  $("undo").onclick = () => step(true);
  $("redo").onclick = () => step(false);
  $("sideA").onclick = () => flip("A");
  $("sideB").onclick = () => flip("B");
  $("toPick").onclick = showNext;
  $("useSide").onchange = e => { if (e.target.value) useSide(e.target.value); e.target.value = ""; };
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") stopAll();
    const key = e.key.toLowerCase();
    if (!(e.ctrlKey || e.metaKey) || (key !== "z" && key !== "y") || e.target.matches("input[type=text], input[type=search], input[type=number], textarea")) return;
    e.preventDefault();
    step(key === "z" && !e.shiftKey);
  });
  $("addFile").onchange = e => { addFiles([...e.target.files]); e.target.value = ""; };
  $("open").onchange = e => {
    const file = e.target.files[0];
    e.target.value = "";
    if (file) file.text().then(openMix).catch(() => { $("copied").textContent = file.name + " is not a mix from this board."; });
  };
  $("copy").onclick = async () => {
    const box = $("mixText"), note = $("copied");
    try { await navigator.clipboard.writeText(box.value); note.textContent = "Copied. Your own sound files travel only with Save as file."; }
    catch { box.select(); note.textContent = "Press Ctrl+C to copy the selected text."; }
  };
  $("save").onclick = () => {
    const used = new Set(Object.values(mix.sounds).flatMap(set => [set.choice, ...set.more]));
    const files = Object.fromEntries([...own.values()].filter(file => used.has(file.key))
      .map(file => [file.key, {name: file.name, source: file.source, takes: file.takes, data: base64(file.bytes)}]));
    el("a", {href: URL.createObjectURL(new Blob([mixText(files)], {type: "application/json"})), download: "my_sound_mix.json"}).click();
  };
  $("reset").onclick = () => {
    if (confirm("Go back to the mix that is in the game? Undo brings your choices back.")) load(gameState());
  };
  if (read(EARLIER)) {
    $("earlier").hidden = false;
    $("useEarlier").onclick = () => { load(restored(read(EARLIER))); try { localStorage.removeItem(EARLIER); } catch { } $("earlier").hidden = true; };
  }

  $("gameTurn").onclick = () => $("game").classList.toggle("wide");
  $("gameReload").onclick = () => { rows = null; $("gameTools").hidden = true; $("gameFrame").contentWindow?.location.reload(); };
  $("gameNew").onclick = () => ask({ask: "new"});
  $("gamePlay").onclick = () => {
    const event = $("gameEvent").value;
    // A bed lasts only while its calls keep coming.
    for (let i = 0; i < (rows[event].bed ? 15 : 1); i++) setTimeout(() => ask({ask: "play", event}), i * 200);
  };
  save();
  if (DATA.game) {
    $("game").hidden = $("liveTip").hidden = false;
    $("game").classList.toggle("wide", !!DATA.wide);
    startGame();
  }
}

start();
