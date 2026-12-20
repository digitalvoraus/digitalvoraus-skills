/* digital voraus – Variante MD-Stil */
{
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Hero-Slider ---------- */
  const hero = document.querySelector('.hero:not(.sub)');
  if (hero) {
    /* Wie ein Reel: schneller Wechsel, Fortschrittsbalken oben wie bei Stories */
    const slides = [...hero.querySelectorAll('.slide')], dots = [...hero.querySelectorAll('.dots button')];
    let i = 0;
    const go = n => {
      i = (n + slides.length) % slides.length;
      slides.forEach((s, k) => { s.classList.toggle('on', k === i); s.classList.toggle('out', k !== i && s.classList.contains('was')); s.classList.toggle('was', k === i); s.setAttribute('aria-hidden', k !== i); });
      dots.forEach((d, k) => { d.classList.toggle('done', k < i); d.classList.remove('run'); k === i ? d.setAttribute('aria-current', 'true') : d.removeAttribute('aria-current'); });
      setTimeout(() => slides.forEach((s, k) => { if (k !== i) s.classList.remove('out'); }), 500);
      const cur = dots[i]; cur.classList.remove('run'); void cur.offsetWidth; if (!reduce) cur.classList.add('run');
    };
    dots.forEach(d => d.addEventListener('animationend', () => go(i + 1)));
    const pause = on => hero.classList.toggle('paused', on);
    hero.querySelector('.next').onclick = () => go(i + 1);
    hero.querySelector('.prev').onclick = () => go(i - 1);
    dots.forEach((d, k) => d.onclick = () => go(k));
    hero.addEventListener('focusin', () => pause(true)); hero.addEventListener('focusout', () => pause(false));
    document.addEventListener('visibilitychange', () => pause(document.hidden));
    go(0);
  }

  /* ---------- Zähler in der Datengrafik ---------- */
  document.querySelectorAll('.databg .cnt').forEach(t => {
    const to = +t.dataset.to, suf = t.dataset.suf || '';
    if (reduce) return;
    const t0 = performance.now(), d = 2200;
    const step = now => { const p = Math.min(1, (now - t0) / d), v = Math.round(to * (1 - Math.pow(1 - p, 3))); t.textContent = v + suf; if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  });

  /* ---------- Menü ---------- */
  const burger = document.querySelector('.burger'), links = document.querySelector('.links');
  if (burger) {
    burger.onclick = () => { const o = links.classList.toggle('open'); burger.setAttribute('aria-expanded', o); };
    links.addEventListener('click', e => { if (e.target.closest('a')) { links.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); } });
  }
  /* aktiver Menüpunkt */
  const file = location.pathname.split('/').pop() || 'index.html';
  const navA = [...document.querySelectorAll('.links a')];
  navA.forEach(a => { const [p] = a.getAttribute('href').split('#'); if (p === file && file !== 'index.html') a.classList.add('act'); });
  if (file === 'index.html' && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) navA.forEach(a => a.classList.toggle('act', a.getAttribute('href') === 'index.html#' + e.target.id));
    }), { rootMargin: '-45% 0px -50% 0px' });
    ['start', 'leistungen', 'referenzen', 'ueber-uns', 'kontakt'].forEach(id => { const el = $(id); if (el) io.observe(el); });
  }

  /* ---------- Einblenden ---------- */
  const rv = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(el => io.observe(el));
  } else rv.forEach(el => el.classList.add('in'));

  /* ---------- Referenzen-Filter ---------- */
  const filt = document.querySelector('.filter');
  if (filt) filt.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    filt.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
    document.querySelectorAll('.refs figure').forEach(fg => fg.classList.toggle('hide', b.dataset.f !== 'all' && !fg.dataset.t.split(' ').includes(b.dataset.f)));
  });

  /* ---------- Preis-Buttons füllen das Formular vor ---------- */
  document.querySelectorAll('.pr .btn').forEach(a => a.addEventListener('click', () => {
    const name = a.closest('.pr').querySelector('h3').textContent;
    const chip = [...document.querySelectorAll('#f-chips button')].find(c => name.startsWith(c.textContent) || c.textContent.startsWith(name.split(' ')[0]));
    if (chip) chip.setAttribute('aria-pressed', 'true');
    const m = $('f-msg'); if (m && !m.value) m.value = 'Ich interessiere mich für: ' + name + '.';
  }));


  /* ---------- Rückruf-Formular ---------- */
  const f = $('rf');
  if (f) {
    $('f-chips').addEventListener('click', e => {
      const b = e.target.closest('button'); if (b) b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true');
    });
    f.addEventListener('submit', e => {
      e.preventDefault();
      const n = $('f-name'), k = $('f-kontakt');
      let ok = true;
      for (const x of [n, k]) { const bad = !x.value.trim(); x.classList.toggle('err', bad); if (bad) ok = false; }
      if (!ok) { (n.value.trim() ? k : n).focus(); return; }
      const ints = [...f.querySelectorAll('#f-chips [aria-pressed=true]')].map(b => b.textContent).join(', ');
      const body = `Name: ${n.value}\nKontakt: ${k.value}\nFirma: ${$('f-firma').value}\nInteresse: ${ints}\n\n${$('f-msg').value}`;
      const href = 'mailto:kontakt@digitalvoraus.com?subject=' + encodeURIComponent('Rückruf: Erstgespräch') + '&body=' + encodeURIComponent(body);
      const okBox = $('f-ok'), sb = f.querySelector('button[type=submit]');
      const first = esc(n.value.trim().split(' ')[0]);
      const done = html => { okBox.style.display = 'block'; okBox.innerHTML = html; };
      const fd = new FormData();
      fd.append('name', n.value); fd.append('kontakt', k.value); fd.append('firma', $('f-firma').value);
      fd.append('interesse', ints); fd.append('nachricht', $('f-msg').value); fd.append('website', $('f-web').value);
      fd.append('seite', location.pathname.split('/').pop() || 'index.html');
      sb.disabled = true; sb.style.opacity = .6;
      fetch('anfrage.php', { method: 'POST', body: fd, headers: { Accept: 'application/json' } })
        .then(r => r.ok ? r.json() : Promise.reject())
        .then(j => {
          if (!j.ok) throw 0;
          done(`<b>Danke, ${first}!</b> Ihre Anfrage ist bei uns angekommen. Sonja oder Andreas melden sich persönlich bei Ihnen.`);
          f.reset(); f.querySelectorAll('#f-chips button').forEach(b => b.setAttribute('aria-pressed', 'false'));
        })
        .catch(() => {
          done(`<b>Danke, ${first}!</b> Ihr E-Mail-Programm öffnet sich mit der fertigen Anfrage. Falls nicht, schreiben Sie an kontakt@digitalvoraus.com oder rufen Sie an: +43 699 126 021 84.`);
          try { location.href = href; } catch (_) {}
        })
        .finally(() => { sb.disabled = false; sb.style.opacity = ''; });
    });
  }
}

/* ---------- Rechenbeispiel ---------- */
{
  const g = id => document.getElementById(id);
  if (g('c-b')) {
    const eur = (v, d = 0) => v.toLocaleString('de-AT', { minimumFractionDigits: d, maximumFractionDigits: d }) + ' €';
    const run = () => {
      const b = +g('c-b').value, k = +g('c-k').value, q = +g('c-q').value / 100, a = +g('c-a').value / 10, w = +g('c-w').value;
      g('o-b').value = eur(b); g('o-k').value = eur(k, 2); g('o-q').value = g('c-q').value.replace('.', ','); g('o-a').value = g('c-a').value; g('o-w').value = eur(w);
      const kl = Math.round(b / k), an = Math.round(kl * q), au = Math.round(an * a), um = au * w;
      g('r-klicks').textContent = kl.toLocaleString('de-AT'); g('r-anfr').textContent = an.toLocaleString('de-AT'); g('r-auf').textContent = au.toLocaleString('de-AT');
      g('r-cpa').textContent = an ? eur(b / an) : '–'; g('r-ums').textContent = eur(um);
      g('r-roi').textContent = (um / b).toLocaleString('de-AT', { maximumFractionDigits: 1 }) + ' € Umsatz pro 1 € Werbung';
    };
    document.querySelectorAll('.calc input').forEach(i => i.addEventListener('input', run)); run();
  }
  /* Zahlen im Bericht hochzählen */
  const rep = document.querySelector('.rep');
  if (rep) {
    const red = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const fmt = (v, d) => v.toLocaleString('de-AT', { minimumFractionDigits: d, maximumFractionDigits: d });
    const go = () => rep.querySelectorAll('.cu').forEach(el => {
      const to = +el.dataset.to, suf = el.dataset.suf, d = to % 1 ? 2 : 0;
      if (red) { el.textContent = fmt(to, d) + suf; return; }
      const t0 = performance.now();
      const st = n => { const p = Math.min(1, (n - t0) / 1800); el.textContent = fmt(to * (1 - Math.pow(1 - p, 3)), d) + suf; if (p < 1) requestAnimationFrame(st); };
      requestAnimationFrame(st);
    });
    rep.querySelectorAll('.cu').forEach(el => { const to = +el.dataset.to; el.textContent = fmt(to, to % 1 ? 2 : 0) + el.dataset.suf; });
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver(e => { if (e[0].isIntersecting) { go(); io.disconnect(); } }, { threshold: .3 }); io.observe(rep); } 
  }
}

/* ---------- ChatGPT-Anzeige: Frage tippen, Antwort schreiben, Anzeige einblenden ---------- */
{
  const red = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.m-c').forEach(box => {
    if (red || !('IntersectionObserver' in window)) return;
    const q = box.querySelector('.q'), a = box.querySelector('.a'), ad = box.querySelector('.spons'), again = box.querySelector('.replay');
    const Q = q.textContent, A = a.textContent;
    box.style.minHeight = box.offsetHeight + 'px';
    const wait = ms => new Promise(r => setTimeout(r, ms));
    let run = 0;
    const play = async () => {
      const id = ++run; again.hidden = true;
      box.classList.add('play'); q.textContent = ''; a.textContent = ''; ad.classList.remove('show');
      await wait(400);
      q.classList.add('typing');
      for (const ch of Q) { if (id !== run) return; q.textContent += ch; await wait(38); }
      q.classList.remove('typing'); await wait(350);
      box.classList.add('thinking'); await wait(1100); box.classList.remove('thinking');
      a.classList.add('typing');
      for (const w of A.split(' ')) { if (id !== run) return; a.textContent += (a.textContent ? ' ' : '') + w; await wait(70); }
      a.classList.remove('typing'); await wait(500);
      ad.classList.add('show'); await wait(900); again.hidden = false;
    };
    again.addEventListener('click', play);
    const io = new IntersectionObserver(e => { if (e[0].isIntersecting) { play(); io.disconnect(); } }, { threshold: .5 });
    io.observe(box);
  });
}
