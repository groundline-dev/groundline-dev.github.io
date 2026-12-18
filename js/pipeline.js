/* =====================================================================
   Research pipeline visuals (prototype). Shows where the reader is in
   the omission evaluator while they read its step text (5.3):
   - a step strip pinned under the header (concept B);
   - a "follow one fact" card in the right margin on wide screens, or a
     line under the strip on narrower ones (concept C).
   Buttons above the strip turn each one on or off and show Composo's
   matching steps. The page scrolls normally; an IntersectionObserver on
   the step headings sets the active step. Without this file the section
   reads as plain text. Adds no globals.
   ===================================================================== */
(() => {
  const STEPS = [
    // id of the step heading, label, model call or plain code, Composo's step
    { id: 'extract',  label: 'Extract', model: true,  composo: 'Extract' },
    { id: 'rank',     label: 'Rank',    model: true,  composo: 'Audit' },
    { id: 'check',    label: 'Check',   model: true,  composo: 'Check' },
    { id: 'refute',   label: 'Refute',  model: true,  composo: 'Refute' },
    { id: 'score',    label: 'Score',   model: false, composo: 'Score' },
    { id: 'flagging', label: 'Flag',    model: false, composo: null },
  ];
  // The fact the card follows (Figures 8 and 13), one tag per step reached.
  const FACT = {
    title: 'Allergic to penicillin',
    quote: '“Penicillin. I broke out in a rash last time.”',
    tags: [
      { cls: 'pl-tag',             text: 'Extracted' },
      { cls: 'pl-tag pl-sev',      text: 'Critical' },
      { cls: 'pl-tag pl-mis', ic: 'mis', text: 'Absent · 95' },
      { cls: 'pl-tag pl-mis', ic: 'mis', text: 'Not cleared', note: 'no quote found' },
      { cls: 'pl-tag',             text: 'Top missing · 0.95' },
      { cls: 'pl-tag pl-flag',     text: 'Flagged', note: '0.95 ≥ 0.90' },
    ],
  };
  // What Composo does at the same step, from the case study text.
  const COMPOSO_NOTE = [
    'Composo asks for short, atomic facts.',
    'Composo also audits the list here, and can drop facts.',
    'Composo’s Check returns no quote or confidence.',
    'Composo re-checks absent facts only, and can move them to partial.',
    'Composo scores a weighted share of the missing facts.',
    'Composo has no flag step.',
  ];

  const heads = STEPS.map(s => document.getElementById(s.id));
  if (heads.some(h => !h)) return;

  const ICON = {
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    mis: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5" stroke-dasharray="3 2.6"/><path d="M12 7.5v5.5M12 16.4v.1"/></svg>',
  };
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

  /* ---------- the zone: from the step text's h4 to the next section heading ---------- */
  let start = heads[0];
  for (let e = heads[0].previousElementSibling; e; e = e.previousElementSibling) {
    if (e.tagName === 'H4') { start = e; break; }
    if (/^H[1-3]$/.test(e.tagName)) break;
  }
  let end = heads[heads.length - 1].nextElementSibling;
  while (end && !/^H[1-4]$/.test(end.tagName)) end = end.nextElementSibling;
  const zone = el('div', 'pl-zone');
  if (start.tagName === 'H4') start.after(zone); else start.before(zone);
  for (let n = zone.nextSibling; n && n !== end;) { const next = n.nextSibling; zone.append(n); n = next; }

  /* ---------- controls ---------- */
  const SETTINGS = ['strip', 'fact', 'composo'];
  const NAMES = { strip: 'Step strip', fact: 'Fact card', composo: 'Compare with Composo' };
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('gl-pipeline')) || {}; } catch (e) { /* private mode */ }
  const state = { strip: saved.strip !== false, fact: saved.fact !== false, composo: saved.composo === true };
  const controls = el('div', 'pl-controls');
  controls.setAttribute('role', 'group');
  controls.setAttribute('aria-label', 'Pipeline visuals');
  controls.innerHTML = '<span class="pl-key" aria-hidden="true"><i class="m"></i>Model call<i class="c"></i>Plain code</span>';
  SETTINGS.forEach(k => {
    const b = el('button', 'pl-sw', `<span class="pl-sw-track" aria-hidden="true"></span>${NAMES[k]}`);
    b.type = 'button'; b.dataset.pl = k;
    b.addEventListener('click', () => { state[k] = !state[k]; apply(); });
    controls.append(b);
  });

  /* ---------- the strip (B) ---------- */
  const dock = el('div', 'pl-dock');
  const nav = el('nav', 'pl-strip');
  nav.setAttribute('aria-label', 'Omission evaluator steps');
  const ol = el('ol');
  const items = STEPS.map((s, i) => {
    const li = el('li');
    li.dataset.kind = s.model ? 'model' : 'code';
    li.innerHTML = `<a href="#${s.id}"><span class="pl-n">${i + 1}</span>${ICON.check}<span class="pl-l">${s.label}</span>` +
      `<span class="pl-sr"> (${s.model ? 'model call' : 'plain code'})</span></a>` +
      `<span class="pl-cmp">${s.composo ?? '—'}<span class="pl-sr">${s.composo ? ' at Composo' : ' (Composo has no flag step)'}</span></span>`;
    ol.append(li);
    return li;
  });
  const lane = el('span', 'pl-lane', 'Composo');
  lane.setAttribute('aria-hidden', 'true');
  nav.append(ol, lane);

  /* ---------- the fact card (C) ---------- */
  const fact = el('aside', 'pl-fact');
  fact.setAttribute('aria-label', 'One fact through the pipeline');
  fact.innerHTML = `<p class="pl-fact-k">Following one fact</p><p class="pl-fact-t">${FACT.title}</p>` +
    `<p class="pl-fact-q">${FACT.quote}</p><p class="pl-fact-step"></p><ul class="pl-tags"></ul><p class="pl-cmp-note"></p>`;
  const tagList = fact.querySelector('.pl-tags');
  FACT.tags.forEach(t => {
    const li = el('li', t.cls, `${t.ic ? ICON[t.ic] : ''}<span>${t.text}</span>${t.note ? `<small>${t.note}</small>` : ''}`);
    tagList.append(li);
  });

  dock.append(nav, fact);
  zone.prepend(controls, dock);
  // step headings land just below the dock when a step is clicked
  new ResizeObserver(() => zone.style.setProperty('--pl-dock-h', dock.offsetHeight + 'px')).observe(dock);

  /* ---------- state ---------- */
  function apply() {
    SETTINGS.forEach(k => {
      zone.dataset[k] = state[k] ? 'on' : 'off';
      controls.querySelector(`[data-pl="${k}"]`).setAttribute('aria-pressed', state[k]);
    });
    try { localStorage.setItem('gl-pipeline', JSON.stringify(state)); } catch (e) { /* private mode */ }
    observe();
  }

  let current = -2;
  function setStep(i) {
    if (i === current) return;
    current = i;
    items.forEach((li, n) => {
      li.dataset.state = n < i ? 'done' : n === i ? 'current' : 'todo';
      const a = li.firstElementChild;
      if (n === i) a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current');
    });
    zone.dataset.step = i;
    [...tagList.children].forEach((t, n) => t.classList.toggle('on', n <= i));
    fact.querySelector('.pl-fact-step').textContent = i < 0 ? 'Starts at Extract' : `After ${STEPS[i].label} · step ${i + 1} of ${STEPS.length}`;
    fact.querySelector('.pl-cmp-note').textContent = i < 0 ? '' : COMPOSO_NOTE[i];
  }

  /* ---------- scroll tracking ----------
     The active step is the last heading above a reading line about a third
     of the way down the screen. An IntersectionObserver tells us when the
     step text is on screen; only then does a passive scroll listener check
     the six headings, at most once a frame. (Observing the headings alone
     misses jumps, when a heading goes straight from below the screen to
     above the line.) The page scrolls normally throughout. */
  const hh = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hh')) || 69;
  const readLine = () => Math.max(hh() + dock.offsetHeight + 40, innerHeight * 0.33);
  function update() {
    const y = readLine();
    let a = -1;
    heads.forEach((h, n) => { if (h.getBoundingClientRect().top <= y) a = n; });
    setStep(a);
  }
  let frame = 0;
  const onScroll = () => { if (!frame) frame = requestAnimationFrame(() => { frame = 0; update(); }); };
  let nearIO, cardIO;
  function observe() {
    nearIO && nearIO.disconnect(); cardIO && cardIO.disconnect();
    nearIO = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) addEventListener('scroll', onScroll, { passive: true });
      else removeEventListener('scroll', onScroll);
      update();
    });
    nearIO.observe(zone);
    // the card in the margin shows only while the step text fills the reading area
    cardIO = new IntersectionObserver(([e]) => zone.classList.toggle('inview', e.isIntersecting),
      { rootMargin: `-${Math.round(readLine())}px 0px -${Math.round(innerHeight * 0.4)}px 0px` });
    cardIO.observe(zone);
    update();
  }
  let rt;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(observe, 150); });

  if (!('IntersectionObserver' in window)) { zone.dataset.strip = zone.dataset.fact = 'off'; controls.remove(); return; }
  apply();
})();
