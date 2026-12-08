import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  row: number;
  group: "char-only" | "word-only" | "char-false-alarm" | "both-right";
  dialect: string;
  gold: string;
  call: { word: string; char: string };
  evidence: { word: string[]; char: string[] };
  tweet: string;
}
type Arm = { sarcastic_precision: number; sarcastic_recall: number; sarcastic_f1: number };
type Show = "both" | "char" | "word";

const PREFS_KEY = "arsarcasm-bench-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const GROUP_LABEL: Record<Case["group"], string> = {
  "char-only": "Only the char model is right",
  "word-only": "Only the word model is right",
  "char-false-alarm": "Char model flags a plain tweet",
  "both-right": "Both models are right",
};
const DIALECT: Record<string, string> = { egypt: "Egyptian", levant: "Levantine", gulf: "Gulf", magreb: "Maghrebi", msa: "MSA" };

let prefs = readPrefs<{ show: Show; row: number | null }>(PREFS_KEY, { show: "both", row: null });

function esc(s: string): string {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
}

// Marks each character as covered by a char-model n-gram, a word-model word, or both, then groups runs into spans.
function markTweet(c: Case, show: Show): string {
  const t = c.tweet;
  const mc = new Array<boolean>(t.length).fill(false);
  const mw = new Array<boolean>(t.length).fill(false);
  if (show !== "word") {
    for (const g of c.evidence.char) {
      for (let i = t.indexOf(g); i >= 0; i = t.indexOf(g, i + 1)) for (let k = i; k < i + g.length; k++) mc[k] = true;
    }
  }
  if (show !== "char") {
    for (const w of c.evidence.word) {
      const re = new RegExp(`(^|[\\s#_.:"])(${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})(?=$|[\\s#_.:"])`, "g");
      for (let m = re.exec(t); m; m = re.exec(t)) {
        const start = m.index + m[1].length;
        for (let k = start; k < start + w.length; k++) mw[k] = true;
      }
    }
  }
  let html = "";
  let i = 0;
  while (i < t.length) {
    let j = i;
    while (j < t.length && mc[j] === mc[i] && mw[j] === mw[i]) j++;
    const cls = [mc[i] ? "mc" : "", mw[i] ? "mw" : ""].filter(Boolean).join(" ");
    const piece = esc(t.slice(i, j)).replace(/\[(user|link|email|number)\]/g, '<bdi class="redact">[$1]</bdi>');
    html += cls ? `<span class="${cls}">${piece}</span>` : piece;
    i = j;
  }
  return html;
}

function slip(c: Case, show: Show): string {
  return `<div class="slip">
    <p class="slip-meta"><span>${DIALECT[c.dialect] ?? c.dialect}</span><span>Gold label: ${c.gold}</span></p>
    <p class="tweet" lang="ar" dir="rtl">${markTweet(c, show)}</p>
    <p class="slip-calls"><span class="call-char">Char model: ${c.call.char}</span><span class="call-word">Word model: ${c.call.word}</span></p>
  </div>`;
}

function terms(list: string[], cls: string): string {
  return list.length ? list.map((g) => `<li><bdi class="${cls}" lang="ar">${esc(g)}</bdi></li>`).join("") : "<li>none above zero</li>";
}

function chart(word: Arm, char: Arm): string {
  const x0 = 0.5, x1 = 0.7, y0 = 0.38, y1 = 0.44;
  const W = 420, H = 260, L = 24, R = 24, T = 28, B = 44;
  const sx = (v: number) => L + ((v - x0) / (x1 - x0)) * (W - L - R);
  const sy = (v: number) => H - B - ((v - y0) / (y1 - y0)) * (H - T - B);
  const f = (v: number) => v.toFixed(3);
  const pts = [
    { a: word, name: "Word", cls: "pt-word" },
    { a: char, name: "Char", cls: "pt-char" },
  ];
  const dots = pts.map((p) => {
    const x = sx(p.a.sarcastic_recall), y = sy(p.a.sarcastic_precision);
    return `<circle class="${p.cls}" cx="${x}" cy="${y}" r="7"/><text class="lab" x="${x}" y="${y - 14}" text-anchor="middle">${p.name} ${f(p.a.sarcastic_recall)}, ${f(p.a.sarcastic_precision)}</text>`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Word arm recall ${f(word.sarcastic_recall)} precision ${f(word.sarcastic_precision)}; char arm recall ${f(char.sarcastic_recall)} precision ${f(char.sarcastic_precision)}">
    <line class="axis" x1="${L}" y1="${H - B}" x2="${W - R}" y2="${H - B}"/><line class="axis" x1="${L}" y1="${T}" x2="${L}" y2="${H - B}"/>
    <text class="ax" x="${(L + W - R) / 2}" y="${H - 8}" text-anchor="middle">Sarcastic recall</text>
    <text class="ax" x="${L}" y="${T - 4}">Precision</text>
    <line class="arrow" x1="${sx(word.sarcastic_recall) + 9}" y1="${sy(word.sarcastic_precision)}" x2="${sx(char.sarcastic_recall) - 11}" y2="${sy(char.sarcastic_precision)}" marker-end="url(#head)"/>
    <defs><marker id="head" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L8 4 L0 8 z" class="head"/></marker></defs>
    ${dots}
  </svg>`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const arms = data.arms as { word: Arm; char: Arm };
  document.querySelector("#chart")!.innerHTML = chart(arms.word, arms.char);
  document.querySelector("#redaction-note")!.textContent =
    `Real tweets from the released test file, picked by fixed rules. Redacted before display: ${(data.redacted as string[]).join(", ")}. Tweets that name a person in full were left out.`;
  let idx = Math.max(0, cases.findIndex((c) => c.row === prefs.row));
  const list = document.querySelector<HTMLElement>("#case-list")!;
  list.innerHTML = cases.map((c, i) => `<li><button type="button" data-i="${i}"><span class="row-group">${GROUP_LABEL[c.group]}</span><span class="row-text" lang="ar" dir="rtl">${esc(c.tweet.split(" ").slice(0, 4).join(" ").replace(/\[(user|link)\]/g, "").trim())}</span></button></li>`).join("");
  document.querySelector("#lead-slip")!.innerHTML = slip(cases[0], "both");

  const show = () => {
    const c = cases[idx];
    document.querySelector("#case-slip")!.innerHTML = slip(c, prefs.show);
    document.querySelector("#compare")!.innerHTML = `<div class="cmp">
      <div><h4>Char model weighted</h4><ul class="terms">${terms(c.evidence.char, "t-char")}</ul></div>
      <div><h4>Word model weighted</h4><ul class="terms">${terms(c.evidence.word, "t-word")}</ul></div>
      <p class="verdict">${GROUP_LABEL[c.group]}. Gold label: ${c.gold}.</p></div>`;
    list.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-current", String(i === idx)));
    document.querySelectorAll<HTMLButtonElement>("[data-show]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.show === prefs.show)));
  };
  const pick = (i: number) => { idx = i; prefs = { ...prefs, row: cases[i].row }; writePrefs(PREFS_KEY, prefs); show(); };
  list.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-i]");
    if (b) pick(Number(b.dataset.i));
  });
  document.querySelectorAll<HTMLButtonElement>("[data-show]").forEach((b) => b.addEventListener("click", () => {
    prefs = { ...prefs, show: b.dataset.show as Show }; writePrefs(PREFS_KEY, prefs); show();
  }));

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  if (reducedMotion.matches) play.hidden = pause.hidden = true;
  const pb = new Playback(cases.length, 1600, (i) => pick(i), (s) => {
    state.textContent = s; pause.disabled = s !== "playing"; play.disabled = s === "playing";
  });
  play.addEventListener("click", () => { if (idx >= cases.length - 1) pb.jump(0); pb.play(); });
  pause.addEventListener("click", () => pb.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    const c = cases[idx];
    downloadJson(`arsarcasm-case-${c.row}.json`, { case: c }, data, ["C1", "C3", "C4"]);
  });
  show();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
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
