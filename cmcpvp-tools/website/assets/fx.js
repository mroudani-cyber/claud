/* The menu steps aside while you scroll down and comes back when you scroll up; plus the back-to-top button. */
(() => { let y = scrollY; addEventListener('scroll', () => { const n = scrollY; if (Math.abs(n - y) < 12) return; document.documentElement.classList.toggle('down', n > y && n > 160); y = n; }, { passive: true }); })();
(() => {
  const top = document.getElementById('totop'), ring = document.getElementById('toring'); if (!top || !ring) return;
  const L = 2 * Math.PI * 20; ring.style.strokeDasharray = L;
  const upd = () => { const h = document.documentElement.scrollHeight - innerHeight, p = h > 0 ? scrollY / h : 0; ring.style.strokeDashoffset = L * (1 - p); top.classList.toggle('show', scrollY > innerHeight * 2 && !(document.documentElement.classList.contains('home') && document.querySelector('.after').getBoundingClientRect().top > 0)); };
  addEventListener('scroll', upd, { passive: true }); upd();
  top.addEventListener('click', () => window.lenis ? lenis.scrollTo(0) : scrollTo({ top: 0, behavior: 'smooth' }));
})();
