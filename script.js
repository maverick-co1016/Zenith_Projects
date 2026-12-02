const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const txt = (sel, v) => { const e = $(sel); if (e) e.textContent = v; };
const html = (sel, v) => { const e = $(sel); if (e) e.innerHTML = v; };
let D;

function showError(msg) {
  let b = $('#siteError');
  if (!b) { b = document.createElement('p'); b.id = 'siteError'; b.className = 'err'; document.body.prepend(b); }
  b.textContent = msg;
}
window.addEventListener('error', e => showError('Page script error: ' + e.message));

fetch('data.json', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('data.json not found (' + r.status + ')'); return r.json(); })
  .then(d => { D = d; init(); })
  .catch(e => showError('Could not load the site data: ' + e.message + '. Open the site with VS Code Live Server (not by double-clicking index.html).'));

function links() {
  const b = D.business, digits = String(b.phone || '').replace(/\D/g, '');
  const wa = `https://wa.me/${b.whatsapp}?text=${encodeURIComponent('Hello Zenith Projects, I would like to enquire about your services.')}`;
  const d2 = String(b.phone2 || '').replace(/\D/g, '');
  return { tel: 'tel:+' + (digits.length === 10 ? '91' + digits : digits), tel2: 'tel:+' + (d2.length === 10 ? '91' + d2 : d2), wa, form: b.google_form_url, map: b.map_directions_url, mail: 'mailto:' + b.email };
}

function init() {
  const b = D.business || {}, L = links();
  if (!b.phone) showError('data.json has no business details. Run: python update_site.py');
  $$('[data-b]').forEach(e => e.textContent = b[e.dataset.b] ?? '');
  $$('[data-link]').forEach(e => {
    const k = e.dataset.link; e.href = L[k];
    if (k === 'wa' || k === 'map' || k === 'form') { e.target = '_blank'; e.rel = 'noopener'; }
    if (!e.textContent.trim()) e.textContent = e.dataset.label || ({ tel: b.phone, tel2: b.phone2, mail: b.email }[k] || '');
  });
  document.title = `${b.business_name} | Government Tenders & Manpower Supply, ${b.city}`;
  const map = $('#map'); if (map) map.src = b.map_embed_url;
  txt('#yr', new Date().getFullYear());
  html('#brands', (D.brands || []).map(x => `<div class="brand">${x.logo ? `<img src="${esc(x.logo)}" alt="${esc(x.name)}">` : esc(x.name)}</div>`).join(''));
  txt('#brandCount', (D.brands || []).length);
  html('#pillars', (D.pillars || []).map(p => `<div class="pillar"><h3>${esc(p.title)}</h3><p>${esc(p.text)}</p></div>`).join(''));
  html('#quotes', (D.testimonials || []).map(t => `<blockquote><p>${esc(t.quote)}</p><cite>${esc(t.name)}, ${esc(t.role)}</cite></blockquote>`).join(''));
  renderStatus(); setInterval(renderStatus, 60000);
  initUI(); initChat();
}

function renderStatus() {
  const b = D.business, now = new Date(new Date().toLocaleString('en-US', { timeZone: 'Asia/Kolkata' }));
  const h = now.getHours() + now.getMinutes() / 60, open = now.getDay() >= 1 && now.getDay() <= 6 && h >= b.open_hour && h < b.close_hour;
  const t = open ? 'Open now' : 'Closed now';
  const s = $('#status'); if (s) { s.textContent = t; s.className = 'status ' + (open ? 'open' : 'closed'); }
  txt('#status2', t);
}

function initUI() {
  const nav = $('#nav'), mb = $('.menu-btn');
  mb.addEventListener('click', () => mb.setAttribute('aria-expanded', nav.classList.toggle('open')));
  nav.addEventListener('click', () => nav.classList.remove('open'));
  $('#privacyBtn').addEventListener('click', () => $('#privacy').showModal());
  $('#privacyClose').addEventListener('click', () => $('#privacy').close());
}

function initChat() {
  const C = D.chat, b = D.business, L = links();
  if (!C || !C.faqs) { $('#chat').hidden = true; return; }
  const log = $('#chatLog'), opts = $('#chatOpts'), panel = $('#chatPanel'), tog = $('#chatToggle'),
        teaser = $('#chatTeaser'), form = $('#chatForm'), input = $('#chatInput');
  let teaserDone = false, busy = false;

  const vals = { name1: b.contact1_name, phone: b.phone, phone2: b.phone2, email: b.email,
                 address: b.address, hours: b.hours_text, gstin: b.gstin, city: b.city, company: b.legal_name };
  const fill = t => String(t).replace(/\{(\w+)\}/g, (m, k) => vals[k] ?? m);
  const msgHtml = t => esc(fill(t)).replace(/\n/g, '<br>');
  const url = u => u.replace('{form}', L.form).replace('{wa}', L.wa).replace('{tel}', L.tel).replace('{tel2}', L.tel2).replace('{mail}', L.mail).replace('{map}', L.map);
  const linkHtml = ls => !(ls || []).length ? '' : '<div class="acts">' + ls.map(l => { const u = url(l.url), ext = u.startsWith('http'); return `<a href="${esc(u)}"${ext ? ' target="_blank" rel="noopener"' : ''}>${esc(fill(l.text))}</a>`; }).join('') + '</div>';

  const add = (content, me) => { const m = document.createElement('div'); m.className = 'msg' + (me ? ' me' : ''); m.innerHTML = content; log.appendChild(m); log.scrollTop = log.scrollHeight; return m; };
  const reply = f => {
    busy = true;
    const t = add('<span class="typing"><i></i><i></i><i></i></span>');
    setTimeout(() => { t.remove(); add(msgHtml(f.a) + linkHtml(f.links)); busy = false; }, 550);
  };
  const find = text => {
    const s = ' ' + text.toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ') + ' ';
    let best = null, top = 0;
    C.faqs.forEach(f => { const n = f.keywords.filter(k => s.includes(k.toLowerCase())).length; if (n > top) { top = n; best = f; } });
    return best;
  };
  const ask = text => { text = text.trim(); if (!text || busy) return; add(esc(text), true); reply(find(text) || C.fallback); };

  const setOpen = v => {
    panel.hidden = !v; tog.setAttribute('aria-expanded', v); teaser.hidden = true;
    if (v) { if (!log.children.length) add(msgHtml(C.welcome)); input.focus(); }
  };

  txt('#teaserText', C.teaser);
  const showTeaser = () => { if (!teaserDone && panel.hidden) teaser.hidden = false; };
  setTimeout(showTeaser, 3000);
  tog.addEventListener('mouseenter', showTeaser);
  teaser.addEventListener('click', () => { teaserDone = true; setOpen(true); });
  $('#teaserX').addEventListener('click', e => { e.stopPropagation(); teaser.hidden = true; teaserDone = true; });

  tog.addEventListener('click', () => { teaserDone = true; setOpen(panel.hidden); });
  $('#chatClose').addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !panel.hidden) { setOpen(false); tog.focus(); } });

  opts.innerHTML = C.faqs.map((f, i) => f.chip ? `<button data-i="${i}">${esc(f.q)}</button>` : '').join('');
  opts.addEventListener('click', e => {
    const bt = e.target.closest('button'); if (!bt || busy) return;
    const f = C.faqs[bt.dataset.i]; add(esc(f.q), true); reply(f);
  });
  form.addEventListener('submit', e => { e.preventDefault(); ask(input.value); input.value = ''; });
  log.addEventListener('click', e => { if (e.target.matches('a[href^="#"]')) setOpen(false); });
}