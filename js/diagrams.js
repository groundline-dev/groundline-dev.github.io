/* =====================================================================
   Case study diagrams: plays each <figure data-dg> animation once when it
   scrolls into view, and wires its Replay button. Touches nothing outside
   those figures and adds no globals. Without this file the diagrams simply
   show their final frame.
   ===================================================================== */
(() => {
  const figs = [...document.querySelectorAll('#cs-content figure[data-dg]')];
  if (!figs.length) return;

  const restart = svg => {
    svg.classList.remove('play', 'paused');
    svg.getBoundingClientRect(); // reflow so the animations start again
    svg.classList.add('play');
  };

  const io = 'IntersectionObserver' in window
    ? new IntersectionObserver(entries => entries.forEach(e => {
        if (!e.isIntersecting) return;
        e.target.classList.remove('paused');
        io.unobserve(e.target);
      }), { threshold: 0.5 })
    : null;

  figs.forEach(fig => {
    // the card is the play container, so HTML diagrams animate as well as SVG ones
    const svg = fig.querySelector('.dg-card') || fig.querySelector('.dg-svg'), btn = fig.querySelector('.dg-replay');
    if (!svg) return;
    svg.classList.add('play', 'paused'); // hold on the first frame until it's on screen
    if (io) io.observe(svg); else svg.classList.remove('paused');
    if (btn) { btn.hidden = false; btn.addEventListener('click', () => restart(svg)); }
  });
})();
