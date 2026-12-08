import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface VariantRow { wall_segments: number; interior_area: number; nearby_gold: number; gold_enclosed: number; gold_fraction: number; closed: boolean; influence_flips?: number }
type MapRow = { seed: number } & Record<string, VariantRow>;
interface Interval { mean: number; ci95: [number, number]; n: number; a_higher: number; b_higher: number }
interface Summary { primary: Interval & { verdict: string }; secondary: Record<string, Interval> }

const NAMES: Record<string, string> = {
  G: "Greedy growing", GI: "Growing with influence", S: "Shrinking", SD: "Shrinking, dynamic reference",
  SI: "Shrinking with influence", SID: "Shrinking, influence and dynamic reference", SID5: "SID with influence times 5",
};
const PREFS_KEY = "wallbuild-bench";
const SAVED_EXAMPLE = 10006;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function claim(data: StudyData, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function fillClaims(data: StudyData, sel: string, ids: string[]): void {
  const ul = $(sel);
  ul.replaceChildren(...ids.map((id) => {
    const li = document.createElement("li");
    li.textContent = claim(data, id);
    const tag = document.createElement("span");
    tag.className = "cid mono";
    tag.textContent = ` ${id}`;
    li.append(tag);
    return li;
  }));
}

function tally(row: VariantRow, label: string): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "tally";
  wrap.setAttribute("role", "img");
  wrap.setAttribute("aria-label", `${label}: ${row.gold_enclosed} of ${row.nearby_gold} nearby gold cells inside the wall`);
  for (let i = 0; i < row.nearby_gold; i++) {
    const s = document.createElement("span");
    s.className = i < row.gold_enclosed ? "sq on" : "sq";
    wrap.append(s);
  }
  return wrap;
}

const frac = (x: number) => x.toFixed(3);
const signed = (x: number, d = 3) => (x > 0 ? "+" : x < 0 ? "-" : "") + Math.abs(x).toFixed(d);

function renderHero(data: StudyData, maps: MapRow[]): void {
  $("#finding").textContent = claim(data, "C1");
  $("#control").textContent = claim(data, "C5") + " " + claim(data, "C4");
  const m = maps.find((r) => r.seed === SAVED_EXAMPLE)!;
  $("#hero-case-cap").textContent = `Saved example, map seed ${m.seed}: nearby gold inside the wall`;
  const box = $("#hero-tally");
  box.replaceChildren(...["SID5", "SID"].map((v) => {
    const row = document.createElement("div");
    row.className = "hero-row";
    const name = document.createElement("p");
    name.className = "mono";
    name.textContent = `${v}  ${m[v].gold_enclosed} of ${m[v].nearby_gold}`;
    row.append(name, tally(m[v], v));
    return row;
  }));
}

function renderChart(summary: Summary): void {
  const rows: [string, Interval, boolean][] = [
    ["SID5 minus SID", summary.primary, true],
    ["SID minus G", summary.secondary.SID_minus_G, false],
    ["SID minus S", summary.secondary.SID_minus_S, false],
    ["SI minus S", summary.secondary.SI_minus_S, false],
    ["GI minus G", summary.secondary.GI_minus_G, false],
    ["SID minus SI", summary.secondary.SID_minus_SI, false],
  ];
  const W = 640, rowH = 44, left = 132, right = 24, top = 28, H = top + rows.length * rowH + 28;
  const lo = -0.1, hi = 0.25;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-labelledby", "chart-h chart-desc");
  const desc = document.createElementNS(ns, "desc");
  desc.id = "chart-desc";
  desc.textContent = rows.map(([n, r]) => `${n}: mean ${signed(r.mean)}, 95% interval ${signed(r.ci95[0])} to ${signed(r.ci95[1])}`).join("; ");
  svg.append(desc);
  const el = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const e = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
    if (text !== undefined) e.textContent = text;
    svg.append(e);
    return e;
  };
  el("rect", { x: x(-0.05), y: top - 8, width: x(0.05) - x(-0.05), height: rows.length * rowH, class: "band" });
  for (const t of [-0.1, -0.05, 0, 0.05, 0.1, 0.15, 0.2, 0.25]) {
    el("line", { x1: x(t), x2: x(t), y1: top - 8, y2: top + rows.length * rowH - 8, class: t === 0 ? "zero" : "grid" });
    el("text", { x: x(t), y: H - 8, class: "tick", "text-anchor": "middle" }, t === 0 ? "0" : t.toFixed(2));
  }
  rows.forEach(([name, r, lead], i) => {
    const y = top + i * rowH + 12;
    el("text", { x: left - 12, y: y + 4, class: lead ? "label lead" : "label", "text-anchor": "end" }, name);
    el("line", { x1: x(r.ci95[0]), x2: x(r.ci95[1]), y1: y, y2: y, class: lead ? "ci lead" : "ci" });
    el("circle", { cx: x(r.mean), cy: y, r: 5, class: lead ? "pt lead" : "pt" });
    el("text", { x: x(r.ci95[1]) + 8, y: y + 4, class: "val" }, signed(r.mean, lead ? 4 : 3));
  });
  $("#chart").replaceChildren(svg);
}

function render(data: StudyData): void {
  const maps = data.maps as MapRow[];
  const variants = data.variants as string[];
  const summary = data.summary as Summary;
  renderHero(data, maps);
  fillClaims(data, "#repro-claims", ["C14", "C9", "C6"]);
  fillClaims(data, "#close-claims", ["C11", "C10"]);
  fillClaims(data, "#ext-claims", ["C1", "C2", "C3", "C4"]);
  fillClaims(data, "#more-ext", ["C7", "C8", "C15"]);
  fillClaims(data, "#more-repro", ["C10", "C11"]);
  fillClaims(data, "#more-limits", ["C14", "C15"]);
  fillClaims(data, "#more-evidence", ["C12", "C13"]);
  $("#hash").textContent = `data sha256 ${data.data_sha256}`;
  renderChart(summary);

  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_EXAMPLE, a: "SID5", b: "SID", filter: "all" });
  const filterSel = $<HTMLSelectElement>("#filter");
  const seedSel = $<HTMLSelectElement>("#seed");
  const va = $<HTMLSelectElement>("#va");
  const vb = $<HTMLSelectElement>("#vb");
  for (const sel of [va, vb]) sel.replaceChildren(...variants.map((v) => new Option(`${v}, ${NAMES[v]}`, v)));
  va.value = variants.includes(prefs.a) ? prefs.a : "SID5";
  vb.value = variants.includes(prefs.b) ? prefs.b : "SID";
  filterSel.value = ["all", "higher", "lower", "same"].includes(prefs.filter) ? prefs.filter : "all";

  const diff = (m: MapRow) => m.SID5.gold_fraction - m.SID.gold_fraction;
  const shown = () => maps.filter((m) => {
    const f = filterSel.value;
    return f === "all" || (f === "higher" && diff(m) > 0) || (f === "lower" && diff(m) < 0) || (f === "same" && diff(m) === 0);
  });
  let current = maps.find((m) => m.seed === prefs.seed) ?? maps.find((m) => m.seed === SAVED_EXAMPLE)!;

  const save = () => writePrefs(PREFS_KEY, { seed: current.seed, a: va.value, b: vb.value, filter: filterSel.value });

  const fillSeeds = () => {
    const list = shown();
    seedSel.replaceChildren(...list.map((m) => new Option(`${m.seed}  SID5 ${signed(diff(m))}`, String(m.seed))));
    if (!list.includes(current) && list.length) current = list[0];
    seedSel.value = String(current.seed);
  };

  const showMap = () => {
    seedSel.value = String(current.seed);
    $("#sheet-h").textContent = `Gold tally, map seed ${current.seed}`;
    $("#sheet").replaceChildren(...variants.map((v) => {
      const r = current[v];
      const tr = document.createElement("tr");
      if (v === va.value || v === vb.value) tr.className = "picked";
      const th = document.createElement("th");
      th.scope = "row";
      th.innerHTML = `<span class="mono">${v}</span> <span class="vname">${NAMES[v]}</span>`;
      const tallyCell = document.createElement("td");
      tallyCell.append(tally(r, v));
      const cells = [`${r.gold_enclosed}`, frac(r.gold_fraction), `${r.interior_area}`, r.closed ? "yes" : "no"].map((t) => {
        const td = document.createElement("td");
        td.className = "mono";
        td.textContent = t;
        return td;
      });
      tr.append(th, tallyCell, ...cells);
      return tr;
    }));
    const a = current[va.value], b = current[vb.value];
    $("#result").textContent = va.value === vb.value
      ? "Pick two different variants to compare."
      : `${va.value}: ${a.gold_enclosed} of ${a.nearby_gold} inside, ${b.gold_enclosed} of ${b.nearby_gold} for ${vb.value}; difference ${signed(a.gold_fraction - b.gold_fraction)} on this map. Interior ${a.interior_area} against ${b.interior_area} cells.`;
    save();
  };

  const step = (delta: number) => {
    const list = shown();
    const i = list.indexOf(current);
    current = list[Math.max(0, Math.min(list.length - 1, i + delta))] ?? current;
    showMap();
  };

  filterSel.addEventListener("change", () => { fillSeeds(); showMap(); });
  seedSel.addEventListener("change", () => { current = maps.find((m) => String(m.seed) === seedSel.value) ?? current; showMap(); });
  va.addEventListener("change", showMap);
  vb.addEventListener("change", showMap);
  $("#prev").addEventListener("click", () => step(-1));
  $("#next").addEventListener("click", () => step(1));

  const differing = maps.filter((m) => diff(m) !== 0);
  const playBtn = $<HTMLButtonElement>("#play");
  const playState = $("#playstate");
  let playing = false;
  const playback = new Playback(differing.length, 1600, (i) => { current = differing[i]; if (!shown().includes(current)) { filterSel.value = "all"; fillSeeds(); } showMap(); }, (s) => {
    playing = s === "playing";
    playState.textContent = s === "playing" ? "playing" : s === "done" ? "done" : "paused";
    playBtn.textContent = s === "playing" ? "Pause" : "Step through the differing maps";
    playBtn.setAttribute("aria-pressed", s === "playing" ? "true" : "false");
  });
  playBtn.addEventListener("click", () => {
    if (playing) playback.pause();
    else playback.play();
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  $("#export").addEventListener("click", () => {
    const a = va.value, b = vb.value;
    const pick = (v: string) => { const r = current[v]; return { nearby_gold: r.nearby_gold, gold_enclosed: r.gold_enclosed, gold_fraction: r.gold_fraction, interior_area: r.interior_area, wall_segments: r.wall_segments, closed: r.closed }; };
    downloadJson(`wallbuild-case-${current.seed}-${a}-vs-${b}.json`, {
      seed: current.seed, variant_a: a, variant_b: b,
      variants: { [a]: pick(a), [b]: pick(b) },
      gold_fraction_difference: current[a].gold_fraction - current[b].gold_fraction,
      checker: "python3 tools/check_export.py <card.json>",
    }, data, ["C1", "C5", "C14"]);
  });

  fillSeeds();
  showMap();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
