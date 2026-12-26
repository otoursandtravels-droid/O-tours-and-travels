// Site features. Pages, links and trip details all work without this file.
{
  const WA = 'https://wa.me/917843091499?text=', HI = "Hello O'Tours & Travels, ";
  const $ = id => document.getElementById(id), all = (s, r = document) => [...r.querySelectorAll(s)];
  const base = document.body.dataset.base, find = s => TRIPS.find(t => t.s === s);
  const nd = t => t.n + ' nights, ' + (t.n + 1) + ' days';
  const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
  const plural = (n, a, b) => n + ' ' + (n === 1 ? a : b);
  const people = (a, k) => [a > 0 && plural(a, 'adult', 'adults'), k > 0 && plural(k, 'child', 'children')].filter(Boolean).join(' and ');
  const label = s => s.value ? s.options[s.selectedIndex].text : '';

  // Menu on small screens
  const burger = document.querySelector('.burger'), nav = $('nav');
  const menu = on => { nav.classList.toggle('open', on); burger.setAttribute('aria-expanded', on); };
  burger.addEventListener('click', () => menu(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) { menu(false); document.activeElement.blur(); } });

  // Films: a pause button, and no autoplay for people who prefer less motion
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  all('[data-film]').forEach(v => {
    const b = v.nextElementSibling, show = () => { b.textContent = v.paused ? 'Play film' : 'Pause film'; };
    v.muted = true;
    if (calm) { v.removeAttribute('autoplay'); v.pause(); } else v.play().catch(show);
    v.addEventListener('play', show); v.addEventListener('pause', show);
    b.addEventListener('click', () => v.paused ? v.play().catch(() => {}) : v.pause());
    show();
  });

  // Home search opens the finder with the answers filled in
  $('find')?.addEventListener('submit', e => {
    e.preventDefault();
    const h = ['d', 'm', 'n'].map(k => $('s-' + k).value || 'any').join('_');
    location.href = 'packages.html#find_' + h;
  });

  // Filters on the trip pages
  const form = $('filters');
  if (form) {
    const tiles = all('#grid .tile'); let dest = '';
    const wide = tiles.map(t => t.className);
    const run = () => {
      const moods = all('[name=mood]:checked').map(i => i.value), m = $('q-m').value, [a, b] = $('q-n').value.split('-').map(Number);
      let n = 0;
      tiles.forEach(t => {
        const d = t.dataset, ok = (!dest || d.d === dest) && moods.every(x => d.mood.split(' ').includes(x)) && (!m || d.m.split(' ').includes(m)) && (!a || (+d.n >= a && +d.n <= b));
        t.hidden = !ok; n += ok;
      });
      const on = n < tiles.length;
      tiles.forEach((t, i) => { t.className = on ? 'tile ' + (n < 3 ? 'w6 tall' : 'w4') : wide[i]; });
      $('none').hidden = n > 0;
      $('q-c').textContent = on ? plural(n, 'trip fits', 'trips fit') : '';
    };
    const [k, d, m, n] = location.hash.slice(1).split('_');
    if (k === 'find') { dest = d === 'any' ? '' : d; if (m !== 'any') $('q-m').value = m; if (n !== 'any') $('q-n').value = n; }
    form.addEventListener('change', run);
    form.addEventListener('submit', e => e.preventDefault());
    form.addEventListener('reset', () => { dest = ''; setTimeout(run); });
    run();
    if (k === 'find') form.scrollIntoView();
  }

  // Month finder
  const rail = $('rail');
  if (rail) {
    const set = i => { $('when-m').textContent = i.value; rail.scrollLeft = 0; };
    const now = $('m' + (new Date().getMonth() + 1)); now.checked = true; set(now);
    all('.months input').forEach(i => i.addEventListener('change', () => set(i)));
    all('[data-rail]').forEach(b => b.addEventListener('click', () => rail.scrollBy({ left: b.dataset.rail * rail.clientWidth * .8, behavior: 'smooth' })));
  }

  // Trip tile built from the catalogue
  const tile = t => {
    const a = el('a', { href: base + 'trips/' + t.s + '.html' }, el('img', { src: base + t.img, alt: t.d }), el('div', {}, el('h3', { textContent: t.name }), el('p', { textContent: nd(t) }), el('p', { className: 'via', textContent: t.route })));
    return el('article', { className: 'tile' }, a);
  };

  // Trip matcher
  $('matcher')?.addEventListener('change', e => {
    const v = n => e.currentTarget.querySelector(`[name=${n}]:checked`)?.value, who = v('who'), want = v('want'), len = +v('len');
    if (!who || !want || !len) return;
    const score = t => (t.mood.includes(want) ? 10 : 0) + (t.mood.includes(who) ? 4 : 0) - Math.abs(t.n - len) * 2 + (t.m.includes(new Date().getMonth() + 1) ? .5 : 0);
    const best = [...TRIPS].sort((a, b) => score(b) - score(a)), pick = [];
    for (const t of best) if (pick.length < 3 && !pick.some(p => p.d === t.d)) pick.push(t);
    $('matches').replaceChildren(...pick.map(tile));
  });

  // Planner
  const plan = $('planner');
  if (plan) {
    const write = () => {
      const place = label($('f-place')), month = label($('f-month')), n = +$('f-nights').value, who = people(+$('f-adults').value, +$('f-kids').value), note = $('f-note').value.trim();
      const t = HI + "I'd like to plan a trip" + (place && ' to ' + place) + (month && ' in ' + month) + (n > 0 ? ', about ' + plural(n, 'night', 'nights') : '') + (who && ', for ' + who) + '.' + (place ? '' : " I haven't decided where yet, please suggest.") + (note && ' Note: ' + note);
      $('msg').textContent = t; $('send').href = WA + encodeURIComponent(t);
    };
    plan.addEventListener('input', write);
    plan.addEventListener('submit', e => { e.preventDefault(); $('send').click(); });
    write();
  }

  // Price request on a trip page
  const ask = document.querySelector('.ask');
  if (ask) {
    const t = find(ask.dataset.trip), go = ask.querySelector('[data-go]');
    const write = () => {
      const m = $('a-m').selectedIndex ? $('a-m').value : '', who = people(+$('a-a').value, +$('a-k').value);
      go.href = WA + encodeURIComponent(HI + `please send me a price for ${t.name} (${t.d}), ${t.n}N/${t.n + 1}D` + (m && ' in ' + m) + (who && ', for ' + who) + `. Hotels: ${$('a-h').value}.`);
    };
    ask.addEventListener('input', write);
    ask.addEventListener('submit', e => { e.preventDefault(); go.click(); });
    write();
  }

  // Picture viewer
  all('[data-zoom]').forEach(b => b.addEventListener('click', () => {
    const d = el('dialog', { id: 'zoom' }, el('img', { src: b.dataset.zoom, alt: b.firstElementChild.alt }));
    document.body.append(d); d.addEventListener('click', () => d.close()); d.addEventListener('close', () => d.remove()); d.showModal();
  }));

  // Shortlist and side-by-side comparison, kept in this browser only
  const KEY = 'otours-trips', box = $('list');
  let list = [];
  try { list = (JSON.parse(localStorage.getItem(KEY)) || []).filter(find); } catch {}
  const draw = () => {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch {}
    all('[data-save]').forEach(b => { const on = list.includes(b.dataset.save); b.setAttribute('aria-pressed', on); if ('text' in b.dataset) b.textContent = on ? 'On your shortlist' : 'Add to shortlist'; });
    all('[data-count]').forEach(b => { b.hidden = !list.length; b.textContent = list.length; });
    const body = $('list-body'), ts = list.map(find);
    if (!ts.length) return body.replaceChildren(el('p', { textContent: 'Nothing here yet. Tap the heart on any trip to save it, then compare them side by side.' }));
    const row = (h, f) => el('tr', {}, el('th', { scope: 'row', textContent: h }), ...ts.map(t => { const c = el('td'); c.append(f(t)); return c; }));
    const table = el('table', {},
      el('tr', {}, el('td'), ...ts.map(t => el('th', { scope: 'col' }, el('img', { src: base + t.img, alt: '' }), el('a', { href: base + 'trips/' + t.s + '.html', textContent: t.name })))),
      row('Length', nd), row('Route', t => t.route), row('Best time', t => t.best), row('Good for', t => t.moods), row('Highlights', t => t.see.join(', ')),
      row('', t => { const b = el('button', { type: 'button', textContent: 'Remove' }); b.dataset.save = t.s; return b; }));
    const wrap = el('div', { className: 'cmp' }, table); wrap.style.setProperty('--c', ts.length);
    const send = el('a', { className: 'btn', textContent: 'Send shortlist on WhatsApp', href: WA + encodeURIComponent(HI + 'please send me details and prices for:\n' + ts.map(t => `- ${t.name} (${t.n}N/${t.n + 1}D)`).join('\n')) });
    body.replaceChildren(wrap, send);
  };
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-save]');
    if (b) { const s = b.dataset.save; list = list.includes(s) ? list.filter(x => x !== s) : [...list, s]; draw(); }
    else if (e.target.closest('[data-open-list]')) box.showModal();
    else if (e.target.closest('[data-close]') || e.target === box) box.close();
  });
  draw();
}
