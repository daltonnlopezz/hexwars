// WARFORGE site script: phone menu, faction picker, screenshot strip.
// No cookies, no storage, no tracking.
{
  const toggle = document.querySelector('.menu-toggle');
  const menu = document.getElementById('mobile-menu');
  if (toggle && menu) {
    const setOpen = (open) => {
      menu.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    toggle.addEventListener('click', () => setOpen(!menu.classList.contains('open')));
    // Escape closes the menu and puts focus back on the menu button.
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape' || !menu.classList.contains('open')) return;
      setOpen(false);
      toggle.focus();
    });
    // Tabbing past the last menu link closes the menu.
    menu.addEventListener('focusout', (e) => {
      if (e.relatedTarget && !menu.contains(e.relatedTarget) && e.relatedTarget !== toggle) setOpen(false);
    });
    window.addEventListener('resize', () => { if (window.innerWidth > 900) setOpen(false); });
  }

  // Faction picker: each crest is a link to its faction page; with script on,
  // a click shows that faction's panel instead.
  const crests = Array.from(document.querySelectorAll('.crest[data-panel]'));
  const show = (crest) => {
    crests.forEach((c) => {
      const on = c === crest;
      c.setAttribute('aria-selected', String(on));
      c.tabIndex = on ? 0 : -1;
      const panel = document.getElementById(c.dataset.panel);
      if (panel) panel.hidden = !on;
    });
  };
  crests.forEach((crest, i) => {
    crest.setAttribute('role', 'tab');
    crest.addEventListener('click', (e) => { e.preventDefault(); show(crest); });
    crest.addEventListener('keydown', (e) => {
      const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      const next = crests[(i + step + crests.length) % crests.length];
      show(next);
      next.focus();
    });
  });
  if (crests.length) {
    crests[0].parentElement.setAttribute('role', 'tablist');
    show(crests[0]);
  }

  // Screenshot strip buttons
  const strip = document.querySelector('.shots');
  document.querySelectorAll('.shots-nav button').forEach((b) => {
    b.addEventListener('click', () => {
      if (!strip) return;
      const dir = b.dataset.dir === 'prev' ? -1 : 1;
      strip.scrollBy({ left: dir * strip.clientWidth * 0.8, behavior: 'smooth' });
    });
  });
}
