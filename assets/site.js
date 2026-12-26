// Small extras. The site reads and links fine without this file.
{
  const WA = 'https://wa.me/917843091499?text=';
  const $ = id => document.getElementById(id);
  const all = s => [...document.querySelectorAll(s)];

  // Keep the destination bar tucked right under the header.
  const top = document.querySelector('.top');
  const fit = () => document.documentElement.style.setProperty('--top', top.offsetHeight + 'px');
  fit();
  addEventListener('resize', fit);

  // Month finder: start on the current month, rewind the rail on change.
  const rail = $('rail');
  if (rail) {
    $('m' + (new Date().getMonth() + 1)).checked = true;
    all('.months input').forEach(m => m.addEventListener('change', () => { rail.scrollLeft = 0; }));
    all('[data-rail]').forEach(b => b.addEventListener('click', () =>
      rail.scrollBy({ left: b.dataset.rail * rail.clientWidth * 0.8, behavior: 'smooth' })));
  }

  // Trip planner: writes the WhatsApp message as the form is filled in.
  const form = $('planner');
  if (form) {
    const v = id => $(id).value.trim();
    const count = (n, one, many) => n + ' ' + (n === 1 ? one : many);
    const write = () => {
      const place = $('f-place').selectedIndex ? v('f-place') : '';
      const month = $('f-month').selectedIndex ? v('f-month') : '';
      const nights = +v('f-nights'), adults = +v('f-adults'), kids = +v('f-kids');
      const who = [adults > 0 && count(adults, 'adult', 'adults'), kids > 0 && count(kids, 'child', 'children')].filter(Boolean).join(' and ');
      let t = "Hello O'Tours & Travels, I'd like to plan a trip";
      if (place) t += ' to ' + place;
      if (month) t += ' in ' + month;
      if (nights > 0) t += ', about ' + count(nights, 'night', 'nights');
      if (who) t += ', for ' + who;
      t += '.';
      if (!place) t += " I haven't decided where yet, please suggest.";
      if (v('f-note')) t += ' Note: ' + v('f-note');
      $('msg').textContent = t;
      $('send').href = WA + encodeURIComponent(t);
    };
    form.addEventListener('input', write);
    form.addEventListener('submit', e => { e.preventDefault(); $('send').click(); });
    write();
  }

  // Shortlist: kept in this browser only, sent as one WhatsApp message.
  const KEY = 'otours-shortlist';
  let list = [];
  try { list = JSON.parse(localStorage.getItem(KEY)) || []; } catch {}
  const draw = () => {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch {}
    all('[data-save]').forEach(b => {
      const on = list.includes(b.dataset.save);
      b.hidden = false;
      b.setAttribute('aria-pressed', on);
      b.textContent = on ? 'Shortlisted' : 'Add to shortlist';
    });
    $('tray').hidden = !list.length;
    $('tray-n').textContent = list.length + ' shortlisted';
    $('tray-names').textContent = list.join(', ');
    $('tray-send').href = WA + encodeURIComponent("Hello O'Tours & Travels, please send me details and prices for:\n" + list.map(x => '- ' + x).join('\n'));
  };
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-save]');
    if (b) list = list.includes(b.dataset.save) ? list.filter(x => x !== b.dataset.save) : [...list, b.dataset.save];
    else if (e.target.id === 'tray-clear') list = [];
    else return;
    draw();
  });
  draw();
}
