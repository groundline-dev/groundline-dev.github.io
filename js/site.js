/* =====================================================================
   Groundline site behaviour. No build step, no dependencies.

   Settings live on <body> in index.html:
     data-line     "drop"  : the logo's line drops down the outline as you read
                   "static": the line stays under the logo; the outline has a plain grey track
     data-dot      "gradient" | "accent"   colour of the outline's active dot
     data-handoff  "burrow" | "slide" | "scroll" | "off"
                   how the header logo hands over to the sidebar logo (desktop)
     data-align    "center" | "left"       case study column position

   What it reads from the page:
     [data-lockup]          gets the logo SVG from <template id="gl-lockup">
     [data-section]         a page section; the nav tab with the same data-nav is underlined while it's on screen
     .nav a[data-nav]       a header tab
     #case-study            the case study section; the sidebar shows while it's on screen
     #cs-content h2, h3     become the sidebar outline (ids are added if missing)
   ===================================================================== */
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const body = document.body;
  const cfg = k => body.dataset[k];
  const VIOLET = [124, 92, 255], CYAN = [60, 200, 255];
  const reduce = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
  const isWide = () => matchMedia('(min-width:1100px)').matches;

  /* ---------- logo lockups (unique gradient ids per copy) ---------- */
  const LOCKUP = $('#gl-lockup').innerHTML;
  let gid = 0;
  $$('[data-lockup]').forEach(el => { gid++; el.insertAdjacentHTML('afterbegin', LOCKUP.replace(/__/g, '_' + gid)); });

  /* ---------- status icons: <span class="badge" data-ic="covered|partial|missing"> ---------- */
  const IC = {
    covered: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    partial: '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor"/>',
    missing: '<circle cx="12" cy="12" r="8.5" stroke-dasharray="3 2.6"/><path d="M12 7.5v5.5M12 16.4v.1"/>'
  };
  $$('[data-ic]').forEach(el => el.insertAdjacentHTML('afterbegin',
    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[el.dataset.ic] || ''}</svg>`));

  /* ---------- outline built from the case study headings ---------- */
  const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const heads = $$('#cs-content h2, #cs-content h3');
  const secOf = [];
  let toc = '', sec = -1, sub = '';
  const esc = t => t.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const close = () => { if (sec >= 0) toc += (sub ? `<ol>${sub}</ol>` : '') + '</li>'; sub = ''; };
  heads.forEach(h => {
    if (!h.id) h.id = slug(h.textContent) || 'section-' + (secOf.length + 1);
    const a = `<a href="#${h.id}"><span class="dot"></span>${esc(h.textContent.trim())}</a>`;
    if (h.tagName === 'H2') { close(); sec++; toc += `<li>${a}`; }
    else { if (sec < 0) { sec = 0; toc += '<li>'; } sub += `<li>${a}</li>`; }
    secOf.push(Math.max(sec, 0));
  });
  close();
  $('#toc').innerHTML = toc;

  /* mobile drawer gets a copy of the header tabs */
  $('.sb-nav').innerHTML = $$('.nav a').map(a => `<a href="${a.getAttribute('href')}"${a.target ? ` target="${a.target}" rel="noopener"` : ''}>${esc(a.textContent.trim())}</a>`).join('');

  /* ---------- elements ---------- */
  const links = $$('.toc a'), dots = links.map(a => a.querySelector('.dot'));
  const sb = $('#sb'), sbin = $('#sbin'), track = $('#track'), fill = $('#fill');
  const sl = $('#sblogo'), ul = $('#sblogo .ulr'), brand = $('#brand');
  const cs = $('#case-study'), prog = $('#prog');
  const navind = $('#navind'), navEl = $('.nav');
  const lp = $('#loopp'), lg = $('#loopg'), bul = $('#brand .ulr');
  const OFF = 110;
  let tops = [], dy = [], x0 = 0, y0 = 0, cur = 0, target = 0, lastActive = -2, lastNav = '', raf = 0, csTop = 0, csH = 0;
  const topOf = el => el.getBoundingClientRect().top + scrollY;
  const mix = p => `rgb(${VIOLET.map((v, i) => Math.round(v + (CYAN[i] - v) * p)).join(',')})`;
  const clamp = v => Math.min(1, Math.max(0, v)), ease = v => v < .5 ? 2 * v * v : 1 - ((-2 * v + 2) ** 2) / 2;

  /* ---------- geometry of the outline and its line ---------- */
  function measure() {
    tops = heads.map(topOf);
    csTop = topOf(cs); csH = cs.offsetHeight;
    if (!dots.length) return;
    const b = sbin.getBoundingClientRect(), u = ul.getBoundingClientRect();
    x0 = u.left - b.left; y0 = u.top - b.top; const t = u.height;
    dy = dots.map(d => { const r = d.getBoundingClientRect(); return r.top + r.height / 2 - b.top; });
    const last = dy[dy.length - 1], len = Math.max(1, last - y0);
    if (cfg('line') === 'static') {
      Object.assign(track.style, { left: (x0 + t / 2 - 1) + 'px', width: '2px', top: (dy[0] - 16) + 'px', height: (last - dy[0] + 16) + 'px' });
    } else {
      Object.assign(track.style, { left: x0 + 'px', width: t + 'px', top: y0 + 'px', height: len + 'px' });
      Object.assign(fill.style, { left: x0 + 'px', width: t + 'px', top: y0 + 'px', backgroundSize: `100% ${len}px` });
    }
    links.forEach((a, i) => { dots[i].style.left = (x0 + t / 2 - 9 - (a.getBoundingClientRect().left - b.left)) + 'px'; });
    dots.forEach((d, i) => d.style.setProperty('--c', cfg('dot') === 'accent' ? 'var(--accent)' : mix(clamp((dy[i] - y0) / len))));
  }

  /* ---------- nav underline ---------- */
  function placeInd(a) {
    if (!a || !a.offsetParent) { navind.style.width = '0'; return; }
    const n = navEl.getBoundingClientRect(), r = a.getBoundingClientRect();
    navind.style.width = r.width + 'px';
    navind.style.transform = `translateX(${r.left - n.left}px)`;
  }

  /* ---------- every scroll ---------- */
  function tick(jump) {
    const y = scrollY + OFF, h = innerHeight, wide = isWide();
    let i = -1;
    for (let n = 0; n < tops.length; n++) if (tops[n] <= y) i = n;
    let f = 0;
    if (i >= 0) { const end = i < tops.length - 1 ? tops[i + 1] : csTop + csH - h * .5; f = clamp((y - tops[i]) / Math.max(1, end - tops[i])); }
    target = i < 0 || !dy.length ? 0 : (dy[i] - y0) + (i < dy.length - 1 ? f * (dy[i + 1] - dy[i]) : 0);

    if (i !== lastActive) {
      lastActive = i;
      const s = i >= 0 ? secOf[i] : -1;
      $$('.toc>li').forEach((li, n) => { const ol = li.querySelector('ol'); if (ol) li.style.setProperty('--mh', ol.scrollHeight + 'px'); li.classList.toggle('open', n === s); });
      links.forEach((a, n) => { a.classList.toggle('on', n === i); dots[n].className = 'dot' + (n === i ? ' on' : n < i ? ' past' : ''); });
      const a = links[i];
      if (a) { const r = a.getBoundingClientRect(), q = sb.getBoundingClientRect(); if (r.top < q.top + 120 || r.bottom > q.bottom - 40) sb.scrollTo({ top: a.offsetTop - sb.clientHeight / 2, behavior: 'smooth' }); }
    }

    const inCs = csTop - scrollY < h * .55 && csTop + csH - scrollY > h * .45;
    sb.classList.toggle('show', wide && inCs);
    logoMove(wide && inCs, h * .55 - (csTop - scrollY), (csTop + csH - scrollY) - h * .45, wide);

    const pr = clamp((y - (tops[0] ?? csTop)) / Math.max(1, csH - h * .6));
    prog.style.width = (y < (tops[0] ?? csTop) ? 0 : pr * 100) + '%';
    loopLine(y, pr);

    let on = '';
    $$('[data-section]').forEach(s => { if (s.getBoundingClientRect().top < h * .55) on = s.dataset.section; });
    if (on !== lastNav) {
      lastNav = on; let act = null;
      $$('.nav a[data-nav]').forEach(a => { const m = a.dataset.nav === on; a.classList.toggle('on', m); m ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current'); if (m) act = a; });
      placeInd(act);
    }

    if (jump || reduce()) cur = target;
    if (!raf) raf = requestAnimationFrame(step);
  }
  function step() {
    raf = 0; cur += (target - cur) * .18; if (Math.abs(target - cur) < .4) cur = target;
    fill.style.height = Math.max(0, cur) + 'px';
    if (cur !== target) raf = requestAnimationFrame(step);
  }

  /* ---------- mobile: the header logo's line loops into the progress line ---------- */
  function loopLine(y, pr) {
    if (cfg('line') === 'static' || isWide() || !lp) return;
    const u = bul.getBoundingClientRect(), t = u.height, xU = u.left + t / 2, yU = u.top + t / 2, W = document.documentElement.clientWidth;
    const hh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hh')) || 69, yP = hh + t / 2, e = t / 2, r = Math.min(10, (yP - yU) / 2);
    lp.setAttribute('d', `M${xU} ${yU}H${e + r}Q${e} ${yU} ${e} ${yU + r}V${yP - r}Q${e} ${yP} ${e + r} ${yP}H${W - e}`);
    lp.setAttribute('stroke-width', t); lg.setAttribute('x2', W);
    const total = lp.getTotalLength(), corner = total - (W - 2 * e - r);
    const start = tops[0] ?? csTop;
    const intro = clamp((y - start) / 240); // the loop draws over the first 240px of the case study
    const reveal = y < start ? 0 : intro * corner + pr * (total - corner);
    if (y > csTop + csH) { // past the case study: the line breaks off at the logo and erases itself
      lp.style.visibility = 'visible'; lp.setAttribute('stroke-dasharray', `${total} ${total + 40}`); lp.style.strokeDashoffset = -(total + t + 4);
    } else {
      lp.style.visibility = reveal > .5 ? 'visible' : 'hidden'; lp.style.strokeDashoffset = 0; lp.setAttribute('stroke-dasharray', `${reveal} ${total + 20}`);
    }
  }

  /* ---------- logo handoff from the header to the sidebar (desktop) ---------- */
  let anims = [], lmPrev = null, sx = 0, sy = 0;
  const cancelAll = () => { anims.forEach(a => a.cancel()); anims = []; };
  const anim = (el, kf, o) => { const a = el.animate(kf, o); anims.push(a); return a; };
  function resetLogo() { cancelAll(); lmPrev = null; sx = sy = 0; brand.style.transform = ''; brand.style.opacity = ''; sl.style.opacity = ''; brand.style.transition = cfg('handoff') === 'off' ? '' : 'none'; }
  function delta() {
    const br = brand.getBoundingClientRect(), sr = sl.getBoundingClientRect(), sbr = sb.getBoundingClientRect();
    return { dx: sr.left - sbr.left - (br.left - sx), dy: sr.top - (br.top - sy) };
  }
  function slide(show) {
    const from = getComputedStyle(brand).transform; cancelAll();
    const { dx, dy } = delta(), A = 'translate(0px,0px)', B = `translate(${dx}px,0px)`, C = `translate(${dx}px,${dy}px)`;
    brand.style.opacity = 1; sl.style.opacity = 0;
    if (show) {
      const a = anim(brand, [{ transform: from === 'none' ? A : from, easing: 'cubic-bezier(.2,.7,.2,1)' }, { transform: B, offset: .5, easing: 'cubic-bezier(.6,0,.25,1)' }, { transform: C }], { duration: 1000, fill: 'forwards' });
      a.onfinish = () => { sl.style.opacity = 1; brand.style.opacity = 0; a.cancel(); };
    } else {
      const a = anim(brand, [{ transform: from === 'none' ? C : from, easing: 'cubic-bezier(.6,0,.25,1)' }, { transform: B, offset: .45, easing: 'cubic-bezier(.2,.7,.2,1)' }, { transform: A }], { duration: 900, fill: 'forwards' });
      a.onfinish = () => a.cancel();
    }
  }
  function burrow(show) {
    cancelAll();
    const bG = brand.querySelector('.lkb'), bU = brand.querySelector('.ulr'), sG = sl.querySelector('.lkb'), sU = sl.querySelector('.ulr');
    const down = [{ transform: 'translateY(0px)' }, { transform: 'translateY(120px)' }], up = [{ transform: 'translateY(120px)' }, { transform: 'translateY(0px)' }];
    brand.style.opacity = 1; sl.style.opacity = 1;
    const [oG, oU, iG, iU] = show ? [bG, bU, sG, sU] : [sG, sU, bG, bU];
    anim(oG, down, { duration: 360, easing: 'cubic-bezier(.5,0,.9,.5)', fill: 'forwards' });
    anim(oU, [{ opacity: 1 }, { opacity: 0 }], { duration: 220, delay: 360, fill: 'forwards' });
    anim(iU, [{ opacity: 0 }, { opacity: 1 }], { duration: 220, delay: show ? 380 : 300, fill: 'both' });
    const r = anim(iG, up, { duration: 520, delay: show ? 620 : 520, easing: 'cubic-bezier(.2,1.3,.4,1)', fill: 'both' });
    r.onfinish = () => { (show ? brand : sl).style.opacity = 0; cancelAll(); };
  }
  function logoMove(show, dTop, dBot, wide) {
    const m = reduce() ? 'off' : cfg('handoff') || 'off';
    if (m === 'off' || !wide) { brand.classList.toggle('gone', show); if (m !== 'off' && lmPrev !== null) resetLogo(); return; }
    brand.classList.remove('gone');
    if (m === 'scroll') { // x leads, y follows, so the logo travels on a curve tied to the scroll
      const q = clamp(Math.min(dTop, dBot) / 320), { dx, dy } = delta();
      sx = dx * ease(clamp(q / .6)); sy = dy * ease(clamp((q - .35) / .65));
      brand.style.transform = `translate(${sx}px,${sy}px)`;
      const done = q >= 1; brand.style.opacity = done ? 0 : 1; sl.style.opacity = done ? 1 : 0; lmPrev = show; return;
    }
    if (lmPrev === null) { brand.style.opacity = show ? 0 : 1; sl.style.opacity = show ? 1 : 0; }
    else if (show !== lmPrev) (m === 'slide' ? slide : burrow)(show);
    lmPrev = show;
  }

  /* ---------- drawer (outline on narrow screens) ---------- */
  function setDrawer(o) { body.classList.toggle('drawer', o); $('#obtn').setAttribute('aria-expanded', o); if (o) { measure(); tick(true); } }
  $('#obtn').addEventListener('click', () => setDrawer(true));
  $('#sbx').addEventListener('click', () => setDrawer(false));
  $('#scrim').addEventListener('click', () => setDrawer(false));
  sb.addEventListener('click', e => { if (e.target.closest('a') && !isWide()) setDrawer(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') setDrawer(false); });

  /* ---------- light/dark toggle (#themebtn) ----------
     No saved choice: follow the system setting. A click picks the other theme;
     if that matches the system setting the saved choice is cleared instead. */
  const root = document.documentElement, sysDark = matchMedia('(prefers-color-scheme:dark)');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : sysDark.matches;
  const themeBtn = $('#themebtn');
  const labelTheme = () => themeBtn && themeBtn.setAttribute('aria-label', isDark() ? 'Switch to light mode' : 'Switch to dark mode');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const next = isDark() ? 'light' : 'dark';
    try {
      if ((next === 'dark') === sysDark.matches) { delete root.dataset.theme; localStorage.removeItem('gl-theme'); }
      else { root.dataset.theme = next; localStorage.setItem('gl-theme', next); }
    } catch (e) { root.dataset.theme = next; }
    labelTheme();
  });
  sysDark.addEventListener('change', labelTheme);
  labelTheme();

  /* ---------- logos return to the top of the page ---------- */
  $$('[data-totop]').forEach(a => a.addEventListener('click', e => {
    e.preventDefault(); setDrawer(false);
    scrollTo({ top: 0, behavior: reduce() ? 'auto' : 'smooth' });
    history.replaceState(null, '', location.pathname + location.search);
  }));

  /* ---------- wiring ---------- */
  addEventListener('scroll', () => tick(), { passive: true });
  const ro = new ResizeObserver(() => { measure(); lastNav = ''; tick(); });
  ro.observe(document.body); ro.observe(sbin);
  matchMedia('(min-width:1100px)').addEventListener('change', () => { setDrawer(false); resetLogo(); measure(); tick(true); });
  resetLogo(); measure(); tick(true);
  document.fonts && document.fonts.ready.then(() => { measure(); lastNav = ''; tick(true); });
})();
