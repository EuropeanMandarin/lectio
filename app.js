// Lectio – ohne Fremdbibliotheken. Texte, Wörterbücher und Lernstand sind getrennt (siehe README).
const $ = (s, e = document) => e.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TAG = 864e5, ABSTAND = [0, 1, 3, 7, 16, 35], WOCHE = 15;
const app = $('#app');
const cache = {};
const hole = p => cache[p] ??= fetch('data/' + p).then(r => { if (!r.ok) throw Error(p); return r.json(); }).catch(e => { delete cache[p]; throw e; });

// ---------- Lernstand (nur auf diesem Gerät) ----------
const LEER = () => ({ v: 1, w: {}, ue: {}, woche: {}, hilfe: {}, nt: {}, ueb: '' });
let st = LEER();
try { const x = JSON.parse(localStorage.getItem('lectio')); if (x?.v === 1) st = { ...LEER(), ...x }; } catch { }
function sichern() { try { localStorage.setItem('lectio', JSON.stringify(st)); return true; } catch { melde('Der Lernstand konnte nicht gespeichert werden.'); return false; } }
let mt; function melde(t) { $('#meldung')?.remove(); const d = document.createElement('div'); d.id = 'meldung'; d.role = 'status'; d.textContent = t; document.body.append(d); clearTimeout(mt); mt = setTimeout(() => d.remove(), 4000); }

function merke(lang, l, stufe, bed) {
  const k = lang + ':' + l, heute = new Date().toDateString();
  const e = st.w[k] ??= { n: 0, schwer: 0, fach: 0, faellig: 0, ts: 0, tag: '', stufe: 0, bed: [] };
  if (e.tag !== heute) { e.tag = heute; e.stufe = 0; e.n++; }
  if (stufe > e.stufe) { e.schwer += stufe - e.stufe; e.stufe = stufe; }
  if (stufe === 3) { if (!bed) e.art = true; else if (!e.bed.includes(bed)) e.bed = [...e.bed, bed].slice(-3); if (e.fach > 0) { e.fach = 0; e.faellig = 0; } }
  e.aus = false; e.ts = Date.now(); sichern();
}
const aktiv = lang => Object.entries(st.w).filter(([k, e]) => k.startsWith(lang + ':') && !e.aus && (e.bed.length || e.art));
function wochenliste(lang) {
  let w = st.woche[lang];
  if (!w || Date.now() - w.s > 7 * TAG) w = st.woche[lang] = { s: Date.now(), k: [] };
  w.k = w.k.filter(k => st.w[k] && !st.w[k].aus);
  for (const [k] of aktiv(lang).sort((a, b) => b[1].schwer - a[1].schwer || b[1].ts - a[1].ts)) { if (w.k.length >= WOCHE) break; if (!w.k.includes(k)) w.k.push(k); }
  sichern(); return w;
}

// Bild mit Nachweis; der Klick öffnet die große Fassung, wenn es eine gibt
const bild = (b, art) => !b ? '' : `<figure class="bild ${art}">${b.gross ? `<button data-gross="${esc(b.gross)}" aria-label="Bild vergrößern">` : ''}<img src="bilder/${esc(b.datei)}" width="${b.b}" height="${b.h}" alt="${esc(b.alt)}">${b.gross ? '</button>' : ''}<figcaption><a href="${esc(b.u)}" target="_blank" rel="noopener">${esc(b.titel)}</a><br>${esc(b.angabe)}</figcaption></figure>`;
document.addEventListener('click', e => {
  const k = e.target.closest('[data-gross]'); if (!k) return;
  const d = document.createElement('dialog'), i = new Image(), z = document.createElement('button');
  i.src = 'bilder/' + k.dataset.gross; i.alt = $('img', k).alt; z.textContent = 'Schließen'; z.className = 'knopf'; d.append(z, i); document.body.append(d);
  d.onclick = () => d.close(); d.onclose = () => { d.remove(); k.focus(); }; d.showModal();
});

// ---------- Texte ----------
// Raum einer Sprache: Grund und Bilder für Tag und Nacht. Fehlt er, gilt der Raum des Lateinischen.
const nacht = () => document.documentElement.dataset.thema === 'nacht' ? 'nacht' : 'tag';
let raumJetzt = null;
function setzeRaum(sp) {
  raumJetzt = sp; const e = document.documentElement.style, setze = (n, v) => v ? e.setProperty(n, v) : e.removeProperty(n);
  for (const k of ['tag', 'nacht']) { const r = sp?.raum?.[k]; setze('--grund-' + k, r && `url("${new URL('bilder/' + r.grund, document.baseURI)}")`); setze(`--start-${k}`, r?.kraft?.[0]); setze(`--lesen-${k}`, r?.kraft?.[1]); }
  const r = sp?.raum?.[nacht()]; for (const n of ['bg', 'auf', 'field', 'line', 'red', 'mut', 'punkt']) setze('--' + n, r?.farben?.[n]);   // eigene Farben der Sprache
  setze('--breit', r?.breite?.[0]); setze('--schmal', r?.breite?.[1]);
  $('meta[name=theme-color]').content = r?.farben?.bg || (nacht() === 'nacht' ? '#1d1312' : '#f7f3e9');
}
const tagNr = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / TAG);
let schub = 0, malEnde = null, blende;
addEventListener('thema', () => { setzeRaum(raumJetzt); malEnde?.(); });
// Zeichen vor dem Text: die Form, in der er überliefert wurde (`form` in texte.json)
const FORM = {
  rolle: '<rect x="4.5" y="5" width="5" height="22" rx="2.5"/><path d="M9.5 8H27c-1.6 2.6-1.6 5.4 0 8s1.6 5.4 0 8H9.5M13.5 13h8.5M13.5 16.5h9.5M13.5 20h7"/>',
  tora: '<rect x="5" y="7.5" width="4.5" height="17" rx="1"/><rect x="22.5" y="7.5" width="4.5" height="17" rx="1"/><path d="M7.25 3.5v4M7.25 24.5v4M24.75 3.5v4M24.75 24.5v4M9.5 10h13M9.5 22h13M12.5 14h7M12.5 18h7"/>',
  buch: '<path d="M16 9C13 7 8.5 6.8 4.5 8v16c4-1.2 8.5-1 11.5 1 3-2 7.5-2.2 11.5-1V8c-4-1.2-8.5-1-11.5 1zM16 9v16"/>',
};
const zeichen = f => `<svg class="zeichen" viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">${FORM[f] || FORM.buch}</svg>`;
async function vTexte() {
  const [ts, sp, bi] = await Promise.all([hole('texte.json'), hole('sprachen.json'), hole('bilder.json')]);
  const da = Object.keys(sp).filter(l => ts.some(t => t.lang === l));      // nur Sprachen, zu denen es Texte gibt
  return () => {
    let lang = da.includes(st.zuletzt) ? st.zuletzt : da[0], raum;
    app.innerHTML = `<h1 class="nurvorlesen">Texte</h1><div class="sprachen" role="group" aria-label="Sprache">${da.map(l => `<button type="button" data-l="${l}">${esc(sp[l].name)}</button>`).join('')}</div><div class="eingang"><ul class="texte"></ul><button class="hinab" type="button">Zum Bild</button></div><section class="ende" id="ende"></section>`;
    const ende = $('#ende'); document.body.classList.add('halle');
    const waehle = l => {
      lang = l; raum = sp[l].raum ? sp[l] : sp.la; setzeRaum(raum);
      for (const k of app.querySelectorAll('.sprachen button')) k.setAttribute('aria-pressed', k.dataset.l === l);
      $('.texte').innerHTML = ts.filter(t => t.lang === l).map(t =>
        `<li><a href="${esc(t.ziel || '#/lesen/' + t.id)}">${zeichen(t.form)}<b>${esc(t.titel)}</b><span class="probe" lang="${t.lang}" dir="${sp[t.lang].dir}">${esc(t.probe)}</span><span class="leise">${esc(t.zeile)}</span></a></li>`).join('');
    };
    waehle(lang);
    $('.sprachen').onclick = e => {
      const l = e.target.dataset.l; if (!l || l === lang) return;
      st.zuletzt = l; sichern(); lang = l; schub = 0; document.body.classList.add('blende', 'wechsel'); clearTimeout(blende); blende = setTimeout(() => document.body.classList.remove('blende'), 700);       // Wand kurz ausblenden, dann im neuen Raum wieder auftauchen lassen
      setTimeout(() => { if (ende.isConnected && lang === l) { waehle(l); malEnde(); } document.body.classList.remove('wechsel'); }, matchMedia('(prefers-reduced-motion:reduce)').matches ? 0 : 280);
    };
    malEnde = () => {
      if (!ende.isConnected) return; const l = raum.raum[nacht()].bilder, b = bi[l[(tagNr + schub) % l.length]];
      ende.innerHTML = `<figure class="fresko${raum.raum[nacht()].hell ? ' gedimmt' : ''}${raum.raum[nacht()].frei ? ' frei' : ''}${b.h > 1.6 * b.b ? ' hoch' : ''}"><img src="bilder/${esc(b.datei)}" width="${b.b}" height="${b.h}" alt="${esc(b.alt)}"><figcaption><a href="${esc(b.u)}" target="_blank" rel="noopener">${esc(b.titel)}</a><br>${esc(b.angabe)}${l.length > 1 ? '<br><button type="button" class="knopf still">Anderes Bild</button>' : ''}</figcaption></figure>`;
      $('img', ende).style.setProperty('--v', b.b / b.h); $('img', ende).style.setProperty('--hell', raum.raum[nacht()].hell || 1);
      const k = $('button', ende); if (k) k.onclick = () => { schub++; malEnde(); $('button', ende).focus({ preventScroll: true }); };
    };
    malEnde(); $('.hinab').onclick = () => ende.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  };
}

const hilfeAn = (sp, lang, h) => st.hilfe[lang + '.' + h.id] ?? h.an;
function zeig(sp, lang, s) { for (const h of sp.hilfen) if (!hilfeAn(sp, lang, h)) s = s.replace(new RegExp(h.weg, 'g'), ''); return s; }
const zeichenlauf = z => new RegExp(`([${z}]+(?:[ \\u05BE]+[${z}]+)*)`, 'g'), HEB = zeichenlauf('\\u0590-\\u05FF\\uFB1D-\\uFB4F'), ARA = zeichenlauf('\\u0600-\\u06FF');
const mitSchrift = s => esc(s).replace(HEB, '<span class="he" lang="he" dir="rtl">$1</span>').replace(ARA, '<span class="ar" lang="ar" dir="rtl">$1</span>');
const bedLang = sp => sp.bed ? ` lang="${sp.bed}"` : '';   // Sprache der Kurzbedeutungen, sonst Deutsch

const BELEG = { gb: 'Gesenius-Buhl', pape: 'Pape', georges: 'Georges', preuschen: 'Preuschen, Taschenwörterbuch zum Neuen Testament, 8. Aufl. 2005', textbibel: 'Textbibel', luther: 'Luther 1912' };
let sprung = null;      // beim Wechsel der Fassung: Vers und seine Höhe im Fenster
async function vLesen(id, vers) {
  const ts = await hole('texte.json'), nt = /^[na]t\./.test(id ?? ''); if (!nt && !ts.some(t => t.id === id && !t.ziel)) return vFehlt;
  const t = nt ? await ntText(id) : await hole(`texte/${id}.json`); if (!t) return vFehlt;
  const [sps, wb, bi, um] = await Promise.all([hole('sprachen.json'), hole('woerterbuecher.json'), hole('bilder.json'), hole('uebersetzungen.json')]);
  const g = ts.find(x => x.id === id)?.gruppe, fassungen = g ? Object.keys(sps).flatMap(l => ts.filter(x => x.gruppe === g && x.lang === l)) : nt ? (t.o === 'at' ? ['la', 'grc', 'he'] : ['la', 'grc']).map(l => ({ id: id.replace(/^(\w+)\.\w+/, '$1.' + l), lang: l })) : [];
  const sp = sps[t.lang], lex = await hole(sp.lexikon);
  const auf = {}; let wahl = null, ti = 0;   // auf[Wort.Teil] = aufgedeckte Stufe
  const wort = k => { const [s, z, w] = k.split('.').map(Number); return t.sek[s]?.z[z]?.w[w]; };
  // Vergleichsübersetzung: frei nach eigenem Versuch, sonst erst nach kurzer Bedenkzeit
  const mehr = t.sek.find(s => s.ueb)?.ueb, wahlUe = () => mehr[st.ueb] ? st.ueb : Object.keys(mehr)[0], wer = mehr ? {} : t.quellen.find(q => q.was === 'Übersetzung'), stand = {}, offen = {}; let uhr;
  const ueText = i => { const n = wahlUe(), x = t.sek[i].ueb[n], z = typeof x === 'string' ? [[null, x]] : x, m = um[n];
    return `<div class="fassungen" role="group" aria-label="Übersetzung">${Object.keys(mehr).map(k => `<button data-ueb="${k}" aria-pressed="${k === n}">${esc(um[k].kurz)}</button>`).join('')}</div><figure><blockquote lang="${m.lang}">${z.length ? z.map(([r, x]) => (r ? `<span class="leise klein">${esc(r)}</span> ` : '') + esc(x)).join('<br>') : '<span class="leise">Dieser Vers fehlt in dieser Übersetzung.</span>'}</blockquote><figcaption><a href="${esc(m.u)}" target="_blank" rel="noopener">${esc(m.name)}</a>, ${esc(m.aus)}</figcaption></figure><button class="knopf still" data-ue-tat="zu">Verbergen</button>`; };
  const versucht = i => (st.ue[id + '#' + t.sek[i].ref]?.t || '').split(/\s+/).filter(Boolean).length >= Math.max(3, Math.ceil(t.sek[i].z.reduce((n, z) => n + z.w.length, 0) / 4));
  const vergleich = i => stand[i] === 'da' && mehr ? ueText(i) : stand[i] === 'da'
    ? `<figure><blockquote lang="${wer.lang || 'de'}">${t.sek[i].ue.map(esc).join('<br>')}</blockquote><figcaption><a href="${esc(wer.u)}" target="_blank" rel="noopener">${esc(wer.wer)}</a></figcaption></figure><button class="knopf still" data-ue-tat="zu">Verbergen</button>`
    : stand[i] === 'frage'
      ? `<p>Versuchen Sie es erst selbst. Eine holprige Fassung genügt, danach vergleicht es sich besser.</p><div class="reihe"><button class="knopf voll" data-ue-tat="selbst">Selbst versuchen</button><button class="knopf still" data-ue-tat="doch" disabled>Trotzdem zeigen</button></div>`
      : `<button class="knopf still" data-ue-tat="auf">Mit Übersetzung vergleichen${wer.lang === 'en' ? ' (englisch)' : ''}</button>`;
  return () => {
    clearInterval(uhr); setzeRaum(sp); st.zuletzt = t.lang; if (t.o === 'nt') st.nt[t.lang] = id.split('.').slice(2).join('.'); sichern();
    const blaettern = nt && (t.vor || t.folg) ? `<div class="blaettern" role="navigation" aria-label="Kapitel">${t.vor ? `<a href="#/lesen/${t.vor.id}" rel="prev"><span aria-hidden="true">‹</span> ${esc(t.vor.titel)}</a>` : '<span></span>'}<a href="#/bibel/${t.lang}">Alle Kapitel</a>${t.folg ? `<a href="#/lesen/${t.folg.id}" rel="next">${esc(t.folg.titel)} <span aria-hidden="true">›</span></a>` : '<span></span>'}</div>` : '';
    app.innerHTML = `<div class="lesen${t.bild ? ' mitbild' : ''}${nt ? ' nt' : ''}"><div class="kopf"><h1>${esc(t.titel)}</h1><p class="leise">${esc([t.autor, t.werk, t.datum].filter(Boolean).join(' · '))}</p>
<div class="reihe" id="hilfen">${sp.hilfen.map(h => `<label class="klein"><input type="checkbox" data-h="${h.id}" ${hilfeAn(sp, t.lang, h) ? 'checked' : ''}> ${esc(h.name)}</label>`).join('')}</div>${blaettern}</div>
${bild(nt ? t.bild : bi[t.bild], 'stich')}<div class="spalte">${fassungen.length > 1 ? `<div class="fassungen" role="group" aria-label="Fassung">${fassungen.map(x => `<a href="#/lesen/${esc(x.id)}" ${x.id === id ? 'aria-current="page"' : ''}>${esc(sps[x.lang].name)}</a>`).join('')}</div>` : ''}<div id="text"></div>${blaettern}</div><div class="seite"><aside aria-label="Worthilfe" aria-live="polite"></aside></div></div>
<h2>Quellen</h2><ul class="klein">${t.quellen.map(q => `<li>${esc(q.was)}: <a href="${esc(q.u)}" target="_blank" rel="noopener">${esc(q.name)}</a> (${esc(q.liz)})</li>`).join('')}</ul>`;
    const text = $('#text'), seite = $('aside');
    const malText = () => {
      text.innerHTML = t.sek.map((s, si) => s.fehlt ? luecke(si) : `<section class="abschnitt" data-ref="${esc(s.ref)}"><div lang="${t.lang}" dir="${sp.dir}">` + s.z.map((z, zi) =>
        `<div class="vers${t.vers ? " dicht" : ""}"><span class="nr" dir="ltr">${t.vers && z.nr % 5 && zi ? '' : esc(z.nr)}</span><span>` + z.w.map((w, wi) =>
          `${w.v || /^[^\s\u05be]/.test(w.n) ? '<span class="fest">' : '<span>'}${esc(w.v)}<button class="w" data-w="${si}.${zi}.${wi}">${esc(zeig(sp, t.lang, w.p.map(p => p.f).join('')))}</button>${esc(w.n.trimEnd())}</span>${/\s$/.test(w.n) ? ' ' : ''}`).join('') + '</span></div>').join('') +
        `</div>${nt && !offen[si] && !st.ue[id + '#' + s.ref]?.t ? `<div class="reihe"><button class="knopf still" data-ue-auf="${si}">Übersetzen</button></div></section>` : feld(s, si) + '</section>'}`).join('');
      markiere();
    };
    const luecke = i => { if (t.sek[i - 1]?.fehlt) return ''; let j = i; while (t.sek[j + 1]?.fehlt) j++; const n = x => esc(t.sek[x].ref.split(',')[1]); return `<p class="leise klein fehlt">${j > i ? `Die Verse ${n(i)} bis ${n(j)} stehen` : `Vers ${n(i)} steht`} nicht in dieser Ausgabe.</p>`; };
    const feld = (s, si) => `<label for="ue${si}">Ihre Übersetzung zu ${esc(s.ref)}</label><textarea id="ue${si}" data-ue="${si}" lang="de">${esc(st.ue[id + '#' + s.ref]?.t)}</textarea>${(s.ue || s.ueb) && wer ? `<div class="vergleich" data-v="${si}">${vergleich(si)}</div>` : ''}`;
    const markiere = () => { for (const b of text.querySelectorAll('.w')) { const k = b.dataset.w; b.classList.toggle('auf', wort(k).p.some((_, i) => auf[k + '.' + i])); b.classList.toggle('an', k === wahl); } };
    const malSeite = () => {
      $('.lesen').classList.toggle('offen', !!wahl);
      if (!wahl) { seite.innerHTML = '<p class="leise">Tippen Sie ein Wort an. Die Hilfe kommt in drei Schritten: Grundform, Bestimmung, Bedeutung.</p>'; return; }
      const w = wort(wahl), p = w.p[ti], s = auf[wahl + '.' + ti] || 0; let e = nt ? { h: p.h, d: p.d } : lex[p.l];
      let h = `<button class="zu" aria-label="Worthilfe schließen">✕</button><p class="form" lang="${t.lang}" dir="${sp.dir}">${esc(zeig(sp, t.lang, w.p.map(x => x.f).join('')))}</p>`;
      if (w.p.length > 1) h += `<div class="teile" dir="${sp.dir}" role="group" aria-label="Bestandteile">${w.p.map((x, i) => `<button data-teil="${i}" aria-pressed="${i === ti}" lang="${t.lang}">${esc(zeig(sp, t.lang, x.f))}</button>`).join('')}</div>`;
      if (p.st === 'O') { seite.innerHTML = h + '<p class="leise">Zu diesem Wort liegt an dieser Stelle keine Bestimmung vor. Es kommt in den bestimmten Teilen der Vulgata nicht vor oder ist dort mehrdeutig.</p>'; seite.scrollTop = 0; return; }
      if (p.st === 'S') { seite.innerHTML = h + `<dl><dt>Endung</dt><dd>${p.m.map(esc).join('<br>')}</dd></dl>`; seite.scrollTop = 0; return; }
      h += '<dl>';
      if (s >= 1) h += `<dt>Grundform</dt><dd class="gross" lang="${t.lang}"><bdi>${esc(e.h)}</bdi></dd>${e.wz ? `<dt>Wurzel</dt><dd class="gross" lang="${t.lang}"><bdi>${esc(e.wz)}</bdi></dd>` : ''}`;
      if (s >= 2) h += `<dt>${/[LF]/.test(p.st) && p.m.length > 1 ? 'Mögliche Bestimmungen' : 'Bestimmung'}</dt><dd>${p.m.map(esc).join('<br>')}</dd>`;
      if (s >= 3 && (p.g || !nt)) h += `<dt>Bedeutung${nt ? '' : ' hier'}${sp.bed === 'en' ? ' (englisch)' : ''}</dt><dd class="gross"${bedLang(sp)}>${mitSchrift(p.g)}</dd>`;
      h += '</dl>';
      if (s === 2 && p.st === 'L') h += '<p class="leise klein">An dieser Stelle nicht einzeln bestimmt. So kommt die Form sonst im lateinischen Neuen Testament vor.</p>';
      if (s === 2 && p.st === 'E') h += '<p class="leise klein">Von anderen Stellen des Neuen Testaments übernommen; dort ist die Form immer so bestimmt.</p>';
      if (s >= 2 && !p.n && ATV[p.st] && !(t.lang === 'grc' && p.st === 'N')) h += `<p class="leise klein">${ATV[p.st]}</p>`;
      if (s >= 2 && p.weitere?.length) h += `<details class="weitere"><summary>Weitere mögliche Formen</summary><p class="klein">${p.weitere.map(esc).join('<br>')}</p></details>`;
      if (s === 2 && t.ki) h += '<p class="leise klein">Bestimmung einmalig von KI erstellt und verglichen, siehe Quellen.</p>';
      if (s >= 2 && p.n) h += `<p class="vermerk">${p.s === 'b' ? 'Von uns berichtigt: ' : ''}${mitSchrift(p.n)}</p>`;
      if (s < 3) h += `<button class="knopf voll" data-mehr>${['Grundform zeigen', 'Bestimmung zeigen', 'Bedeutung zeigen'][s]}</button>`;
      else {
        if (nt && !e.d) { ntArtikel(t.lang, p.i, t.o).then(d => { p.d = d; if (wort(wahl ?? '')?.p[ti] === p) malSeite(); }).catch(() => { p.d = null; if ($('.ladt', seite)) $('.ladt', seite).textContent = 'Der Wörterbuchartikel ist ohne Netz nicht verfügbar.'; }); e = { ...e, d: [] }; h += '<p class="leise klein ladt">Wörterbuch wird geladen …</p>'; }
        h += nt ? `<p class="leise klein">${p.g ? `Kurzbedeutung einmalig von KI formuliert, belegt bei: ${esc(BELEG[p.bel])}.` : p.d?.length ? 'Keine belegte Kurzbedeutung vorhanden. Der Wörterbuchartikel:' : p.d ? 'Zu diesem Wort haben wir keinen Wörterbuchartikel, meist ist es ein Eigenname.' : ''}</p>` : `<p class="leise klein">${t.ki ? 'Bestimmung und Kurzbedeutung' : 'Kurzbedeutung'} einmalig von KI erstellt, ${esc(sp.geprueft)}.</p>`;
        h += e.d.map((d, di) => d.t ? `<details${nt && !p.g && !di ? ' open' : ''}><summary>${esc(wb[d.q].name)}${nt && e.d.findIndex(x => x.q === d.q) < di ? ', weiterer Eintrag' : ''}</summary><p class="artikel">${mitSchrift(d.t)}</p><p class="klein"><a href="${esc(d.u)}" target="_blank" rel="noopener">${d.seite ? 'Druckseite ' + esc(d.seite) : d.k ? 'Ganzer Artikel' : 'Artikel im Netz'}</a></p></details>`
          : `<details open><summary>${esc(wb[d.q].name)}</summary><p class="klein"><a href="${esc(d.u)}" target="_blank" rel="noopener">Artikel im Netz</a></p></details>`).join('');
      }
      seite.innerHTML = h; seite.scrollTop = 0;
    };
    $('#hilfen').onchange = e => { st.hilfe[t.lang + '.' + e.target.dataset.h] = e.target.checked; sichern(); for (const k in stand) if (stand[k] === 'frage') delete stand[k]; clearInterval(uhr); malText(); malSeite(); };
    const vergleichen = (kn) => {
      const f = kn.closest('.vergleich'), i = +f.dataset.v, a = kn.dataset.ueTat;
      const mal = s => { clearInterval(uhr); for (const k in stand) if (stand[k] === 'frage' && +k !== i) { delete stand[k]; $(`[data-v="${k}"]`, text).innerHTML = vergleich(k); } stand[i] = s; f.innerHTML = vergleich(i); };
      if (a === 'auf' && !versucht(i)) {
        mal('frage'); $('[data-ue-tat=selbst]', f).focus({ preventScroll: true });
        const d = $('[data-ue-tat=doch]', f); let n = 10; const tick = () => { d.textContent = n ? `Trotzdem zeigen (${n})` : 'Trotzdem zeigen'; d.disabled = n > 0; if (!n--) clearInterval(uhr); }; tick(); uhr = setInterval(tick, 1000);
      } else if (a === 'selbst') { mal(''); $('#ue' + i).focus(); }
      else { mal(a === 'zu' ? '' : 'da'); $('button', f).focus({ preventScroll: true }); }
    };
    const oeffnen = i => { offen[i] = true; const k = $(`[data-ue-auf="${i}"]`, text); if (k) k.parentElement.outerHTML = feld(t.sek[i], i); };
    text.onclick = e => {
      const ub = e.target.closest('[data-ueb]'); if (ub) { const v = ub.closest('.vergleich'), y = v.getBoundingClientRect().top; st.ueb = ub.dataset.ueb; sichern(); for (const k in stand) if (stand[k] === 'da') { const f = $(`[data-v="${k}"]`, text); if (f) f.innerHTML = vergleich(k); } scrollBy({ top: v.getBoundingClientRect().top - y, behavior: 'instant' }); $(`[data-ueb="${st.ueb}"]`, v).focus({ preventScroll: true }); return; }
      const ua = e.target.closest('[data-ue-auf]'); if (ua) { const i = ua.dataset.ueAuf; oeffnen(i); $('#ue' + i).focus(); return; }
      const kn = e.target.closest('[data-ue-tat]'); if (kn) return vergleichen(kn);
      const b = e.target.closest('.w'); if (!b) return;
      wahl = b.dataset.w; ti = Math.max(0, wort(wahl).p.findIndex((_, i) => !auf[wahl + '.' + i]));
      if (wort(wahl).p.length > 1 && t.lang === 'la') ti = 0;
      markiere(); malSeite(); if (!matchMedia('(max-width:800px)').matches) seite.scrollIntoView({ block: 'nearest' });
      if (matchMedia('(max-width:800px)').matches) { const r = b.getBoundingClientRect(), g = innerHeight - seite.offsetHeight - 20; if (r.bottom > g) scrollBy({ top: r.bottom - g + 30, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }
    };
    text.oninput = e => { const i = e.target.dataset.ue; if (i === undefined) return; st.ue[id + '#' + t.sek[i].ref] = { t: e.target.value, ts: Date.now() }; sichern(); };
    seite.onclick = e => {
      if (e.target.closest('.zu')) { const k = wahl; wahl = null; markiere(); malSeite(); $(`[data-w="${k}"]`)?.focus(); return; }
      const b = e.target.closest('[data-teil]'); if (b) { ti = +b.dataset.teil; malSeite(); $(`[data-teil="${ti}"]`, seite).focus(); return; }
      if (e.target.closest('[data-mehr]')) { const k = wahl + '.' + ti, p = wort(wahl).p[ti]; auf[k] = (auf[k] || 0) + 1; merke(t.lang, p.l, auf[k], p.g); markiere(); malSeite(); $('[data-mehr],summary', seite)?.focus({ preventScroll: true }); }
    };
    malText(); malSeite();
    const abschnitt = r => { const a = [...text.querySelectorAll('.abschnitt')], v = x => +x.split(',')[1]; return a.find(x => x.dataset.ref === r) || (nt && a.findLast(x => v(x.dataset.ref) <= v(r))); };
    const fa = $('.fassungen'); if (fa) fa.onclick = e => {          // im selben Vers bleiben: der gewählte, wenn er zu sehen ist, sonst der oberste lesbare
      const a = e.target.closest('a'); if (!a || a.hasAttribute('aria-current')) return;
      const sicht = [...text.querySelectorAll('.abschnitt')].filter(x => { const r = x.getBoundingClientRect(); return r.bottom > 140 && r.top < innerHeight - 60; });
      const x = sicht.find(x => x.contains($('.w.an', text))) || sicht[0]; if (!x) return;
      const r = nt ? t.sek.find(s => s.ref === x.dataset.ref).a : x.dataset.ref;                          // die andere Fassung kann anders zählen
      e.preventDefault(); sprung = { y: x.getBoundingClientRect().top, oben: scrollY < 40 && (!nt || r.endsWith(',1')) }; location.hash = (nt ? a.getAttribute('href').replace(/\d+$/, r.split(',')[0]) : a.getAttribute('href')) + '/' + r;
    };
    const s = sprung, z = vers && abschnitt(vers); sprung = null;
    if (z && !s?.oben) return () => scrollBy({ top: z.getBoundingClientRect().top - (s ? Math.max(70, Math.min(s.y, innerHeight - 200)) : 80), behavior: 'instant' });
  };
}

// ---------- Vokabeln ----------
// Prüfung ohne KI: Eingabe gegen die Kurzbedeutungen, danach gegen die Wörterbuchartikel. Im Zweifel entscheidet der Lernende.
const FUELL = new Set('der die das den dem des ein eine einen einem einer the a an to sich etwas etw jmd jmdn'.split(' '));
const glatt = s => s.toLowerCase().normalize('NFC').replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const kern = s => { const w = glatt(s).split(' ').filter(Boolean), k = w.filter(x => !FUELL.has(x)); return (k.length ? k : w).join(' '); };
const stamm = w => w.length > 4 ? w.replace(/(en|er|es|em|e|n|s)$/, '') : w;
function abstand(a, b) {
  let v = [...Array(b.length + 1).keys()];
  for (let i = 1; i <= a.length; i++) { const n = [i]; for (let j = 1; j <= b.length; j++) n[j] = Math.min(v[j] + 1, n[j - 1] + 1, v[j - 1] + (a[i - 1] !== b[j - 1])); v = n; }
  return v[b.length];
}
// „mit Dat.: auf“ → auf; „in … hinein“ → in hinein, in; Hinweise wie „oft unübersetzt“ zählen nicht als Bedeutung
function loesungen(bed) {
  const r = new Set();
  for (const t of bed.join(';').replace(/\([^)]*\)/g, ' ').split(/[;,]/)) {
    const x = t.slice(t.lastIndexOf(':') + 1); if (/unübersetzt|^\s*(hebt|zeigt|hier wohl) /.test(x)) continue;
    for (const y of [x, ...(x.includes('…') ? x.split('…').slice(0, 1) : [])]) if (kern(y)) r.add(kern(y));
  }
  return [...r];
}
function pruefe(eingabe, bed, artikel) {
  const lsg = loesungen(bed), teile = eingabe.replace(/\([^)]*\)/g, ' ').split(/[,;\/]/).map(kern).filter(Boolean);
  if (!lsg.length && !artikel.length) return { u: 'selbst' };
  const treffer = teile.filter(t => lsg.includes(t)).length;
  if (treffer && treffer === teile.length) return { u: 'richtig' };
  const nah = t => lsg.some(l => stamm(t) === stamm(l) || (Math.min(t.length, l.length) > 4 && abstand(t, l) <= (l.length > 8 ? 2 : 1)) || t.split(' ').some(w => w.length > 3 && l.split(' ').includes(w)));
  if (treffer || teile.some(nah)) return { u: 'fast' };
  for (const d of artikel) for (const t of teile) {
    if (t.length < 3) continue;
    const m = [...d.t.matchAll(/[\p{L}\p{M}]+/gu)].find(m => stamm(glatt(m[0])) === stamm(t)); if (!m) continue;
    const von = Math.max(0, m.index - 45), bis = m.index + m[0].length + 45;
    return { u: 'belegt', q: d.q, vor: (von ? '… ' : '') + d.t.slice(von, m.index).replace(/^\S*\s/, von ? '' : '$&'), wort: m[0], nach: d.t.slice(m.index + m[0].length, bis).replace(/\s\S*$/, '') + ' …' };
  }
  return { u: lsg.length ? 'falsch' : 'selbst' };
}
async function vVokabeln(lang) {
  const [sps, wb] = await Promise.all([hole('sprachen.json'), hole('woerterbuecher.json')]); const langs = Object.keys(sps);
  lang = langs.includes(lang) ? lang : langs.find(l => l === st.zuletzt && aktiv(l).length) || langs.find(l => aktiv(l).length) || langs[0];
  const sp = sps[lang], lex = await hole(sp.lexikon), fern = Object.keys(st.w).some(k => k.startsWith(lang + ':') && !lex[k.slice(lang.length + 1)]), ixe = fern ? (await Promise.all([['nt', NTQ], ['at', ATQ]].filter(([, q]) => q[lang]).map(async ([o]) => ({ o, ix: await ntIndex(lang, o).catch(() => null) })))).filter(x => x.ix) : [];
  const eintrag = k => { const l = k.slice(lang.length + 1), x = !lex[l] && ixe.find(x => x.ix.nr.has(l)), i = x ? x.ix.nr.get(l) : -1; return lex[l] || (x ? { h: x.ix.lem[i][1], i, o: x.o } : null); };
  const artikel = async e => e?.d || (e?.i >= 0 ? ntArtikel(lang, e.i, e.o).catch(() => []) : []);
  const kopf = k => eintrag(k)?.h || k.slice(lang.length + 1), deutung = (k, d) => st.w[k].bed.length ? `<span${bedLang(sp)}>${mitSchrift(st.w[k].bed.join('; '))}</span>` : `<span class="klein">${d?.[0]?.t ? mitSchrift(d[0].t.slice(0, 180)) + ' …' : 'Keine Kurzbedeutung belegt'}</span>`;
  return function mal() {
    const w = wochenliste(lang), alle = aktiv(lang), woche = w.k.filter(k => st.w[k].bed.length || st.w[k].art);
    let dran = woche.filter(k => st.w[k].faellig <= Date.now()), frei = false;      // frei: Zusatzrunde, ändert den Lernstand nicht
    setzeRaum(sp); document.body.classList.add('randreiter'); app.innerHTML = `<h1>Vokabeln</h1><div class="sprachen" role="group" aria-label="Sprache">${langs.map(l => `<a href="#/vokabeln/${l}" ${l === lang ? 'aria-current="page"' : ''}>${esc(sps[l].name)}</a>`).join('')}</div>` +
      (alle.length ? `<div id="ueben"></div><h2>Wörter dieser Woche</h2><p class="leise">Die Wörter, bei denen Sie am meisten Hilfe brauchten. Neue Auswahl ab ${new Date(w.s + 7 * TAG).toLocaleDateString('de-DE', { day: 'numeric', month: 'long' })}.</p>
<ul class="liste">${woche.map(k => `<li><span lang="${lang}"><bdi>${esc(kopf(k))}</bdi></span><button class="auf" data-auf="${esc(k)}" aria-label="Bedeutung von ${esc(kopf(k))} zeigen">Bedeutung zeigen</button><button class="weg" data-weg="${esc(k)}" aria-label="${esc(kopf(k))} entfernen">✕</button></li>`).join('')}</ul>`
        : '<p class="leise">Noch leer. Wörter, deren Bedeutung Sie beim Lesen aufdecken, sammeln sich hier.</p>') +
      `<h2>Lernstand sichern</h2><p class="leise klein">Der Lernstand liegt nur auf diesem Gerät. Als Datei können Sie ihn aufbewahren oder auf ein anderes Gerät übertragen.</p><div class="reihe"><button class="knopf still" id="raus">Datei speichern</button><button class="knopf still" id="rein">Datei einlesen</button><input type="file" id="datei" accept=".json,application/json" hidden></div>`;
    const ue = $('#ueben');
    if (ue) {
      const werte = (k, ok) => {
        dran.shift(); if (!ok) dran.push(k);
        if (!frei) { const e = st.w[k]; if (ok) { e.fach = Math.min(e.fach + 1, ABSTAND.length - 1); e.faellig = Date.now() + ABSTAND[e.fach] * TAG; e.schwer = Math.max(0, e.schwer - 1); } else { e.fach = 0; e.faellig = 0; e.schwer += 2; } e.ts = Date.now(); sichern(); }
        frage(true);
      };
      const urteil = async (k, ein) => {
        const e = eintrag(k), da = await artikel(e); if (dran[0] !== k || !$('#antwort form')) return;
        const r = ein ? pruefe(ein, st.w[k].bed, da.filter(d => d.t && (sp.bed === 'en' || !/englisch/.test(wb[d.q].name)))) : { u: 'offen' };
        const satz = { richtig: 'Richtig.', fast: 'Fast richtig. Lassen Sie es gelten?', selbst: 'Dieses Wort lässt sich nicht automatisch prüfen. Haben Sie es gewusst?', belegt: `${st.w[k].bed.length ? 'Nicht die Bedeutung aus Ihrem Text, aber ' : ''}Ihr Wort steht im Artikel des Wörterbuchs (${esc(wb[r.q]?.name)}). Passt es?`, falsch: 'Das stimmt nicht mit dem Wörterbuch überein.', offen: '' }[r.u];
        const d = da[0], wahl = ['fast', 'selbst', 'belegt'].includes(r.u);
        $('#antwort').innerHTML = `<div role="status">${satz ? `<p class="urteil ${r.u}">${satz}</p>` : ''}${ein && r.u !== 'richtig' ? `<p class="leise">Ihre Antwort: ${esc(ein)}</p>` : ''}${r.q ? `<p class="stelle">${mitSchrift(r.vor)}<b>${esc(r.wort)}</b>${mitSchrift(r.nach)}</p>` : ''}<p class="loesung">${deutung(k, da)}</p></div>
${d ? `<p class="klein"><a href="${esc(d.u)}" target="_blank" rel="noopener">${esc(wb[d.q].name)}</a></p>` : ''}<div class="reihe mitte">${wahl ? '<button class="knopf" data-j="0">Noch einmal üben</button><button class="knopf voll" data-j="1">Gelten lassen</button>' : `${r.u === 'falsch' ? '<button class="knopf still" data-j="1">Meine Antwort passt doch</button>' : ''}<button class="knopf voll" data-j="${r.u === 'richtig' ? 1 : 0}">Weiter</button>`}</div>`;
        $('#antwort').onclick = ev => { const j = ev.target.dataset.j; if (j) werte(k, +j === 1); };
        $('#antwort .voll').focus({ preventScroll: true });
      };
      const frage = fokus => {
        const k = dran[0];
        if (!k) {
          ue.innerHTML = `<p>${frei ? 'Die Zusatzrunde ist geschafft.' : 'Für heute ist nichts mehr zu wiederholen.'}</p>${woche.length ? '<button class="knopf still">Zusatzrunde üben</button>' : ''}`;
          const b = $('button', ue); if (b) { b.onclick = () => { frei = true; dran = woche.map(k => [Math.random(), k]).sort((a, b) => a[0] - b[0]).map(x => x[1]); frage(true); }; if (fokus) b.focus({ preventScroll: true }); } return;
        }
        ue.innerHTML = `<div class="karte"><p class="leise klein">${frei ? 'Zusatzrunde, ' : ''}${dran.length === 1 ? 'noch 1 Wort' : `noch ${dran.length} Wörter`}</p><p class="form" lang="${lang}"><bdi>${esc(kopf(k))}</bdi></p><div id="antwort"><form><label for="ein">Ihre Übersetzung${sp.bed === 'en' ? ' (englisch)' : ''}</label><input id="ein" lang="${sp.bed || 'de'}" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go"><div class="reihe mitte"><button type="button" class="knopf still">Weiß ich nicht</button><button class="knopf voll">Prüfen</button></div></form></div></div>`;
        for (const b of app.querySelectorAll(`.liste [data-auf="${CSS.escape(k)}"][data-da]`)) verdecke(b);
        const ein = $('#ein'); $('form', ue).onsubmit = ev => { ev.preventDefault(); const t = ein.value.trim(); if (t && kern(t)) urteil(k, t); else ein.focus(); };
        $('form .still', ue).onclick = () => urteil(k, ''); if (fokus) ein.focus({ preventScroll: true });
      };
      const verdecke = b => { delete b.dataset.da; b.textContent = 'Bedeutung zeigen'; b.setAttribute('aria-label', `Bedeutung von ${kopf(b.dataset.auf)} zeigen`); };
      $('.liste').onclick = e => { const b = e.target.closest('[data-auf]'); if (!b) return; if ('da' in b.dataset) verdecke(b); else { b.dataset.da = ''; b.removeAttribute('aria-label'); const k = b.dataset.auf; b.innerHTML = deutung(k); if (!st.w[k].bed.length) artikel(eintrag(k)).then(d => { if ('da' in b.dataset) b.innerHTML = deutung(k, d); }); } };
      frage();
    }
    app.onclick = e => { const b = e.target.closest('[data-weg]'); if (b) { st.w[b.dataset.weg].aus = true; st.w[b.dataset.weg].ts = Date.now(); sichern(); mal(); } };
    $('#raus').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(st)], { type: 'application/json' })); a.download = 'lectio-lernstand.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
    $('#rein').onclick = () => $('#datei').click();
    $('#datei').onchange = async e => {
      try { const x = JSON.parse(await e.target.files[0].text()); vereine(x); sichern(); mal(); melde('Lernstand eingelesen.'); } catch { melde('Diese Datei ist kein Lernstand von Lectio.'); }
    };
  };
}
// Zusammenführen: je Eintrag gilt der jüngere Stand
function vereine(x) {
  if (x?.v !== 1 || typeof x.w !== 'object' || typeof x.ue !== 'object') throw Error();
  const zahl = v => Number.isFinite(v) ? v : 0;
  for (const [k, e] of Object.entries(x.w)) if (/^[a-z]{2,3}:/.test(k) && e && zahl(e.ts) > (st.w[k]?.ts || 0)) st.w[k] = { n: zahl(e.n), schwer: zahl(e.schwer), fach: Math.min(Math.max(0, Math.trunc(zahl(e.fach))), ABSTAND.length - 1), faellig: zahl(e.faellig), ts: zahl(e.ts), tag: String(e.tag || ''), stufe: zahl(e.stufe), bed: Array.isArray(e.bed) ? e.bed.map(String).slice(0, 3) : [], aus: !!e.aus };
  for (const [k, e] of Object.entries(x.ue)) if (e && typeof e.t === 'string' && zahl(e.ts) > (st.ue[k]?.ts || 0)) st.ue[k] = { t: e.t, ts: e.ts };
}

// ---------- Quellen ----------
// ---------- Neues Testament ----------
// Aufbau der Dateien siehe README. Wort: [Form, Zeichen danach, Lemma, Bestimmung, Stand, Zeichen davor]; Lemma als Liste = zusammengesetztes Wort
const ntIndex = async (lang, o = 'nt') => { const x = await hole(`${o}/${lang}.json`); x.nr ??= new Map(x.lem.map((e, i) => [e[0], i])); return x; };
const ntArtikel = async (lang, i, o = 'nt') => i < 0 ? [] : (await hole(`${o}/lex/${lang}-${Math.floor(i / 60)}.json`))[i % 60];
const NTQ = {
  grc: [{ was: 'Text', name: 'The Greek New Testament: SBL Edition, hg. von Michael W. Holmes (© 2010 SBL und Logos Bible Software)', u: 'https://github.com/LogosBible/SBLGNT', liz: 'CC BY 4.0' }, { was: 'Grundformen und Bestimmungen', name: 'MorphGNT: SBLGNT Edition 6.12, hg. von James K. Tauber', u: 'https://github.com/morphgnt/sblgnt', liz: 'CC BY-SA 3.0' }],
  la: [{ was: 'Text', name: 'Vulgata Clementina (Clementine Text Project), nach open-bibles; æ als ae geschrieben', u: 'https://github.com/seven1m/open-bibles/blob/master/lat-clementine.usfx.xml', liz: 'gemeinfrei' }, { was: 'Grundformen und Bestimmungen', name: 'PROIEL-Baumbank, Vulgata (Universität Oslo, hg. von Dag Haug), von uns Wort für Wort auf den Text der Clementina übertragen', u: 'https://github.com/proiel/proiel-treebank', liz: 'CC BY-NC-SA 3.0 US' }],
};
// Altes Testament: bisher einzelne Kapitel. Vermerke zur Herkunft einer Bestimmung
const ATV = { M: 'Bestimmung maschinell ausgewählt, kann falsch sein.', X: 'Laut Formenlexikon nur so möglich.', F: 'Mehrere Formen möglich, hier nicht entschieden.', N: 'Unflektierter Name; der Kasus ergibt sich nur aus dem Zusammenhang.', V: 'Unser Formenlexikon kennt diese Form nicht, deshalb bleibt der Kasus offen.' };
const ATQ = {
  he: [{ was: 'Text', name: 'Westminster Leningrad Codex, nach Open Scriptures', u: 'https://github.com/openscriptures/morphhb', liz: 'gemeinfrei' }, { was: 'Grundformen und Bestimmungen', name: 'Open Scriptures Hebrew Bible', u: 'https://github.com/openscriptures/morphhb', liz: 'CC BY 4.0' }],
  grc: [{ was: 'Text', name: 'The Old Testament in Greek, hg. von Henry Barclay Swete (Cambridge 1909–1930), nach BibleBento', u: 'https://github.com/eliranwong/LXX-Swete-1930', liz: 'Werk gemeinfrei; Fassung GPL 3' }, { was: 'Mögliche Bestimmungen', name: 'MorphGNT (Neues Testament), hg. von James K. Tauber; wo dort mehrere stehen oder die Form fehlt, einmalig von KI ausgewählt oder ergänzt', u: 'https://github.com/morphgnt/sblgnt', liz: 'CC BY-SA 3.0' }],
  la: [{ was: 'Text', name: 'Vulgata Clementina (Clementine Text Project), nach open-bibles; æ als ae geschrieben', u: 'https://github.com/seven1m/open-bibles/blob/master/lat-clementine.usfx.xml', liz: 'gemeinfrei' }, { was: 'Auswahl der Bestimmung', name: 'LASLA-Modell 0.0.6 von Thibault Clérice, ein maschinelles Verfahren, einmalig vorab angewendet', u: 'https://github.com/PonteIneptique/latin-lasla-models', liz: 'Mozilla Public License 2.0' }, { was: 'Formenlexikon', name: 'William Whitaker, Words, nach dem Projekt „biblia“ von Caleb Stickney', u: 'https://github.com/calebstickney/biblia', liz: 'CC BY-SA 4.0' }, { was: 'Belegte Formen', name: 'PROIEL-Baumbank, Vulgata (Universität Oslo, hg. von Dag Haug)', u: 'https://github.com/proiel/proiel-treebank', liz: 'CC BY-NC-SA 3.0 US' }],
};
async function atText(id) {
  const [, lang, b, k] = id.split('.'), bu = await hole('at/buecher.json'), x = bu.b.find(x => x[0] === b); if (!x?.[2].includes(+k) || !ATQ[lang]) return null;
  const [kap, ue, ix] = await Promise.all([hole(`at/${lang}/${b}-${k}.json`), hole(`at/ue/${b}-${k}.json`), ntIndex(lang, 'at')]), F = ix.formen;
  const teil = (f, l, m, s, w, n) => ({ f, l: l < 0 ? null : ix.lem[l][0], i: l, h: l < 0 ? '' : ix.lem[l][1], g: ix.lem[l]?.[2] || '', bel: ix.lem[l]?.[3], m: [m].flat().map(y => F[y]), st: s || 'A', s: 'a', n, weitere: w?.map(y => F[y]) });
  return {
    id, lang, nt: true, o: 'at', b, titel: `${x[1]} ${k}`, autor: x[3], werk: { he: 'Hebräische Bibel', grc: 'Septuaginta', la: 'Vulgata' }[lang], datum: null, vers: false, bild: null, quellen: ATQ[lang],
    sek: kap.v.map(v => ({
      ref: `${k},${v.n}`, k: `${k},${v.n}`, a: `${k},${v.n}`, ueb: Object.fromEntries(Object.keys(ue).filter(n => n !== 'brenton' || lang === 'grc').map(n => [n, [[null, ue[n][v.n]]]])),
      z: [{ nr: String(v.n), w: v.w.map(w => ({ v: w[5] || '', n: (w[1] || '') + (/\u05be$/.test(w[1]) ? '' : ' '), p: Array.isArray(w[2]) && Array.isArray(w[2][0]) ? w[2].map(y => teil(y[0], y[1], y[2], y[3] || w[4])) : [teil(w[0], w[2], w[3], w[4], w[6], w[7])] })) }],
    })),
  };
}
async function ntText(id) {
  if (id.startsWith('at.')) return atText(id);
  const [, lang, b, k] = id.split('.'), bu = await hole('nt/buecher.json'), bi = bu.b.findIndex(x => x[0] === b); if (bi < 0 || !(k >= 1 && k <= bu.b[bi][3]) || !NTQ[lang]) return null;
  const [kap, ue, ix, nb] = await Promise.all([hole(`nt/${lang}/${b}-${k}.json`), hole(`nt/ue/${b}-${k}.json`), ntIndex(lang), hole('nt-bilder.json')]);
  const teil = (f, l, m, st) => ({ f, l: l < 0 ? null : ix.lem[l][0], i: l, h: l < 0 ? '' : ix.lem[l][1], g: ix.lem[l]?.[2] || '', bel: ix.lem[l]?.[3], m: Array.isArray(m) ? m.map(x => ix.formen[x]) : m < 0 ? [] : [ix.formen[m]], st: l < 0 ? 'O' : st || 'A', s: 'a' });
  const nach = (x, d) => { let i = bi, n = +k + d; if (n < 1) { i--; n = bu.b[i]?.[3]; } else if (n > bu.b[bi][3]) { i++; n = 1; } return bu.b[i] && { id: `nt.${lang}.${bu.b[i][0]}.${n}`, titel: `${bu.b[i][1]} ${n}` }; };
  return {
    id, lang, nt: true, o: 'nt', titel: `${bu.b[bi][1]} ${k}`, autor: lang === 'la' ? 'Vulgata' : 'Griechisches Neues Testament', werk: '', datum: null, vers: false, bild: ntBild(nb, lang, b, k), quellen: NTQ[lang], vor: nach(0, -1), folg: nach(0, 1), b,
    sek: kap.v.map(v => ({
      ref: `${k},${v.n}`, fehlt: !v.w, k: v.k || `${k},${v.n}`, a: v.a || `${k},${v.n}`,
      ueb: Object.fromEntries(Object.keys(ue).map(n => [n, v.u?.[n] || (ue[n][v.n] ? [[null, ue[n][v.n]]] : [])])),
      z: v.w ? [{ nr: String(v.n), w: v.w.map(w => ({ v: w[5] || '', n: (w[1] || '') + ' ', p: Array.isArray(w[2]) ? w[2].map(x => teil(x[0], x[1], x[2], w[4])) : [teil(w[0], w[2], w[3], w[4])] })) }] : [],
    })),
  };
}
// Jedes Buch hat ein Bild, das bei allen Kapiteln steht; die Offenbarung hat zu jedem Kapitel ein eigenes. Ohne passendes Bild bleibt der Platz leer
const ntBild = (nb, lang, b, k = 1) => { const x = b === 'REV' ? nb.rev[k - 1] : nb[lang][b]; return x && { ...x, datei: `nt/${x.f}.webp`, gross: `nt/${x.f}.webp` }; };
const NTC = 'bibel-1';
async function vBibel(lang) {
  const [bu, sps, nb] = await Promise.all([hole('nt/buecher.json'), hole('sprachen.json'), hole('nt-bilder.json')]); if (!NTQ[lang]) return vFehlt;
  const klein = b => { const x = ntBild(nb, lang, b); return x ? `<img src="bilder/nt/k-${x.f}.webp" width="56" height="56" alt="" loading="lazy">` : '<span class="ohne"></span>'; };
  return () => {
    setzeRaum(sps[lang]); st.zuletzt = lang; sichern();
    const z = st.nt[lang], bz = z && bu.b.find(x => x[0] === z.split('.')[0]), gr = [...new Set(bu.b.map(x => x[2]))];
    app.innerHTML = `<h1>Das Neue Testament</h1><div class="fassungen" role="group" aria-label="Fassung">${['la', 'grc'].map(l => `<a href="#/bibel/${l}" ${l === lang ? 'aria-current="page"' : ''}>${esc(sps[l].name)}</a>`).join('')}</div>` +
      (bz ? `<p><a class="knopf voll" href="#/lesen/nt.${lang}.${esc(z)}">Weiterlesen: ${esc(bz[1])} ${esc(z.split('.')[1])}</a></p>` : '') +
      gr.map(g => `<h2>${esc(g)}</h2><ul class="buecher">${bu.b.filter(x => x[2] === g).map(x => `<li><details${bz === x ? ' open' : ''}><summary>${klein(x[0])}${esc(x[1])}</summary><div class="kapitel">${Array.from({ length: x[3] }, (_, i) => `<a href="#/lesen/nt.${lang}.${x[0]}.${i + 1}" aria-label="${esc(x[1])} ${i + 1}">${i + 1}</a>`).join('')}</div></details></li>`).join('')}</ul>`).join('') +
      `<h2>Ohne Netz lesen</h2><p class="leise">Jedes geöffnete Kapitel bleibt auf diesem Gerät verfügbar. Sie können auch alles auf einmal laden, beide Sprachen mit Übersetzungen, Wörterbüchern und Bildern (Übertragung etwa 13 MB).</p><div class="reihe"><button class="knopf still" id="laden">Alles laden</button><span id="stand" role="status"></span></div>`;
    $('#laden').onclick = async e => {
      const k = e.target, s = $('#stand'); k.disabled = true;
      try {
        const c = await caches.open(NTC), u = ['buecher', 'grc', 'la', ...bu.b.flatMap(x => Array.from({ length: x[3] }, (_, i) => ['grc', 'la', 'ue'].map(o => `${o}/${x[0]}-${i + 1}`)).flat()), ...['grc', 'la'].flatMap(l => Array.from({ length: bu.lex[l] }, (_, i) => `lex/${l}-${i}`))].map(x => new URL(`data/nt/${x}.json`, document.baseURI).href).concat([...Object.values(nb.grc), ...Object.values(nb.la), ...nb.rev].flatMap(x => [x.f, 'k-' + x.f]).map(f => new URL(`bilder/nt/${f}.webp`, document.baseURI).href));
        let n = 0; const eins = async () => { for (let x; x = u.pop();) { if (!await c.match(x)) await c.add(x); n++; if (s.isConnected && n % 10 === 0) s.textContent = `${Math.round(100 * n / (n + u.length))} %`; } };
        await Promise.all(Array.from({ length: 8 }, eins)); s.textContent = 'Alles ist auf diesem Gerät.';
      } catch { s.textContent = 'Das Laden wurde unterbrochen. Beim nächsten Versuch geht es dort weiter.'; k.disabled = false; }
    };
  };
}

async function vQuellen() {
  const [wb, ts, bi] = await Promise.all([hole('woerterbuecher.json'), hole('texte.json'), hole('bilder.json')]); const um = await hole('uebersetzungen.json'), nb = await hole('nt-bilder.json'), tx = await Promise.all(ts.filter(t => !t.ziel).map(t => hole(`texte/${t.id}.json`)));
  const li = (n, u, l, h, lu) => `<li><a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a> (${lu ? `<a href="${esc(lu)}" target="_blank" rel="noopener">${esc(l)}</a>` : esc(l)})${h ? `<br><span class="leise klein">${esc(h)}</span>` : ''}</li>`;
  return () => { app.innerHTML = `<h1>Quellen</h1><h2>Wörterbücher</h2><ul>${Object.values(wb).map(w => li(w.voll, w.u, w.liz, w.hinweis)).join('')}</ul>` + tx.map(t => `<h2>${esc(t.werk)}${ts.some(x => x.id !== t.id && x.gruppe && x.gruppe === ts.find(y => y.id === t.id).gruppe) ? ', ' + esc(t.autor) : ''}</h2><ul>${t.quellen.map(q => li(`${q.was}: ${q.name}`, q.u, q.liz)).join('')}</ul>`).join('') +
    `${[['Hebräisch', 'he'], ['Griechisch', 'grc'], ['Lateinisch', 'la']].map(([n, l]) => `<h2>Exodus 3, ${n.toLowerCase()}</h2><ul>${ATQ[l].map(q => li(`${q.was}: ${q.name}`, q.u, q.liz)).join('')}</ul>`).join('')}<p class="leise klein">Im lateinischen Exodus wählt ein maschinelles Verfahren unter den Formen aus, die das Formenlexikon oder das von Hand bestimmte Neue Testament kennt. Widersprechen sie dem Verfahren, gilt das Lexikon; lässt es mehrere Formen zu, stehen alle da. Was maschinell ausgewählt ist, trägt am Wort einen Vermerk und kann falsch sein. Im Griechischen sind Formen, die im Neuen Testament immer gleich bestimmt sind, von dort übernommen; die übrigen sind einmalig von KI ausgewählt oder ergänzt und ebenso gekennzeichnet.</p><h2>Neues Testament, griechisch</h2><ul>${NTQ.grc.map(q => li(`${q.was}: ${q.name}`, q.u, q.liz)).join('')}</ul><h2>Neues Testament, lateinisch</h2><ul>${NTQ.la.map(q => li(`${q.was}: ${q.name}`, q.u, q.liz)).join('')}</ul><p class="leise klein">Die Baumbank deckt nicht alle Verse ab. Fehlt eine Bestimmung, übernehmen wir sie nur, wenn die Form im übrigen lateinischen Neuen Testament immer gleich bestimmt ist, oder nennen alle dort vorkommenden Möglichkeiten; sonst bleibt das Feld leer. Beides ist am Wort vermerkt. Die Kurzbedeutungen der rund 2.200 häufigsten Wörter sind Wort für Wort an Pape, Georges oder Preuschen geprüft; was sich dort nicht fand, ist weggelassen. Preuschens Taschenwörterbuch (8. Aufl., de Gruyter 2005) ist geschützt und nur nachgeschlagen, nicht übernommen. Eigennamen sind an der Textbibel und an Luther geprüft.</p><h2>Bibelübersetzungen</h2><ul>${Object.values(um).map(m => li(m.name + ', ' + m.aus, m.u, m.liz, m.hinweis)).join('')}</ul>` +
    `<h2>Bilder zum Neuen Testament</h2>${[['Griechisch', Object.values(nb.grc)], ['Lateinisch', Object.values(nb.la)], ['Offenbarung, beide Sprachen', nb.rev]].map(([n, x]) => `<details><summary>${n}, ${x.length} Bilder</summary><ul>${x.map(b => li(b.titel, b.u, b.liz, b.angabe, b.lizu)).join('')}</ul></details>`).join('')}<p class="leise klein">Alle Bilder sind beschnitten und verkleinert. Die Scheiben des Paulusfensters sind schräg von unten fotografiert; sie sind geradegerichtet und die meisten aufgehellt. Die Benennung der Szenen folgt der Liste von Painton Cowen (<a href="https://therosewindow.com/pilot/Chartres/w04-whole.htm" target="_blank" rel="noopener">therosewindow.com</a>) und den Katalogen der Museen; einige Szenen stammen aus Apostellegenden, nicht aus dem Neuen Testament. Die Zuordnung zu den Büchern ist unsere Auswahl. Für den 2. Korintherbrief und den 1. Timotheusbrief gibt es auf der griechischen Seite kein Bild, weil es in der Handschrift fehlt.</p>` +
    `<h2>Bilder</h2><ul>${Object.values(bi).map(b => li(b.titel, b.u, b.liz, b.angabe, b.lizu)).join('')}</ul><p class="leise klein">Die Bilder sind beschnitten und verkleinert, nicht retuschiert. Ausnahmen in der Aufbereitung: Die Dattelpalme und das Mosaik aus Pella sind entzerrt, weil sie schräg fotografiert wurden; beim Mosaik ist außerdem der Farbstich ausgeglichen, der Kontrast erhöht und der äußere Wellenrand weggelassen; beim Taucher von Paestum sind Licht, Kontrast und Farbe kräftiger als auf dem Foto. Die Kuppel aus Samarkand ist kreisrund freigestellt und aufgehellt, das Fliesenmosaik für die Nacht abgedunkelt; die Bilder aus Naro erscheinen nachts dunkler. Gründe: Der lateinische Nachtgrund ist ein Stück der Wand aus Boscotrecase, der lateinische Taggrund ist aus bildfreien Stellen des Esel-Mosaiks zusammengesetzt. Die Gründe der anderen Sprachen sind einfarbige Flächen im Ton des Werks; ihr feines Korn ist rechnerisch aus der Oberfläche des Bildes abgeleitet, kein Ausschnitt daraus.</p>` +
    `<h2>Was von KI stammt</h2><p>Die Kurzbedeutungen („Bedeutung hier“), einmalig vorab erstellt und im Wörterbuch nachgeschlagen, die gekennzeichneten Berichtigungen der Annotation sowie die Grundformen und Bestimmungen der griechischen und lateinischen Genesis. Für sie gibt es keine frei nutzbare fertige Bestimmung; sie sind an den Wörterbüchern und, soweit die Formen dort vorkommen, am griechischen und lateinischen Neuen Testament der PROIEL-Baumbank verglichen. Beim Lesen arbeitet keine KI, ebenso wenig beim Prüfen der Vokabeln: Ihre Eingabe wird mit den Kurzbedeutungen und den mitgelieferten Wörterbuchartikeln verglichen.</p><h2>Schriften</h2><p>EB Garamond, Noto Serif Hebrew und Amiri (SIL Open Font License).</p>`; };
}
const vFehlt = () => { app.innerHTML = '<h1>Nicht gefunden</h1><p><a href="#/">Zu den Texten</a></p>'; };

let lauf = 0;
async function weg() {
  const [, a = '', b, c] = location.hash.replace(/^#/, '').split('/').map(x => { try { return decodeURIComponent(x); } catch { return ''; } }), n = ++lauf;
  for (const l of document.querySelectorAll('nav a')) { const z = l.getAttribute('href').slice(2); z === a || (!z && (a === 'lesen' || a === 'bibel')) ? l.setAttribute('aria-current', 'page') : l.removeAttribute('aria-current'); }
  let mal;
  try { mal = a === '' ? await vTexte() : a === 'lesen' ? await vLesen(b, c) : a === 'vokabeln' ? await vVokabeln(b) : a === 'bibel' ? await vBibel(b) : a === 'quellen' ? await vQuellen() : vFehlt; }
  catch { mal = () => { app.innerHTML = '<h1>Nicht erreichbar</h1><p>Die Daten ließen sich nicht laden. Bitte prüfen Sie die Verbindung.</p><button class="knopf">Noch einmal versuchen</button>'; $('button', app).onclick = weg; }; }
  if (n !== lauf) return; app.onclick = null; document.body.classList.remove('halle', 'randreiter', 'blende', 'wechsel'); malEnde = null; const hin = mal(); scrollTo(0, 0); if (typeof hin === 'function') hin();
}
addEventListener('hashchange', () => weg().then(() => app.focus({ preventScroll: true }))); weg();
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => { });
