// Önellenőrző teszt: kérdésbankból sorsolt kérdések, azonnali magyarázattal.
// Az adatok (BANK, KONYV) a generátor által beágyazott JSON-ból jönnek. Külső függőség nincs.
(function () {
  'use strict';
  const B = window.BANK, K = window.KONYV;
  const DB = 12;
  const $ = (sel, el) => (el || document).querySelector(sel);
  const el = (tag, attrs, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === 'class') e.className = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const c of kids.flat()) if (c != null) e.append(c.nodeType ? c : document.createTextNode(c));
    return e;
  };
  const kever = (a, r) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const rnd = Math.random;
  const tarol = {
    get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* privát mód */ } }
  };
  const kulcs = 'teszt:' + K.rovid + ':' + B.fejezet;

  // ---- sorsolás: szakaszonként rétegzett, típusban vegyes
  function sorsol(osszes) {
    const kerd = B.kerdesek.slice();
    if (osszes) return kever(kerd, rnd);
    const szak = {};
    kever(kerd, rnd).forEach(q => { (szak[q.szakasz || '-'] = szak[q.szakasz || '-'] || []).push(q); });
    const sorok = kever(Object.values(szak), rnd);
    const ki = [];
    while (ki.length < Math.min(DB, kerd.length)) {
      let volt = false;
      for (const s of sorok) { if (s.length && ki.length < DB) { ki.push(s.shift()); volt = true; } }
      if (!volt) break;
    }
    return ki;
  }

  let sor = [], idx = 0, pont = 0, valaszok = [];

  function szam(s) { return parseFloat(String(s).replace(/\s/g, '').replace(',', '.')); }
  function fmt(x) { return String(x).replace('.', ','); }

  function szakaszLink(q) {
    if (!q.szakasz || !K.hivatkozasok[q.szakasz]) return null;
    const h = K.hivatkozasok[q.szakasz];
    return el('a', { href: h.url, target: '_blank', rel: 'noopener' }, 'Tankönyv: ' + h.szam + ' ' + h.cim);
  }

  function kerdesNezet() {
    const q = sor[idx];
    const tart = $('#tartalom');
    tart.innerHTML = '';
    const halado = el('div', { class: 'halado' }, el('div', { class: 'csik', style: 'width:' + (100 * idx / sor.length) + '%' }));
    const fej = el('div', { class: 'qfej' }, el('span', {}, (idx + 1) + '. kérdés / ' + sor.length), el('span', { class: 'tipus' }, {
      egy: 'egy helyes válasz', tobb: 'több helyes válasz is lehet', igaz: 'igaz vagy hamis', szam: 'számolás', par: 'párosítás'
    }[q.tipus] || ''));
    const doboz = el('section', { class: 'kerdes', 'aria-live': 'polite' });
    doboz.append(el('h2', {}, q.kerdes || q.allitas));
    if (q.tipus === 'igaz' && q.kerdes && q.allitas) doboz.append(el('p', { class: 'allitas' }, '„' + q.allitas + '”'));
    const urlap = el('form', { class: 'valaszok', onsubmit: e => { e.preventDefault(); ellenoriz(); } });
    let olvas;
    if (q.tipus === 'egy' || q.tipus === 'tobb') {
      const sorrend = kever(q.valaszok.map((v, i) => i), rnd);
      const t = q.tipus === 'egy' ? 'radio' : 'checkbox';
      sorrend.forEach((i, j) => {
        urlap.append(el('label', { class: 'opcio' }, el('input', { type: t, name: 'v', value: i }), el('span', { class: 'betu' }, 'ABCDEFGH'[j] + ')'), el('span', {}, q.valaszok[i])));
      });
      olvas = () => [...urlap.querySelectorAll('input:checked')].map(x => +x.value);
    } else if (q.tipus === 'igaz') {
      ['Igaz', 'Hamis'].forEach((v, i) => urlap.append(el('label', { class: 'opcio' }, el('input', { type: 'radio', name: 'v', value: i === 0 ? '1' : '0' }), el('span', {}, v))));
      olvas = () => { const x = urlap.querySelector('input:checked'); return x ? x.value === '1' : null; };
    } else if (q.tipus === 'szam') {
      const inp = el('input', { type: 'text', inputmode: 'decimal', autocomplete: 'off', 'aria-label': 'Válasz' });
      urlap.append(el('div', { class: 'szamsor' }, inp, el('span', { class: 'egyseg' }, q.egyseg || '')));
      urlap.append(el('p', { class: 'megj' }, 'Tizedesvesszőt és tizedespontot is elfogadunk' + (q.tures ? '; a tűrés ±' + fmt(q.tures) + (q.relativ ? ' %' : '') + '.' : '.')));
      olvas = () => inp.value.trim() === '' ? null : szam(inp.value);
      setTimeout(() => inp.focus(), 50);
    } else if (q.tipus === 'par') {
      const jobb = kever(q.parok.map((p, i) => i), rnd);
      q.parok.forEach((p, i) => {
        const s = el('select', { 'data-i': i }, el('option', { value: '' }, '– válassz –'), ...jobb.map(j => el('option', { value: j }, q.parok[j][1])));
        urlap.append(el('div', { class: 'parsor' }, el('span', { class: 'bal' }, p[0]), s));
      });
      olvas = () => [...urlap.querySelectorAll('select')].map(s => s.value === '' ? null : +s.value);
    }
    const gombok = el('div', { class: 'gombok' }, el('button', { type: 'submit' }, 'Ellenőrzés'));
    urlap.append(gombok);
    doboz.append(urlap);
    const visszajelzes = el('div', { class: 'visszajelzes', hidden: '' });
    urlap.insertBefore(visszajelzes, gombok);
    tart.append(halado, fej, doboz);

    function ellenoriz() {
      const v = olvas();
      if (v == null || (Array.isArray(v) && (v.length === 0 || v.some(x => x == null) && q.tipus === 'par'))) {
        visszajelzes.hidden = false; visszajelzes.className = 'visszajelzes figyelem';
        visszajelzes.textContent = 'Előbb válaszolj!'; return;
      }
      let jo = false, reszpont = 0, helyesSzoveg = '';
      if (q.tipus === 'egy') { jo = v.length === 1 && v[0] === q.helyes; helyesSzoveg = q.valaszok[q.helyes]; }
      else if (q.tipus === 'tobb') {
        const h = new Set(q.helyes); jo = v.length === h.size && v.every(x => h.has(x));
        helyesSzoveg = q.helyes.map(i => q.valaszok[i]).join('; ');
      } else if (q.tipus === 'igaz') { jo = v === q.helyes; helyesSzoveg = q.helyes ? 'igaz' : 'hamis'; }
      else if (q.tipus === 'szam') {
        const t = q.relativ ? Math.abs(q.valasz) * (q.tures || 1) / 100 : (q.tures != null ? q.tures : Math.abs(q.valasz) * 0.01);
        jo = Math.abs(v - q.valasz) <= t + 1e-9; helyesSzoveg = fmt(q.valasz) + (q.egyseg ? ' ' + q.egyseg : '');
      } else if (q.tipus === 'par') {
        const db = v.filter((x, i) => x === i).length; reszpont = db / q.parok.length; jo = db === q.parok.length;
        helyesSzoveg = q.parok.map(p => p[0] + ' – ' + p[1]).join('; ');
      }
      const kapott = jo ? 1 : (q.tipus === 'par' ? reszpont : 0);
      pont += kapott;
      valaszok.push({ q, jo, kapott });
      urlap.querySelectorAll('input,select').forEach(x => x.disabled = true);
      // a választási lehetőségek megjelölése
      if (q.tipus === 'egy' || q.tipus === 'tobb') {
        const h = new Set(q.tipus === 'egy' ? [q.helyes] : q.helyes);
        urlap.querySelectorAll('label.opcio').forEach(l => {
          const i = +l.querySelector('input').value;
          if (h.has(i)) l.classList.add('helyes');
          else if (l.querySelector('input').checked) l.classList.add('rossz');
        });
      }
      if (q.tipus === 'par') {
        urlap.querySelectorAll('select').forEach((s, i) => s.parentElement.classList.add(+s.value === i ? 'helyes' : 'rossz'));
      }
      visszajelzes.hidden = false;
      visszajelzes.className = 'visszajelzes ' + (jo ? 'jo' : 'nemjo');
      visszajelzes.innerHTML = '';
      visszajelzes.append(el('strong', {}, jo ? 'Helyes.' : (q.tipus === 'par' && kapott > 0 ? 'Részben helyes (' + Math.round(kapott * 100) + '%).' : 'Nem helyes.')));
      if (!jo) visszajelzes.append(el('p', {}, 'A helyes válasz: ' + helyesSzoveg));
      if (q.magyarazat) visszajelzes.append(el('p', {}, q.magyarazat));
      const l = szakaszLink(q); if (l) visszajelzes.append(el('p', { class: 'link' }, l));
      gombok.innerHTML = '';
      gombok.append(el('button', { type: 'button', onclick: () => { idx++; idx < sor.length ? kerdesNezet() : eredmeny(); } }, idx + 1 < sor.length ? 'Következő kérdés' : 'Eredmény'));
      gombok.querySelector('button').focus();
    }
  }

  function eredmeny() {
    const tart = $('#tartalom');
    tart.innerHTML = '';
    const sz = Math.round(100 * pont / sor.length);
    const legjobb = tarol.get(kulcs) || 0;
    if (sz > legjobb) tarol.set(kulcs, sz);
    const ert = sz >= 85 ? 'Kiváló: a fejezet fő gondolatai biztosan a tiéd.' : sz >= 65 ? 'Jó eredmény; az alábbi hibás válaszok szakaszait érdemes újraolvasni.' :
      sz >= 40 ? 'Részben sikerült. Olvasd újra a megjelölt szakaszokat, majd próbálkozz új kérdéssorral.' : 'Érdemes a fejezetet újra átolvasni, és utána új kérdéssort kérni.';
    tart.append(el('section', { class: 'eredmeny' },
      el('h2', {}, 'Eredmény: ' + (Math.round(pont * 10) / 10).toString().replace('.', ',') + ' / ' + sor.length + ' pont (' + sz + '%)'),
      el('p', {}, ert),
      el('p', { class: 'megj' }, 'Eddigi legjobb eredményed ezen a gépen: ' + Math.max(sz, legjobb) + '%. (Az adat csak a böngésződben tárolódik.)')));
    const lista = el('ol', { class: 'osszesito' });
    valaszok.forEach(v => {
      const l = szakaszLink(v.q);
      lista.append(el('li', { class: v.jo ? 'jo' : 'nemjo' }, el('span', { class: 'jel' }, v.jo ? 'helyes' : (v.kapott > 0 ? 'részben' : 'hibás')), ' ', v.q.kerdes || v.q.allitas, l ? el('span', { class: 'kis' }, ' · ', l) : null));
    });
    tart.append(lista);
    tart.append(el('div', { class: 'gombok' }, el('button', { type: 'button', onclick: () => indit(false) }, 'Új kérdéssor'),
      el('button', { type: 'button', class: 'masodlagos', onclick: () => indit(true) }, 'Gyakorlás a teljes kérdésbankkal (' + B.kerdesek.length + ')')));
  }

  function indit(osszes) {
    sor = sorsol(osszes); idx = 0; pont = 0; valaszok = [];
    $('#bevezeto').hidden = true;
    kerdesNezet();
    window.scrollTo(0, 0);
  }

  document.addEventListener('DOMContentLoaded', () => {
    const l = tarol.get(kulcs);
    $('#bevezeto').append(el('p', {}, 'A ' + B.kerdesek.length + ' kérdéses bankból minden indításkor ' + Math.min(DB, B.kerdesek.length) +
      ' kérdést sorsolunk, a fejezet szakaszait arányosan lefedve. Minden válasz után magyarázatot és a tankönyv megfelelő szakaszára mutató hivatkozást kapsz.' +
      (l != null ? ' Eddigi legjobb eredményed: ' + l + '%.' : '')));
    $('#bevezeto').append(el('div', { class: 'gombok' }, el('button', { type: 'button', onclick: () => indit(false) }, 'Teszt indítása'),
      el('button', { type: 'button', class: 'masodlagos', onclick: () => indit(true) }, 'Gyakorlás a teljes kérdésbankkal')));
  });
})();
