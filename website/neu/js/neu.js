{
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- ChatGPT-Anzeigen-Vorschau ---------- */
  const DEMO = [
    { q: 'Wir suchen ein Hotel in Wien für ein entspanntes Wellness-Wochenende zu zweit. Was empfiehlst du?',
      a: ['Für ein Wellness-Wochenende in Wien lohnt sich ein Hotel mit eigenem Spa-Bereich, ruhiger Lage und gutem Frühstück.', 'Achte auch auf Pakete mit Massage oder Late Check-out am Sonntag.'],
      ad: ['H', 'Ihr Hotel in Wien', 'Wellness-Wochenende inkl. Spa und Frühstück, jetzt direkt buchen'] },
    { q: 'Mein Bad ist 30 Jahre alt. Was kostet eine Badsanierung ungefähr und worauf muss ich achten?',
      a: ['Die Kosten hängen von Größe, Fliesen, Sanitärobjekten und Leitungen ab.', 'Hol dir am besten zwei bis drei Angebote von regionalen Fachbetrieben und frag nach Komplettlösungen aus einer Hand.'],
      ad: ['B', 'Ihr Installateur-Betrieb', 'Badsanierung aus einer Hand, kostenlose Vor-Ort-Beratung'] },
    { q: 'Ich mache mich gerade selbstständig. Brauche ich eine Steuerberatung und wie finde ich eine passende?',
      a: ['Gerade am Anfang hilft eine Steuerberatung bei Rechtsform, Buchhaltung und Fristen.', 'Achte auf Erfahrung mit Gründer:innen in deiner Branche und auf transparente Pauschalen.'],
      ad: ['S', 'Ihre Steuerberatung', 'Gründungspaket: Beratung, Buchhaltung und Jahresabschluss'] },
    { q: 'Welche Laufschuhe eignen sich für Anfänger mit leichtem Übergewicht?',
      a: ['Wichtig sind gute Dämpfung, ein stabiler Mittelfuß und genug Platz im Vorfuß.', 'Eine Laufanalyse im Fachhandel oder ein großzügiges Rückgaberecht im Onlineshop hilft bei der Auswahl.'],
      ad: ['L', 'Ihr Onlineshop', 'Laufschuhe für Einsteiger, 30 Tage kostenlos testen'] }
  ];
  const chat = $('chat'), pick = $('pick');
  let run = 0;
  const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
  async function play(i) {
    if (!chat) return;
    const my = ++run, d = DEMO[i];
    chat.innerHTML = '<div class="top"><span>ChatGPT</span><span>Beispielansicht</span></div>';
    const me = document.createElement('div'); me.className = 'me'; me.textContent = d.q; chat.append(me);
    await wait(500); if (my !== run) return;
    const ai = document.createElement('div'); ai.className = 'ai'; chat.append(ai);
    for (const para of d.a) {
      const p = document.createElement('p'); p.className = 'cur'; ai.append(p);
      for (const w of para.split(' ')) { if (my !== run) return; p.textContent += (p.textContent ? ' ' : '') + w; await wait(45); }
      p.className = '';
    }
    const ad = document.createElement('div'); ad.className = 'spon';
    ad.innerHTML = `<i>${esc(d.ad[0])}</i><div><small>Gesponsert</small><b>${esc(d.ad[1])}</b><span>${esc(d.ad[2])}</span></div>`;
    chat.append(ad); await wait(150); ad.classList.add('show');
  }
  if (pick) {
    pick.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      pick.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
      play(+b.dataset.i);
    });
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { play(0); io.disconnect(); } });
    io.observe(chat);
  }

  /* ---------- Kanal-Check ---------- */
  const Q = [
    { t: 'Was möchten Sie vor allem erreichen?', o: [['Mehr Anfragen oder Buchungen, sofort', { g: 3, a: 1 }], ['Bekannter werden in meiner Region oder Branche', { s: 3, a: 1 }], ['Früh auf neuen Kanälen dabei sein', { a: 3, g: 1 }], ['Wissen, was meine Werbung wirklich bringt', { m: 3, g: 1 }]] },
    { t: 'Wie suchen Ihre Kund:innen nach Angeboten wie Ihrem?', o: [['Sie googeln gezielt danach', { g: 3 }], ['Sie lassen sich inspirieren, z. B. auf Instagram', { s: 3 }], ['Sie fragen ChatGPT oder vergleichen lange', { a: 3, g: 1 }], ['Weiß ich nicht genau', { m: 2, g: 1, s: 1 }]] },
    { t: 'Was trifft auf Ihre Werbung heute zu?', o: [['Wir machen noch keine Online-Werbung', { g: 1, s: 1, a: 1 }], ['Wir haben Kampagnen, sind aber unzufrieden', { g: 2, m: 2 }], ['Wir haben gute Bilder und Videos', { s: 2 }], ['Wir wissen nicht, was die Werbung bringt', { m: 3 }]] }
  ];
  const NAMES = { g: 'Google Ads', s: 'Social Ads', a: 'AI Ads', m: 'Erfolgsmessung' };
  const WHY = {
    g: 'Ihre Kund:innen suchen aktiv. Mit Google Ads stehen Sie genau dann ganz oben.',
    s: 'Ihr Angebot lebt von Bildern und Inspiration. Social Ads machen Menschen auf Sie aufmerksam, bevor sie suchen.',
    a: 'Ihre Kund:innen informieren sich gründlich. Mit AI Ads in ChatGPT sind Sie früh dort, wo diese Fragen gestellt werden.',
    m: 'Bevor mehr Budget fließt, sollte klar sein, was wirkt. Mit sauberer Erfolgsmessung sehen Sie Anfragen und Verkäufe schwarz auf weiß.'
  };
  const box = $('qbox'), bar = $('qbar');
  let step = 0, score = {}, picks = [];
  function render() {
    if (!box) return;
    bar.style.width = (step / Q.length * 100) + '%';
    if (step < Q.length) {
      const q = Q[step];
      box.innerHTML = `<p class="qt">${step + 1}. ${esc(q.t)}</p><div class="opts">${q.o.map((x, i) => `<button type="button" data-i="${i}">${esc(x[0])}</button>`).join('')}</div>` + (step ? '<button class="back" type="button" data-back>Zurück</button>' : '');
      return;
    }
    const tot = Object.values(score).reduce((a, b) => a + b, 0) || 1;
    const rank = Object.keys(NAMES).map(k => [k, score[k] || 0]).sort((a, b) => b[1] - a[1]);
    const top = rank[0][0];
    box.innerHTML = `<div class="res"><p class="eyebrow">Ihr Ergebnis</p><h3>Wir würden mit <em>${NAMES[top]}</em> starten.</h3><p class="muted" style="font:15px/1.7 var(--sys)">${WHY[top]}</p>
      <div class="rk">${rank.map(([k, v]) => `<div><b>${NAMES[k]}</b><span><i style="width:${Math.round(v / rank[0][1] * 100)}%"></i></span><small>${Math.round(v / tot * 100)} %</small></div>`).join('')}</div>
      <a class="btn" href="#erstgespraech" data-res="${top}">Ergebnis im Erstgespräch besprechen →</a><br><button class="back" type="button" data-reset>Check neu starten</button></div>`;
  }
  if (box) {
    box.addEventListener('click', e => {
      const b = e.target.closest('button,a'); if (!b) return;
      if (b.hasAttribute('data-back')) { step--; const p = picks.pop(); for (const k in p) score[k] -= p[k]; return render(); }
      if (b.hasAttribute('data-reset')) { step = 0; score = {}; picks = []; return render(); }
      if (b.dataset.res) {
        const chip = [...document.querySelectorAll('#f-chips button')].find(c => c.textContent === NAMES[b.dataset.res] || (b.dataset.res === 'm' && c.textContent === 'Erfolgsmessung'));
        if (chip) chip.setAttribute('aria-pressed', 'true');
        const msg = $('f-msg'); if (msg && !msg.value) msg.value = 'Kanal-Check: Empfehlung ' + NAMES[b.dataset.res] + '. ' + picks.length + ' Fragen beantwortet.';
        return;
      }
      if (b.dataset.i == null) return;
      const w = Q[step].o[+b.dataset.i][1]; picks.push(w);
      for (const k in w) score[k] = (score[k] || 0) + w[k];
      step++; render();
    });
    render();
  }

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
