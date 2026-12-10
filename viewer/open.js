// open.html: one stored source opened at a Location, from a plain URL, with no server (CONTRACT §7).
//
//   open.html?src=parts/jmc/drawing.pdf&where=page%3D1%26xywh%3Dpercent%3A18.3%2C76.3%2C6.3%2C2.6&quote=Rated%20torque
//
// It lands scrolled to the place with the mark drawn: a box for a page box, the quote's words for a quote, both when
// both. What cannot be placed is said in plain words ("not located: …") and nothing is marked for it — never a guessed
// box. WHY (Zach, 2026-11-24): "when I click that I want to basically be taken directly not just to the page, but see
// highlighted the exact text that you got that information from. That is how you create a fully linked datasheet all
// the way back to the source."

import { centerInScrollers, highlight, sourceKind } from "./source-highlighter.js";
import { asLocation } from "./source-msgs.js";
import { sourceFor } from "./shared.js";

const $ = (selector) => document.querySelector(selector);
const body = document.body;
const stage = $(".o-stage");
const host = $(".o-host");
const details = $(".o-details");

const DETAILS_MIN = 240;
const DETAILS_MAX = 640;
// WHY a readable zoom band, not plain fit-to-width: the cited words should read at about their printed size the moment
// the page opens (on a phone a fitted A4 page is unreadable), and a huge window should not blow a page up to 3×.
const READABLE = { pdf: [1, 2], image: [0.75, 1.5], html: [0.75, 1], text: [1, 1.5], markdown: [1, 1.5] };
const PAGE_NOT_RENDERED = /^page \d+ is not rendered/;
const TEXTLESS = /no text layer/;

// ---- the request: query string, then the same keys in the hash (a fragment never reaches a server's logs) ----

function readParams() {
  const merged = new URLSearchParams(location.search);
  const hash = location.hash.replace(/^#/, "");
  if (/(^|&)(src|where|quote)=/.test(hash)) {
    for (const [key, value] of new URLSearchParams(hash)) {
      if (key === "where" || key === "also") merged.append(key, value);
      else merged.set(key, value);
    }
  }
  return merged;
}

const params = readParams();

/**
 * `also=<label>|<place>`: another value cited on the same stored copy. Everything before the first `|` is its label, the
 * rest is a place in the same encoding as `where` (a place that itself holds a `|` and has no label is written `|<place>`).
 */
function parseAlso(value) {
  const bar = value.indexOf("|");
  return bar === -1 ? { label: "", given: value.trim() } : { label: value.slice(0, bar).trim(), given: value.slice(bar + 1).trim() };
}

const request = {
  src: params.get("src"),
  kind: params.get("kind"),
  where: params.getAll("where").filter((value) => value.trim()),
  quote: params.get("quote") || "",
  label: params.get("label") || "",
  url: params.get("url") || "",
  retrieved: params.get("retrieved") || "",
  sha256: (params.get("sha256") || "").toLowerCase(),
  page: params.get("page") ? Number(params.get("page")) : null,
  style: params.get("style") || "",
  zoom: params.get("zoom") || "",
  pdfjs: params.get("pdfjs") || document.querySelector('meta[name="source-highlighter:pdfjs"]')?.content || "pdfjs/pdf.min.mjs",
  embed: params.get("embed") === "1",
  also: params.getAll("also").map(parseAlso).filter((also) => also.given),
  refs: params.get("refs") || "",
  focus: params.get("focus") || decodeURIComponent((/(?:^|[#&])ref=([^&]+)/.exec(location.hash) || [])[1] || ""),
  whereValues: null, // refs mode: the focused ref's Locations, [{given: what Details shows, value: the Location}]
};

// ---- refs=<refs.json>&focus=<id>: the same view from Lens's reference set (CONTRACT §5, §7) ----

const REF_LEVELS = [["html", "html"], ["snapshot", "image"], ["pdf", "pdf"]]; // Lens's shown order; archive can't be drawn
const refKind = Object.fromEntries(REF_LEVELS);

/** A Location in a few words for Details: "page 2 · box", "page 3 · “Derating Curve”". */
function describe(location) {
  const parts = [];
  if (location.page !== undefined) parts.push(`page ${location.page}`);
  if (location.box) parts.push(`box ${location.box.map((v) => Number(v).toFixed(3)).join(", ")}`);
  if (location.quote) parts.push(`“${location.quote}”`);
  if (location.html) parts.push(`“${location.html.text_quote?.exact || "html range"}”`);
  if (location.text) parts.push(`chars ${location.text.start}–${location.text.end}`);
  if (location.note) parts.push(`note ${location.note.heading || ""}${location.note.block ? `^${location.note.block}` : ""}`);
  return parts.join(" · ") || JSON.stringify(location);
}

/** The Locations a ref has for one stored level (Lens's rule, shared.js sourceFor), its quote when it has none. */
function refLocations(ref, level) {
  const { locations } = sourceFor(ref, level, location.href);
  return locations.map(({ id, label, ...rest }) => rest);
}

/**
 * Fill the request from a reference set: the focused ref gives src, kind, where, quote, label, url, retrieved and
 * sha256 (each only where the URL did not give it), and every OTHER ref stored as the same file (the same resolved
 * path, or the same sha256) becomes an `also` place per Location. Stored paths count from refs.json, as in Lens.
 */
async function fromRefs() {
  const refsUrl = new URL(request.refs, location.href).href;
  const response = await fetch(refsUrl);
  if (!response.ok) throw new Error(`could not fetch ${refsUrl}: HTTP ${response.status}`);
  const refs = await response.json();
  const ref = request.focus ? refs.find((candidate) => candidate.id === request.focus) : refs[0];
  if (!ref) throw new Error(`refs.json has no ref "${request.focus}"`);
  const storedOf = (candidate) => candidate.source?.stored || {};
  const level = REF_LEVELS.map(([name]) => name).find((name) => storedOf(ref)[name]);
  if (!level && !request.src) throw new Error(`ref "${ref.id}" has no stored copy that can be drawn (html, snapshot or pdf)`);
  const src = request.src ? new URL(request.src, location.href).href : new URL(storedOf(ref)[level], refsUrl).href;
  if (!request.src) request.src = src;
  if (!request.kind && level) request.kind = refKind[level];
  const levelOf = level || REF_LEVELS.find(([, kind]) => kind === (request.kind || sourceKind(src)))?.[0] || "pdf";
  if (!request.where.length) {
    request.whereValues = refLocations(ref, levelOf).filter((value) => !(value.quote && value.quote === ref.quote && Object.keys(value).length === 1))
      .map((value) => ({ given: describe(value), value }));
  }
  if (!request.quote && ref.quote) request.quote = ref.quote;
  if (!request.label) request.label = ref.label || ref.id;
  if (!request.url && /^https?:/.test(ref.source?.url || "")) request.url = ref.source.url;
  if (!request.retrieved && ref.source?.retrieved_at) request.retrieved = ref.source.retrieved_at;
  if (!request.sha256 && ref.source?.sha256) request.sha256 = ref.source.sha256.toLowerCase();
  const sha = (ref.source?.sha256 || request.sha256 || "").toLowerCase();
  const sameFile = (other) => {
    const path = storedOf(other)[levelOf];
    if (path && new URL(path, refsUrl).href === src) return true;
    return Boolean(sha) && (other.source?.sha256 || "").toLowerCase() === sha;
  };
  for (const other of refs) {
    if (other === ref || !sameFile(other)) continue;
    for (const value of refLocations(other, levelOf)) request.also.push({ label: other.label || other.id, given: describe(value), value });
  }
}


// WHY faint and neutral (Zach, 2026-12-10): the cited value is the one answer, so it stays the bold red mark in focus;
// the other values read from the same file are context — a thin grey outline, a pale grey wash for words — that a
// reader can see the rest of the sheet's citations against, or switch off.
// WHY (Zach, 2026-12-10): the other values must read at a glance even in a small embed; blue keeps them apart from
// the cited red box without the amber/red "problem" colours, and opacity stays at or under 0.6 (the faint rule).
const ALSO_BOX = { name: "box", color: "#0969da", opacity: 0.6, width: 1.5 };
const ALSO_WORDS = { name: "highlight", color: "#54aeff", opacity: 0.35 };
const isAlso = (id) => String(id).startsWith("also-");
const alsoShown = () => remember("sh-open:also") !== "hidden";

function remember(key, value) {
  try {
    if (value === undefined) return localStorage.getItem(key);
    localStorage.setItem(key, value);
  } catch {
    // storage blocked (a private window, a sandboxed frame): the page works, it just forgets
  }
  return null;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
}

const hostOf = (url) => {
  try {
    return new URL(url).host.replace(/^www\./, "");
  } catch {
    return url;
  }
};
const day = (iso) => (iso ? String(iso).slice(0, 10) : "");
const fileName = (url) => {
  try {
    return decodeURIComponent(new URL(url, location.href).pathname.split("/").pop()) || url;
  } catch {
    return url;
  }
};

/**
 * The live link the browser highlights itself (CONTRACT §6), the same rule as `source-highlighter check`: a PDF opens
 * at its page with its quote searched (`#page=N&search="…"&phrase=true`, PDF open parameters + pdf.js), a web page at
 * its quote (a Text Fragment).
 */
// Python's urllib.parse.quote(value, safe=""): encodeURIComponent leaves !'()* alone, Python does not.
const percent = (value) => encodeURIComponent(value).replace(/[!'()*]/g, (char) => `%${char.charCodeAt(0).toString(16).toUpperCase()}`);

export function liveLink(url, kind, page, quote) {
  if (!url) return null;
  const bare = url.split("#")[0];
  if (kind === "pdf") {
    const parts = [];
    if (page) parts.push(`page=${page}`);
    if (quote && quote.trim()) parts.push(`search=${percent(`"${quote.trim()}"`)}`, "phrase=true");
    return parts.length ? `${bare}#${parts.join("&")}` : url;
  }
  if (kind === "html" && quote && quote.trim()) {
    const words = quote.trim().split(/\s+/);
    const encode = (term) => percent(term).replace(/-/g, "%2D");
    const directive = words.length === 1 ? encode(words[0]) : `${encode(words.slice(0, -1).join(" "))},${encode(words[words.length - 1])}`;
    return `${bare}#:~:text=${directive}`;
  }
  return url;
}

// ---- Details: folds (remembered) and its boundary drags (remembered) ----

function applyFold() {
  const open = remember("sh-open:details") === "open";
  body.classList.toggle("o-folded", !open);
  $(".o-details-toggle").setAttribute("aria-expanded", String(open));
}

function applyWidth(width) {
  details.style.width = `${Math.max(DETAILS_MIN, Math.min(DETAILS_MAX, width))}px`;
}

function draggable(handle, { onMove, onDone }) {
  // WHY pointer capture: the drag keeps going when the pointer leaves the thin handle.
  handle.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    handle.setPointerCapture(event.pointerId);
    document.documentElement.classList.add("o-dragging");
    const startX = event.clientX;
    const begin = onMove(0, true);
    const move = (moveEvent) => onMove(moveEvent.clientX - startX, false, begin);
    const up = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", up);
      handle.removeEventListener("pointercancel", up);
      document.documentElement.classList.remove("o-dragging");
      onDone?.();
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", up);
    handle.addEventListener("pointercancel", up);
  });
}

// ---- what to draw ----

/**
 * The request's places as module layers. A page box (or a whole page) is drawn as a box, text (a quote, an html range,
 * a markdown span) as a highlight, so a value that has both shows both. Anything that cannot address this kind of
 * source is kept as a problem to report, never dropped.
 */
function plan(kind, text) {
  const entries = []; // {id, given, location?, problem?}
  const wheres = request.whereValues || request.where.map((given) => ({ given }));
  wheres.forEach(({ given, value: known }, index) => {
    const id = `where-${index + 1}`;
    try {
      const value = known ?? (given.trim().startsWith("{") ? JSON.parse(given) : given);
      entries.push({ id, given, location: { ...asLocation(value, kind, text), id, label: request.label || undefined } });
    } catch (error) {
      entries.push({ id, given, problem: error.name === "Unconvertible" ? error.message : `cannot read it: ${error.message}` });
    }
  });
  const pages = entries.map((entry) => entry.location?.page).filter((page) => Number.isInteger(page));
  if (request.quote.trim()) {
    const quote = request.quote.trim();
    const already = entries.some((entry) => {
      const location = entry.location || {};
      return location.quote === quote || location.html?.text_quote?.exact === quote;
    });
    if (kind === "image") {
      entries.push({ id: "quote", given: `quote=${quote}`, problem: "an image has no text to search; the quote is shown above, the box marks the place", quiet: true });
    } else if (!already) {
      const location = kind === "pdf" && pages.length ? { page: pages[0], quote } : { quote };
      entries.push({ id: "quote", given: `quote=${quote}`, location: { ...location, id: "quote", label: request.label || undefined } });
    }
  }
  const geometry = (location) => location.box !== undefined || (location.page !== undefined && location.quote === undefined);
  const forced = request.style || remember("sh-open:style") || "";
  const boxes = entries.filter((entry) => entry.location && geometry(entry.location)).map((entry) => entry.location);
  const words = entries.filter((entry) => entry.location && !geometry(entry.location)).map((entry) => entry.location);
  const layers = [];
  // The other values go first, so the cited mark is painted over them. Hidden, they are still drawn (at no opacity) so
  // the count of where they are stays measured, not guessed.
  const also = request.also.map(({ label, given, value: known }, index) => {
    const id = `also-${index + 1}`;
    try {
      const value = known ?? (given.startsWith("{") ? JSON.parse(given) : given);
      return { id, label, given, location: { ...asLocation(value, kind, text), id, label: label || undefined } };
    } catch (error) {
      return { id, label, given, problem: error.name === "Unconvertible" ? error.message : `cannot read it: ${error.message}` };
    }
  });
  const shown = alsoShown();
  const alsoBoxes = also.filter((entry) => entry.location && geometry(entry.location)).map((entry) => entry.location);
  const alsoWords = also.filter((entry) => entry.location && !geometry(entry.location)).map((entry) => entry.location);
  if (alsoBoxes.length) layers.push({ locations: alsoBoxes, style: { ...ALSO_BOX, opacity: shown ? ALSO_BOX.opacity : 0 } });
  if (alsoWords.length) layers.push({ locations: alsoWords, style: { ...ALSO_WORDS, opacity: shown ? ALSO_WORDS.opacity : 0 } });
  if (boxes.length) layers.push({ locations: boxes, style: forced || "box" });
  if (words.length) layers.push({ locations: words, style: forced || "highlight" });
  if (!layers.length) layers.push({ locations: [], style: "highlight" });
  return { entries, also, layers };
}

/** The pages a PDF needs drawn: the one cited page, or every page when the places are on several or unknown. */
function pagesToShow(entries) {
  if (request.page) return request.page;
  const located = entries.filter((entry) => entry.location);
  const pages = new Set(located.map((entry) => entry.location.page).filter((page) => Number.isInteger(page)));
  const everyOneHasAPage = located.length > 0 && located.every((entry) => Number.isInteger(entry.location.page));
  return pages.size === 1 && everyOneHasAPage ? [...pages][0] : null;
}

// ---- state ----

const state = {
  kind: null,
  text: null,
  entries: [],
  also: [], // the other values on this stored copy: {id, label, given, location?, problem?}
  layers: [],
  view: null,
  shownPage: null, // a PDF drawn one page at a time: the page on screen (null: every page)
  citedPage: null,
  pageCount: null,
  first: null, // {marks, unresolved} of the cited view: what the status reports
  pin: null, // the stored copy's sha256 check: {ok, actual} | {unknown: reason}
};

function statusOf(result) {
  const resolvedIds = new Set(result.marks.map((mark) => String(mark.id)));
  const reasons = new Map(result.unresolved.filter((entry) => entry.location).map((entry) => [String(entry.location.id), entry.reason]));
  const reasonOf = (entry) => entry.problem || reasons.get(entry.id) || "not drawn";
  let counted = state.entries.filter((entry) => !entry.quiet);
  let located = counted.filter((entry) => entry.location && resolvedIds.has(entry.id));
  // A quote on a page with no text layer (a drawing, a scan) beside a box that marked the place: the words are shown in
  // the header, the box is the answer — the same as a quote on an image, so it is not counted as "not located".
  const textless = counted.filter((entry) => !located.includes(entry) && entry.location?.quote !== undefined && TEXTLESS.test(reasonOf(entry)));
  if (located.length && textless.length) {
    for (const entry of textless) entry.quiet = true;
    counted = counted.filter((entry) => !textless.includes(entry));
    located = counted.filter((entry) => entry.location && resolvedIds.has(entry.id));
  }
  const missing = counted.filter((entry) => !located.includes(entry));
  const cited = result.marks.filter((mark) => !isAlso(mark.id));
  const approximate = cited.find((mark) => mark.found && !mark.found.exact);
  const pages = [...new Set(cited.map((mark) => mark.page))].sort((a, b) => a - b);
  const where = state.kind === "pdf" || state.kind === "image" ? (state.kind === "pdf" && pages.length ? ` on page ${pages.join(", ")}` : "") : "";
  if (!counted.length) {
    const quiet = state.entries.find((entry) => entry.quiet);
    return { tone: "quiet", word: "no-place", text: quiet ? "Quote shown; an image has no text to search" : "No place given: showing the source" };
  }
  if (!located.length) return { tone: "warn", word: "not-located", text: `Not located: ${reasonOf(missing[0])}`, why: missing.map(reasonOf) };
  if (missing.length) return { tone: "warn", word: "partly", text: `Marked${where} · ${missing.length} not located`, why: missing.map(reasonOf) };
  if (approximate) {
    const edits = approximate.found.errors;
    return { tone: "warn", word: "approximate", text: `Marked approximately${where} (${edits} edit${edits === 1 ? "" : "s"} from the quote)` };
  }
  return { tone: "ok", word: "marked", text: `Marked${where}` };
}

function showStatus(status) {
  const node = $(".o-status");
  node.className = `o-status o-${status.tone}`;
  node.dataset.status = status.word;
  node.replaceChildren(el("i"), el("span", "", status.text));
  node.title = status.why ? status.why.join("\n") : "";
  body.dataset.status = status.word;
}

function showLinks() {
  const links = $(".o-links");
  links.replaceChildren();
  const live = liveLink(request.url, state.kind, state.citedPage, request.quote || state.entries.find((entry) => entry.location?.quote)?.location.quote);
  if (live) {
    const a = el("a", "o-live", `live ↗ ${hostOf(request.url)}`);
    a.href = live;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.title = "The original, highlighted by your browser itself where it can (a Text Fragment, or #page=N&search= for a PDF)";
    links.append(a);
  }
  const stored = el("a", "o-stored", `stored ↗${request.retrieved ? ` ${day(request.retrieved)}` : ""}`);
  stored.href = new URL(request.src, location.href).href;
  stored.target = "_blank";
  stored.rel = "noopener";
  stored.title = "The stored copy this mark is drawn on";
  links.append(stored);
}

function listWhere(result) {
  const list = $(".o-where");
  list.replaceChildren();
  const byId = new Map();
  for (const mark of result.marks) if (!byId.has(String(mark.id))) byId.set(String(mark.id), mark);
  const reasons = new Map(result.unresolved.filter((entry) => entry.location).map((entry) => [String(entry.location.id), entry.reason]));
  for (const entry of state.entries) {
    const item = el("li");
    item.dataset.id = entry.id;
    item.append(el("code", "", entry.given));
    const mark = byId.get(entry.id);
    if (entry.quiet) item.append(el("p", "o-faint", entry.problem || `shown above, not searched: ${reasons.get(entry.id)}`));
    else if (mark) {
      const how = mark.found ? (mark.found.exact ? "the exact words" : `approximately (${mark.found.errors} edit${mark.found.errors === 1 ? "" : "s"}): “${mark.found.text}”`) : "";
      const page = state.kind === "pdf" ? `page ${mark.page}` : "";
      const button = el("button", "o-jump", `Marked${page ? ` on ${page}` : ""}${how ? ` · ${how}` : ""}`);
      button.type = "button";
      button.addEventListener("click", () => state.view?.focus(entry.id));
      item.append(button);
    } else {
      const reason = entry.problem || reasons.get(entry.id) || "not drawn";
      item.append(el("p", "o-problem", PAGE_NOT_RENDERED.test(reason) ? `on page ${entry.location.page} (go back to it)` : `not located: ${reason}`));
    }
    list.append(item);
  }
  if (!state.entries.length) list.append(el("li", "o-faint", "No place was given: add where=<selector> or quote=<the source's words> to the link."));
}

/** Where each other value is: drawn here, on another page of the PDF, or not located (and why). */
function alsoWhere(result) {
  const drawn = new Set(result.marks.map((mark) => String(mark.id)));
  const reasons = new Map(result.unresolved.filter((entry) => entry.location).map((entry) => [String(entry.location.id), entry.reason]));
  return state.also.map((entry) => {
    if (drawn.has(entry.id)) return { entry, where: "here", mark: result.marks.find((mark) => String(mark.id) === entry.id) };
    const reason = entry.problem || reasons.get(entry.id) || "not drawn";
    if (PAGE_NOT_RENDERED.test(reason)) return { entry, where: "elsewhere", reason };
    return { entry, where: "missing", reason };
  });
}

function showAlso(result) {
  const toggle = $(".o-also");
  const section = $(".o-also-section");
  toggle.hidden = request.embed || !state.also.length;
  section.hidden = !state.also.length;
  body.dataset.also = state.also.length ? (alsoShown() ? "shown" : "hidden") : "";
  if (!state.also.length) return;
  const places = alsoWhere(result);
  const count = (where) => places.filter((place) => place.where === where).length;
  const [here, elsewhere, missing] = [count("here"), count("elsewhere"), count("missing")];
  Object.assign(toggle.dataset, { here: String(here), elsewhere: String(elsewhere), missing: String(missing) });
  toggle.querySelector("input").checked = alsoShown();
  const paged = state.kind === "pdf" && state.shownPage !== null;
  const parts = [paged ? `${here} on this page` : `${here} marked`];
  if (elsewhere) parts.push(`${elsewhere} on other pages`);
  if (missing) parts.push(`${missing} not located`);
  const total = state.also.length;
  $(".o-also-text").textContent = `${total} other mark${total === 1 ? "" : "s"} · ${parts.join(" · ")}`;
  toggle.title = "The other values cited from this same stored copy, drawn faint. Untick to hide them (remembered).";

  const list = $(".o-also-list");
  list.replaceChildren();
  for (const place of places) {
    const { entry } = place;
    const item = el("li");
    item.dataset.id = entry.id;
    if (entry.label) item.append(el("b", "o-also-label", entry.label));
    item.append(el("code", "", entry.given));
    if (place.where === "here") {
      const page = state.kind === "pdf" ? ` on page ${place.mark.page}` : "";
      const button = el("button", "o-jump", `Marked${page}`);
      button.type = "button";
      button.addEventListener("click", () => focusAlso(entry));
      item.append(button);
    } else if (place.where === "elsewhere") {
      const button = el("button", "o-jump", `on page ${entry.location.page} — go there`);
      button.type = "button";
      button.addEventListener("click", () => focusAlso(entry));
      item.append(button);
    } else {
      item.append(el("p", "o-problem", `not located: ${place.reason}`));
    }
    list.append(item);
  }
}

/** A faint label beside each other value, shown while the pointer is on it or after it was picked from the list. */
function labelAlso() {
  for (const mark of host.querySelectorAll(".sh-mark[data-id^='also-']")) {
    const entry = state.also.find((also) => also.id === mark.dataset.id);
    const overlay = mark.closest(".sh-overlay");
    if (!entry?.label || !overlay) continue;
    const chip = el("span", "o-also-chip", entry.label);
    chip.dataset.for = entry.id;
    chip.hidden = true;
    Object.assign(chip.style, { left: mark.style.left, top: mark.style.top });
    overlay.append(chip);
    mark.addEventListener("pointerenter", () => { chip.hidden = !alsoShown(); });
    mark.addEventListener("pointerleave", () => { if (!chip.classList.contains("o-picked")) chip.hidden = true; });
  }
}

async function focusAlso(entry) {
  if (!alsoShown()) await setAlso(true);
  const page = entry.location?.page;
  if (state.kind === "pdf" && state.shownPage !== null && Number.isInteger(page) && page !== state.shownPage) await draw(page);
  for (const chip of host.querySelectorAll(".o-also-chip")) {
    const picked = chip.dataset.for === entry.id;
    chip.classList.toggle("o-picked", picked);
    chip.hidden = !picked;
  }
  await state.view?.focus(entry.id);
}

async function setAlso(shown) {
  remember("sh-open:also", shown ? "shown" : "hidden");
  body.dataset.ready = "";
  state.layers = plan(state.kind, state.text).layers;
  await state.view.update({ layers: state.layers });
  afterDraw(state.view.result, { scroll: false });
  body.dataset.ready = "1";
}

function showSource() {
  const list = $(".o-source");
  list.replaceChildren();
  const row = (term, value) => {
    if (value === null || value === undefined || value === "") return;
    list.append(el("dt", "", term));
    const dd = el("dd");
    if (value instanceof Node) dd.append(value);
    else dd.textContent = value;
    list.append(dd);
  };
  const stored = el("a", "", fileName(request.src));
  stored.href = new URL(request.src, location.href).href;
  stored.target = "_blank";
  stored.rel = "noopener";
  row("Stored copy", stored);
  row("Kind", state.kind + (state.pageCount && state.kind === "pdf" ? ` · ${state.pageCount} page${state.pageCount === 1 ? "" : "s"}` : ""));
  if (request.url) {
    const live = el("a", "", request.url);
    live.href = request.url;
    live.target = "_blank";
    live.rel = "noopener noreferrer";
    row("Original", live);
  }
  row("Retrieved", request.retrieved ? request.retrieved.replace("T", " ").replace("Z", " UTC") : "");
  if (state.pin) {
    if (state.pin.unknown) row("sha256", `not checked: ${state.pin.unknown}`);
    else if (state.pin.ok) row("sha256", `${state.pin.actual.slice(0, 16)}… matches the cited copy`);
    else {
      const node = el("span", "o-problem", `this copy is ${state.pin.actual.slice(0, 16)}…, the citation names ${request.sha256.slice(0, 16)}…: the stored bytes are not the cited ones`);
      row("sha256", node);
    }
  }
}

// ---- drawing ----

function readableZoom(current) {
  const [low, high] = READABLE[state.kind] || [1, 1.5];
  if (current < low) return low;
  if (current > high) return high;
  return null;
}

async function draw(page, { initial = false } = {}) {
  state.view?.destroy();
  state.shownPage = page;
  host.replaceChildren();
  body.dataset.ready = "";
  const zoomChoice = request.zoom || remember("sh-open:zoom") || "";
  const view = highlight(host, {
    source: state.text !== null ? { kind: state.kind, url: state.srcUrl, text: state.text } : { kind: state.kind, url: state.srcUrl },
    layers: state.layers,
    zoom: zoomChoice && zoomChoice !== "fit" ? Number(zoomChoice) : "fit",
    page: page ?? undefined,
    pdfjs: new URL(request.pdfjs, location.href).href,
  });
  state.view = view;
  let result = await view.ready;
  if (!zoomChoice) {
    const better = readableZoom(view.zoom);
    if (better !== null) {
      await view.focus(result.marks.find((mark) => !isAlso(mark.id))?.id ?? "", { zoom: better });
      result = view.result;
    }
  }
  state.pageCount = view.pageCount ?? state.pageCount;
  if (initial || state.first === null) state.first = result;
  updatePages();
  afterDraw(result, { scroll: true });
  if (!request.embed) showSource();
  body.dataset.ready = "1";
  return result;
}

/** After the marks are (re)drawn: the cited mark in focus, the other values labelled, counted and listed. */
function afterDraw(result, { scroll }) {
  const first = host.querySelector(".sh-mark:not([data-id^='also-'])");
  if (first) {
    if (scroll) centerInScrollers(first);
    first.classList.add("sh-focus");
  }
  labelAlso();
  showAlso(result);
  if (!request.embed) listWhere(result);
}

function updatePages() {
  const nav = $(".o-pages");
  const paged = state.kind === "pdf" && state.shownPage !== null && state.pageCount > 1;
  nav.hidden = !paged;
  if (!paged) return;
  $(".o-pos").textContent = `page ${state.shownPage} of ${state.pageCount}`;
  $(".o-prev").disabled = state.shownPage <= 1;
  $(".o-next").disabled = state.shownPage >= state.pageCount;
  const away = state.citedPage && state.shownPage !== state.citedPage;
  nav.classList.toggle("o-away", Boolean(away));
  nav.title = away ? `The cited place is on page ${state.citedPage}` : "";
}

async function checkPin() {
  if (!request.sha256) return;
  if (!globalThis.crypto?.subtle) {
    state.pin = { unknown: "this page cannot hash files (not a secure context)" };
    return;
  }
  try {
    const bytes = await (await fetch(state.srcUrl)).arrayBuffer();
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    const actual = Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
    state.pin = { ok: actual === request.sha256, actual };
  } catch (error) {
    state.pin = { unknown: error.message };
  }
}

function emptyState(title, lines) {
  const box = el("div", "o-empty");
  const inner = el("div", "o-empty-in");
  inner.append(el("b", "", title));
  for (const line of lines) inner.append(typeof line === "string" ? el("p", "", line) : line);
  box.append(inner);
  host.replaceChildren(box);
}

async function main() {
  let refsProblem = null;
  if (request.refs) {
    try {
      await fromRefs();
    } catch (error) {
      refsProblem = error;
    }
  }
  body.classList.toggle("o-embed", request.embed);
  $(".o-head").hidden = request.embed;
  if (!request.embed) {
    applyFold();
    applyWidth(Number(remember("sh-open:details-width")) || 340);
    $(".o-details-toggle").addEventListener("click", () => {
      remember("sh-open:details", remember("sh-open:details") === "open" ? "folded" : "open");
      applyFold();
    });
    draggable($(".o-split"), {
      onMove(dx, starting, begin) {
        if (starting) return details.getBoundingClientRect().width;
        applyWidth(begin - dx); // the panel is on the right: dragging left widens it
        return begin;
      },
      onDone() {
        remember("sh-open:details-width", String(Math.round(details.getBoundingClientRect().width)));
      },
    });
  }
  $(".o-label").textContent = request.label || (request.src ? fileName(request.src) : "Source");
  $(".o-quote").textContent = request.quote;
  $(".o-quote").hidden = !request.quote;
  document.title = `${request.label || (request.src ? fileName(request.src) : "Source")} · source`;

  if (refsProblem) {
    showStatus({ tone: "bad", word: "error", text: `Can't read the reference set: ${refsProblem.message}` });
    emptyState("Can't read the reference set.", [refsProblem.message]);
    body.dataset.ready = "error";
    return;
  }
  if (!request.src) {
    showStatus({ tone: "quiet", word: "no-source", text: "Nothing to open" });
    emptyState("Nothing to open yet.", [
      "This page shows a stored source at the place a value was read from. Give it the file and the place:",
      el("code", "", "open.html?src=datasheet.pdf&where=page%3D2%26xywh%3Dpercent%3A61%2C40%2C7%2C2&quote=Rated%20torque"),
    ]);
    body.dataset.ready = "1";
    return;
  }

  state.kind = request.kind || sourceKind(request.src);
  try {
    state.srcUrl = new URL(request.src, location.href).href;
    if (state.kind === "text" || state.kind === "markdown") {
      const response = await fetch(state.srcUrl);
      if (!response.ok) throw new Error(`could not fetch ${state.srcUrl}: HTTP ${response.status}`);
      state.text = await response.text();
    }
    const { entries, also, layers } = plan(state.kind, state.text);
    state.entries = entries;
    state.also = also;
    state.layers = layers;
    const page = state.kind === "pdf" ? pagesToShow(entries) : null;
    state.citedPage = page;
    await checkPin();
    await draw(page, { initial: true });
    if (state.citedPage === null && state.first.marks.length) state.citedPage = state.first.marks[0].page;
    const status = statusOf(state.first);
    if (state.pin && state.pin.ok === false) {
      status.tone = "warn";
      status.text += " · the stored bytes are not the cited ones";
    }
    showStatus(status);
    if (!request.embed) {
      listWhere(state.first); // again: the status may have set a textless quote aside as shown, not searched
      showLinks();
    }
    if (request.embed) {
      const full = $(".o-open-full");
      const url = new URL(location.href);
      url.searchParams.delete("embed");
      full.href = url.href;
      full.hidden = false;
      full.dataset.tone = status.tone;
      full.textContent = status.tone === "ok" || status.tone === "quiet" ? "Open ↗" : `${status.text} · Open ↗`;
    }
  } catch (error) {
    showStatus({ tone: "bad", word: "error", text: `Can't open the stored copy: ${error.message}` });
    const lines = [`${fileName(request.src)} could not be shown (${error.message}).`];
    if (location.protocol === "file:") lines.push("A page opened from a file can read other files only when the browser allows it; serve the folder instead: python3 -m http.server --directory <folder>.");
    emptyState("Can't open the stored copy.", lines);
    if (!request.embed) showLinks();
    body.dataset.ready = "error";
  }
}

// ---- controls ----

$(".o-prev").addEventListener("click", () => state.shownPage > 1 && draw(state.shownPage - 1));
$(".o-next").addEventListener("click", () => state.shownPage < state.pageCount && draw(state.shownPage + 1));
const styleSelect = $(".o-style");
styleSelect.value = request.style || remember("sh-open:style") || "";
styleSelect.addEventListener("change", () => {
  remember("sh-open:style", styleSelect.value);
  const { layers } = plan(state.kind, state.text);
  state.layers = layers;
  draw(state.shownPage);
});
$(".o-also input").addEventListener("change", (event) => setAlso(event.target.checked));
const zoomSelect = $(".o-zoom");
zoomSelect.value = request.zoom || remember("sh-open:zoom") || "";
zoomSelect.addEventListener("change", () => {
  remember("sh-open:zoom", zoomSelect.value);
  draw(state.shownPage);
});
document.addEventListener("keydown", (event) => {
  if (event.target.closest("select, input, textarea") || event.metaKey || event.ctrlKey || event.altKey) return;
  if (event.key === "ArrowLeft" && !$(".o-pages").hidden) $(".o-prev").click();
  if (event.key === "ArrowRight" && !$(".o-pages").hidden) $(".o-next").click();
});

window.sourceOpen = { request, state, draw, liveLink };
await main();
