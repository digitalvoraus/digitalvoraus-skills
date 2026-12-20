{
  const hd = document.querySelector('.hd'), bg = document.querySelector('.burger');
  if (bg) bg.addEventListener('click', () => {
    const o = hd.classList.toggle('open');
    bg.setAttribute('aria-expanded', o);
  });
  const els = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach(e => io.observe(e));
  } else els.forEach(e => e.classList.add('in'));
}
