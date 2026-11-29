(function () {
  'use strict';
  function reveal(hash, scroll) {
    if (!hash || hash === '#') return;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target) return;
    let changed = false;
    for (let node = target; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS' && !node.open) { node.open = true; changed = true; }
    }
    if (changed && scroll) target.scrollIntoView({block:'start'});
  }
  document.addEventListener('click', event => {
    const anchor = event.target.closest?.('a[href^="#"]');
    if (anchor) reveal(anchor.getAttribute('href'), false);
  });
  window.addEventListener('hashchange', () => reveal(location.hash, true));
  reveal(location.hash, true);
})();
