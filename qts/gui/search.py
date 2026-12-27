"""The dashboard's search bar: finds a ticker or company among every US-listed security while you type.

st.selectbox compared the text with all 16,000 options and rebuilt its list on every key press (60-280 ms each, so
typing lagged). This one keeps the list in the browser, scans it once per key press and draws the best few rows; the
server hears about it only when a row is chosen. No Streamlit here: app.py mounts it with st.components.v2.
"""
from __future__ import annotations

import hashlib
import re


def payload(names: dict, popular=()) -> dict:
    """What the browser needs, once: 'TICKER<tab>name' lines, the tickers to rank first, and a version stamp."""
    one = lambda s: re.sub(r"\s+", " ", str(s or "")).strip()                               # noqa: E731
    rows = "\n".join(f"{one(t)}\t{one(names[t])}" for t in sorted(names))
    pop = ",".join(sorted(set(popular) & set(names)))
    return {"v": hashlib.md5(f"{rows}|{pop}".encode()).hexdigest()[:12], "rows": rows, "popular": pop}


def picked(value) -> str:
    """'NVDA|1766800000000' (the stamp makes choosing the same ticker twice a new event) -> 'NVDA'."""
    return str(value or "").rsplit("|", 1)[0].strip()


CSS = """
.qs{position:relative;font-family:var(--st-font);font-size:1rem}
.qs input{width:100%;box-sizing:border-box;height:2.5rem;padding:0 .75rem;font:inherit;color:var(--st-text-color);
  background:var(--st-secondary-background-color);border:1px solid var(--st-border-color,transparent);
  border-radius:var(--st-base-radius,.5rem);outline:none}
.qs input:focus{border-color:var(--st-primary-color)}
.qs input::placeholder{color:var(--st-text-color);opacity:.6}
.qs ul{position:absolute;z-index:999990;left:0;right:0;top:calc(100% + 4px);margin:0;padding:4px 0;list-style:none;
  background:var(--st-background-color);border:1px solid var(--st-border-color,rgba(128,128,128,.4));
  border-radius:var(--st-base-radius,.5rem);box-shadow:0 6px 20px rgba(0,0,0,.3);max-height:60vh;overflow:auto}
.qs ul[hidden]{display:none}
.qs li{margin:0;padding:6px 12px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  color:var(--st-text-color);font-size:.95rem}
.qs li b{display:inline-block;min-width:5.5em}
.qs li[aria-selected=true]{background:var(--st-secondary-background-color)}
"""

JS = r"""
const MAX = 12;

function load(d) {                                     // parsed once per list, kept for later runs of the page
  const c = window.__qtsNames;
  if (c && c.v === d.v) return c;
  const pop = new Set(d.popular.split(','));
  const T = [], N = [], L = [], P = [];
  for (const row of d.rows.split('\n')) {
    const i = row.indexOf('\t'), t = row.slice(0, i), n = row.slice(i + 1);
    T.push(t); N.push(n); L.push(' ' + n.toLowerCase()); P.push(pop.has(t));
  }
  return (window.__qtsNames = {v: d.v, T, N, L, P});
}

function find(D, text) {
  const q = text.trim().replace(/^\/+/, '').trim().toLowerCase();
  if (!q) return [];
  const up = q.toUpperCase().replace(/\./g, '-'), sq = ' ' + q, words = q.split(/\s+/);
  const best = [];                                     // [score, index], the MAX lowest scores in order
  for (let i = 0; i < D.T.length; i++) {
    const t = D.T[i], n = D.L[i];
    const pre = t.startsWith(up), at = n.indexOf(q);
    let s;
    if (t === up) s = 0;
    else if (pre) s = (D.P[i] ? 1000 : 2000) + t.length;
    else if (at === 1) s = (D.P[i] ? 1000 : 3000) + n.length;
    else if (at > 0 && n.indexOf(sq) >= 0) s = (D.P[i] ? 3500 : 4000) + n.length;
    else if (at > 0 || t.indexOf(up) > 0) s = 5000 + n.length;
    else if (words.length > 1 && words.every(w => n.indexOf(w) >= 0 || t.toLowerCase() === w)) s = 6000 + n.length;
    else continue;
    if (best.length === MAX && s >= best[MAX - 1][0]) continue;
    let k = best.length;
    while (k > 0 && best[k - 1][0] > s) k--;
    best.splice(k, 0, [s, i]);
    if (best.length > MAX) best.pop();
  }
  const out = best.map(([s, i]) => ({t: D.T[i], n: D.N[i]}));
  if (!(best.length && best[0][0] === 0) && /^\^?[a-z0-9][a-z0-9.\-=]{0,9}$/.test(q))
    out.push({t: q.toUpperCase(), n: 'open as typed (not in the US list)', raw: true});
  return out;
}

export default function (component) {
  const {data, parentElement, setTriggerValue} = component;
  let S = parentElement.__qs;
  if (!S) {
    S = parentElement.__qs = {hits: [], at: 0};
    const box = document.createElement('div'); box.className = 'qs';
    const inp = document.createElement('input'), ul = document.createElement('ul');
    Object.assign(inp, {type: 'text', placeholder: 'Search a ticker or company (press / )', autocomplete: 'off',
                        spellcheck: false});
    const attr = {role: 'combobox', 'aria-label': 'Search a ticker or company', 'aria-expanded': 'false',
                  'aria-controls': 'qs-list', 'aria-autocomplete': 'list'};
    for (const k in attr) inp.setAttribute(k, attr[k]);
    ul.id = 'qs-list'; ul.setAttribute('role', 'listbox'); ul.hidden = true;
    box.append(inp, ul); parentElement.appendChild(box);
    const show = on => { ul.hidden = !on; inp.setAttribute('aria-expanded', String(on)); };
    const mark = i => {
      S.at = i;
      [...ul.children].forEach((li, k) => li.setAttribute('aria-selected', String(k === i)));
      const li = ul.children[i];
      if (li) { li.scrollIntoView({block: 'nearest'}); inp.setAttribute('aria-activedescendant', li.id); }
      else inp.removeAttribute('aria-activedescendant');
    };
    const draw = () => {
      S.hits = find(S.D, inp.value);
      ul.replaceChildren(...S.hits.map((h, i) => {
        const li = document.createElement('li'), b = document.createElement('b');
        li.id = 'qs-' + i; li.dataset.i = i; li.setAttribute('role', 'option');
        b.textContent = h.t; li.append(b, ' ' + h.n);
        return li;
      }));
      show(S.hits.length > 0); mark(0);
    };
    const go = t => {
      S.send('go', t + '|' + Date.now());
      inp.value = ''; S.hits = []; show(false);
    };
    inp.addEventListener('input', draw);
    inp.addEventListener('focus', () => { if (inp.value) draw(); });
    inp.addEventListener('blur', () => show(false));
    inp.addEventListener('keydown', e => {
      if (e.isComposing || e.keyCode === 229) return;  // Enter that only finishes a Korean / Japanese syllable
      const n = S.hits.length;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (ul.hidden) return draw();
        if (n) mark((S.at + (e.key === 'ArrowDown' ? 1 : n - 1)) % n);
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (ul.hidden && inp.value.trim()) draw();
        const h = S.hits[S.at];
        if (h) go(h.t); else if (inp.value.trim()) go(inp.value.trim());
      } else if (e.key === 'Escape') {
        if (ul.hidden) inp.value = ''; else show(false);
      }
    });
    ul.addEventListener('mousedown', e => e.preventDefault());                  // keep the focus in the box
    ul.addEventListener('mousemove', e => {
      const li = e.target.closest('li'); if (li && +li.dataset.i !== S.at) mark(+li.dataset.i);
    });
    ul.addEventListener('click', e => { const li = e.target.closest('li'); if (li) go(S.hits[+li.dataset.i].t); });
  }
  S.send = setTriggerValue;
  S.D = load(data);
}
"""
