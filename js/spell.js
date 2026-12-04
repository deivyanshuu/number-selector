/* English spellings of an Indic (IAST) name: a port of Divine Names/scripts/spell.py. Keep the two in step.
   Codes: (none) standard · H Hindi (silent a dropped) · T South Indian th · S ś as s · X kṣ as x · G jñ as gy/gn
   W v kept after a consonant · C chh as ch · O au as ou/ow · R ṛ as ru · A ā/ī/ū as aa/ee/oo · N anusvāra as n */
(function (root) {
  "use strict";
  const MAX_SITES = 3, MAX_A = 2;
  const VOW = ["ai", "au", "a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "e", "o"];
  const CON = ["kṣ", "jñ", "kh", "gh", "ch", "jh", "ṭh", "ḍh", "th", "dh", "ph", "bh",
    "k", "g", "ṅ", "c", "j", "ñ", "ṭ", "ḍ", "ṇ", "t", "d", "n", "p", "b", "m", "y", "r", "l", "v", "ś", "ṣ", "s", "h", "ḻ"];
  const OTH = ["ṃ", "ḥ", "m̐", "'"];
  const BASE = { a: "a", "ā": "a", i: "i", "ī": "i", u: "u", "ū": "u", "ṛ": "ri", "ṝ": "ri", "ḷ": "l", e: "e",
    ai: "ai", o: "o", au: "au",
    "kṣ": "ksh", "jñ": "jn", kh: "kh", gh: "gh", ch: "chh", jh: "jh", "ṭh": "th", "ḍh": "dh", th: "th",
    dh: "dh", ph: "ph", bh: "bh", k: "k", g: "g", "ṅ": "n", c: "ch", j: "j", "ñ": "n", "ṭ": "t",
    "ḍ": "d", "ṇ": "n", t: "t", d: "d", n: "n", p: "p", b: "b", m: "m", y: "y", r: "r", l: "l",
    v: "v", "ś": "sh", "ṣ": "sh", s: "s", h: "h", "ḻ": "l" };
  const TOKS = VOW.concat(CON, OTH).sort((x, y) => y.length - x.length);  // stable: same order as Python's sorted
  const VSET = new Set(VOW), CSET = new Set(CON);
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

  function tokenize(w) {
    const out = []; let i = 0;
    while (i < w.length) {
      let hit = null;
      for (const t of TOKS) if (w.startsWith(t, i)) { hit = t; break; }
      if (hit) { out.push(hit); i += hit.length; } else { out.push(w[i]); i += 1; }
    }
    return out;
  }

  function schwaDrop(toks, finalOk) {
    const drop = new Set(), n = toks.length;
    const vowelAt = (i) => i >= 0 && i < n && VSET.has(toks[i]) && !drop.has(i);
    if (finalOk) drop.add(n - 1);
    for (let i = n - 2; i > 0; i--) {
      if (toks[i] !== "a" || drop.has(i)) continue;
      if (i - 2 >= 0 && CSET.has(toks[i - 1]) && vowelAt(i - 2) && i + 2 < n && CSET.has(toks[i + 1]) && vowelAt(i + 2)) {
        if (toks[i + 1] === "h" && ["k", "g", "c", "j", "t", "d", "p", "b", "s", "ṭ", "ḍ"].includes(toks[i - 1])) continue;
        drop.add(i);
      }
    }
    return drop;
  }

  const V = "aāiīuūṛṝeo";
  const C1 = "(kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdnpbmyrlvśṣshṇ])";
  const RX_SINGLE = new RegExp("[" + V + "]" + C1 + "a$");
  const RX_NASAL1 = /[ṃnṇñṅm](kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgcjṭḍtdpb])a$/;
  const RX_NASAL2 = /ṃ[śṣsh]a$/, RX_RVA = /[aāiīuūeo]rva$/;
  const RX_PLAINH = /(?<![kgcjṭḍtdpb])ha$/;
  const RX_V = new RegExp("[" + V + "]", "g");
  function finalDropOk(iast) {
    const parts = iast.split(" "), w = parts[parts.length - 1];
    let single = RX_SINGLE.test(w);
    const nasal = RX_NASAL1.test(w) || RX_NASAL2.test(w) || RX_RVA.test(w);
    const plainH = RX_PLAINH.test(w);
    if (single && (plainH || (w.endsWith("ya") && !"aā".includes(w.slice(-3, -2))) || w.slice(-4).includes("ṛ"))) single = false;
    return (single || nasal) && (w.match(RX_V) || []).length >= 2;
  }

  function anusvara(nxt) {
    if (nxt && "pbm".includes(nxt[0])) return "m";
    if (nxt && "kgcjṭḍtdnñṅṇ".includes(nxt[0])) return "n";
    return "m";
  }

  function sites(iast) {
    const w = iast.toLowerCase().replace(/'/g, "").replace(/m̐/g, "ṃ");
    const toks = tokenize(w), slots = [], n = toks.length;
    toks.forEach((t, i) => {
      const prev = i ? toks[i - 1] : "", nxt = i + 1 < n ? toks[i + 1] : "";
      if (t === "ṃ") {
        if (["ś", "ṣ", "s", "h"].includes(nxt)) { slots.push([["m", ""], ["n", "N"]]); return; }
        slots.push([[anusvara(has(BASE, nxt) ? BASE[nxt] : nxt), ""]]); return;
      }
      if (t === "ḥ") { slots.push([[i === n - 1 ? "" : "h", ""]]); return; }
      if (!has(BASE, t)) { slots.push([[t, ""]]); return; }
      let opts = [[BASE[t], ""]];
      if (t === "ā") opts.push(["aa", "A"]);
      else if (t === "ī") opts.push(["ee", "A"]);
      else if (t === "ū") opts.push(["oo", "A"]);
      else if (t === "ṛ") opts.push(["ru", "R"]);
      else if (t === "ś") opts.push(["s", "S"]);
      else if (t === "kṣ") opts.push(["x", "X"]);
      else if (t === "jñ") opts.push(["gy", "G"], ["gn", "G"]);
      else if (t === "ch") opts.push(["ch", "C"]);
      else if (t === "c" && nxt === "ch") opts.push(["", "C"], ["c", "C"]);
      else if (t === "au") opts.push(["ou", "O"], ["ow", "O"]);
      else if (t === "v" && has(BASE, prev) && "sdtjhk".includes(BASE[prev].slice(-1))) opts = [["w", ""], ["v", "W"]];
      slots.push(opts);
    });
    return { toks, slots };
  }

  function* combinations(arr, k, start = 0, acc = []) {
    if (acc.length === k) { yield acc.slice(); return; }
    for (let i = start; i < arr.length; i++) { acc.push(arr[i]); yield* combinations(arr, k, i + 1, acc); acc.pop(); }
  }
  function* product(lists, i = 0, acc = []) {
    if (i === lists.length) { yield acc.slice(); return; }
    for (const x of lists[i]) { acc.push(x); yield* product(lists, i + 1, acc); acc.pop(); }
  }
  const codeStr = (set) => [...set].sort().join("");

  // all spellings of a one-word IAST name: Map(Spelling -> codes); the standard spelling has codes ""
  function spellings(iast, maxSites = MAX_SITES) {
    const out = new Map();
    const { toks, slots } = sites(iast);
    if (!toks.length) return out;
    const varIdx = []; slots.forEach((s, i) => { if (s.length > 1) varIdx.push(i); });
    const fd = finalDropOk(iast) && toks[toks.length - 1] === "a";
    const hindi = schwaDrop(toks, fd);
    const styles = [["", new Set()]];
    if (fd) styles.push(["H", new Set([toks.length - 1])]);
    const onlyFinal = hindi.size === 1 && hindi.has(toks.length - 1);
    if (hindi.size && !onlyFinal) styles.push(["H", hindi]);
    const hasT = toks.includes("t"), nT = toks.length;
    for (let k = 0; k <= Math.min(maxSites, varIdx.length); k++) {
      for (const combo of combinations(varIdx, k)) {
        const lists = combo.map((i) => { const r = []; for (let j = 1; j < slots[i].length; j++) r.push(j); return r; });
        for (const picks of product(lists)) {
          const sel = new Map(); combo.forEach((i, j) => sel.set(i, picks[j]));
          if (combo.filter((i) => slots[i][sel.get(i)][1] === "A").length > MAX_A) continue;
          const codes = new Set(combo.map((i) => slots[i][sel.get(i)][1]));
          for (const [sty, drop] of styles) {
            for (const south of (hasT ? [false, true] : [false])) {
              const parts = [];
              slots.forEach((s, i) => {
                let txt = s[sel.has(i) ? sel.get(i) : 0][0];
                if (drop.has(i) && toks[i] === "a") txt = "";
                if (south && toks[i] === "t") txt = "th";
                parts.push(txt);
              });
              if (drop.size && sel.has(nT - 2) && toks[nT - 2] === "ś" && drop.has(nT - 1) && slots[nT - 2][sel.get(nT - 2)][1] === "S") continue;
              let sp = parts.join("");
              if (!sp) continue;
              sp = sp[0].toUpperCase() + sp.slice(1);
              const cs = new Set(codes); if (sty) cs.add(sty); if (south) cs.add("T");
              const c = codeStr(cs);
              if (!out.has(sp) || c.length < out.get(sp).length) out.set(sp, c);
            }
          }
        }
      }
    }
    // Hindi epenthesis: a final r + nasal cluster is spoken with an a between (Karan, Dharam, Karam)
    if (/r[ṇmn]a$/.test(iast)) {
      for (const [sp, c] of [...out.entries()]) {
        if (/r[nm]a$/.test(sp)) {
          const e = sp.slice(0, -2) + "a" + sp.slice(-2, -1);
          const c2 = codeStr(new Set([...c, "H"]));
          if (!out.has(e)) out.set(e, c2);
        }
      }
    }
    return out;
  }

  function standard(iast) {
    const { slots } = sites(iast);
    const s = slots.map((sl) => sl[0][0]).join("");
    return s ? s[0].toUpperCase() + s.slice(1) : s;
  }

  root.NameSpell = { spellings, standard, tokenize, finalDropOk };
})(typeof window !== "undefined" ? window : globalThis);
