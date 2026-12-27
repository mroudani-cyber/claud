// The Matrex Client ads. Once per visit: the pop-up after 14 seconds, the corner card a little after it is closed.
(() => {
  const pop = document.getElementById('adModal'), card = document.getElementById('adCard'), S = sessionStorage;
  const quiet = () => ['client', 'apply', 'login'].includes(APP.view()) || document.querySelector('dialog[open], .sheet.on, .sheet.open');   // never over a form or the client's own page
  const later = (fn, ms) => setTimeout(() => quiet() || document.hidden ? later(fn, 5000) : fn(), ms);
  const corner = ms => { if (!S.getItem('cm_adc')) later(() => card.hidden = false, ms); };
  const gone = () => { S.setItem('cm_adc', '1'); card.hidden = true; };
  card.addEventListener('click', e => { if (e.target.closest('a, button')) gone(); });
  addEventListener('hashchange', () => { if (location.hash === '#client') gone(); });
  pop.addEventListener('click', e => { if (e.target === pop || e.target.closest('[data-close]')) pop.close(); });
  pop.addEventListener('close', () => { window.lenis && lenis.start(); corner(9000); });
  if (S.getItem('cm_ad')) corner(6000);
  else later(() => { S.setItem('cm_ad', '1'); window.lenis && lenis.stop(); pop.showModal(); }, 14000);
})();
