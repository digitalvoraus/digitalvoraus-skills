#!/usr/bin/env python3
"""Baut die statische digital-voraus-Website.  Aufruf:  python3 build.py
Header, Footer und wiederkehrende Bausteine stehen hier einmal; jede Seite ist eine Funktion."""
from pathlib import Path

ROOT = Path(__file__).parent
MAIL = "kontakt@digitalvoraus.com"
TEL = "+43 699 126 021 84"
TEL_HREF = "tel:004369912602184"

AR = '<svg class="ar" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 12 12 2M4 2h8v8"/></svg>'
AR_THIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M3 21 21 3M8 3h13v13"/></svg>'
RARR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M3 12h18M15 6l6 6-6 6"/></svg>'
DOWN = '<svg class="ar" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M7 1v12M2 8l5 5 5-5"/></svg>'

NAV = [("index.html", "Home"), ("ai-ads.html", "AI Ads"), ("google-ads.html", "Google Ads"),
       ("social-ads.html", "Social Ads"), ("ueber-uns.html", "Über uns")]


def ic(name):
    p = {
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
        "spark": '<path d="M10 3c.6 3.6 2.4 5.4 6 6-3.6.6-5.4 2.4-6 6-.6-3.6-2.4-5.4-6-6 3.6-.6 5.4-2.4 6-6zM18 2v4M16 4h4"/><circle cx="18" cy="18" r="1.5"/>',
        "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
        "chat": '<path d="M4 12a8 8 0 1 1 3.5 6.6L4 20l1.4-3.5A8 8 0 0 1 4 12z"/>',
        "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
        "chart": '<path d="M3 20h18M6 16v-3M10 16v-5M14 16v-7M18 16v-9"/><path d="m4 10 5-4 4 3 7-6"/>',
        "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
        "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 9v12"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 6 9 7 9-7"/>',
        "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2"/>',
        "pin": '<path d="M12 21s-7-6.3-7-12a7 7 0 0 1 14 0c0 5.7-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
        "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="2"/>',
    }[name]
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'


def page(file, title, desc, body, active=None):
    nav = "".join(f'<a href="{h}"{" class=on" if h == active else ""}>{t}</a>' for h, t in NAV)
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Website von digital voraus, einer Online-Marketing-Agentur aus Wien für AI Ads in ChatGPT, Google Ads und Social Ads. Dunkelblaue und cremefarbene Flächen mit Gold, große Headlines mit kursivem Akzent. Besucher lesen über Leistungen, Team und Ablauf und nehmen per E-Mail oder Telefon Kontakt auf.">
<meta name="description" content="{desc}">
<link rel="icon" href="img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="img/favicon-192.png">
<link rel="stylesheet" href="css/site.css">
</head>
<body>
<a class="skip" href="#content">Zum Inhalt springen</a>
<div class="topbar"><a href="mailto:{MAIL}"><strong>Kostenloses 10-Minuten-Erstgespräch</strong>: Welche Werbekanäle passen zu Ihrem Unternehmen?</a></div>
<header class="hd"><div class="w">
  <a class="logo" href="index.html" aria-label="digital voraus – Startseite"><img src="img/logo.png" alt="digital voraus" width="200" height="100"></a>
  <nav class="nav" aria-label="Hauptnavigation">{nav}<a class="mob" href="kontakt.html">Kontakt</a></nav>
  <a class="kontakt" href="kontakt.html">Kontakt {AR_THIN}</a>
  <button class="burger" aria-label="Menü" aria-expanded="false"><span></span><span></span><span></span></button>
</div></header>
<main id="content">
{body}
</main>
<footer class="ft"><div class="w">
  <div class="row">
    <a href="index.html"><img src="img/logo-footer.png" alt="digital voraus" width="500" height="233"></a>
    <p>Online-Marketing.<br>Klar. Messbar. Erfahren.</p>
    <p class="r">Strategie mit Weitblick.<br>Persönlich aus Wien.</p>
  </div>
  <div class="bot"><span>© 2026 digital voraus</span><span><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></span></div>
</div></footer>
<script src="js/site.js"></script>
</body>
</html>
'''
    (ROOT / file).write_text(html, encoding="utf-8")


def btn(text, href="kontakt.html"):
    return f'<a class="btn" href="{href}">{text} {AR}</a>'


def head3(label, h2, aside=""):
    return f'<div class="head3 rv"><p class="eyebrow">{label}</p><h2 class="h2">{h2}</h2><p class="aside">{aside}</p></div>'


def cols3(items, small_caps=False, muted=False):
    cls = ' class="sp"' if small_caps else ""
    pc = ' class="m"' if muted else ""
    return '<div class="cols3 rv">' + "".join(
        f'<div><div class="n"><span>{i + 1:02d}</span>{AR_THIN}</div><h3{cls}>{t}</h3><p{pc}>{d}</p></div>'
        for i, (t, d) in enumerate(items)) + "</div>"


def steps(items):
    return '<div class="steps rv">' + "".join(
        f'<div><small>{i + 1:02d}</small><h3>{t}</h3><p>{d}</p>{AR_THIN}</div>' for i, (t, d) in enumerate(items)) + "</div>"


def tiles(items, arrows=(RARR, RARR, AR_THIN)):
    return '<div class="tiles rv">' + "".join(
        f'<div class="tile"><div class="n"><span>{i + 1:02d}</span>{arrows[i]}</div><h3>{t}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate(items)) + "</div>"


def otiles(items, icons=None, bold_first=False):
    out = []
    for i, (t, d) in enumerate(items):
        left = ic(icons[i]) if icons else f"<span>{i + 1:02d}</span>"
        right = f"<span>{i + 1:02d}</span>" if icons else ""
        b = ' class="b"' if bold_first and i == 0 else ""
        out.append(f'<div class="tile o"><div class="n">{left}{right}</div><h3{b}>{t}</h3><p>{d}</p></div>')
    return '<div class="tiles rv">' + "".join(out) + "</div>"


def faq(items):
    return ('<section class="sec"><div class="w faq"><div class="rv"><p class="eyebrow">05 / Häufige Fragen</p>'
            '<h2 class="h2" style="margin-top:30px">Klar gefragt.<br><span class="it">Klar beantwortet.</span></h2></div><div class="rv">'
            + "".join(f'<details><summary>{i + 1:02d} {q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(items))
            + "</div></div></section>")


def cta(label, l1, l2, text, button, href="kontakt.html", n1=False):
    return (f'<section class="cta{" n1" if n1 else ""}"><div class="w rv"><p class="eyebrow">{label}</p>'
            f'<h2 class="mega">{l1}<br><span class="it">{l2}</span></h2><p>{text}</p>{btn(button, href)}</div></section>')


def hero_bar(items, svc=False):
    sep = "<i></i>"
    return f'<div class="bar">{sep.join(f"<span>{x}</span>" for x in items)}</div>'


def stat(left, mid, right):
    return f'<div class="stat rv"><div class="num">{left}</div><p>{mid}</p><p>{right}</p></div>'


def team(sonja_role, sonja_title, sonja_text, andreas_role, andreas_title, andreas_text):
    return f'''<div class="team-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:40px">
  <div class="person rv"><div class="hd2"><span class="ini">SH</span><p class="role">{sonja_role}</p></div><h3 style="margin-top:40px">Sonja Hagen</h3><h4>{sonja_title}</h4><p>{sonja_text}</p></div>
  <div class="person rv"><div class="hd2"><span class="ini">AW</span><p class="role">{andreas_role}</p></div><h3 style="margin-top:40px">Andreas Wukics-Hagen</h3><h4>{andreas_title}</h4><p>{andreas_text}</p></div>
</div>'''


# ---------------------------------------------------------------- Home
def home():
    body = f'''
<section class="hero frame"><div class="w">
  <div class="meta"><p class="eyebrow b dot">Online-Marketing aus Wien</p><p class="r">Klar im Denken.<br>Voraus im Handeln.</p></div>
  <div class="grid">
    <div>
      <h1 class="mega">Neue Wege.<br>Klare Ziele.<br><span class="it">Digital voraus.</span></h1>
      <p class="txt">AI Ads, Google Ads und Social Ads für Unternehmen.<br>Online-Marketing mit den Werbemöglichkeiten<br>von morgen.</p>
      {btn("Gemeinsam vorausgehen")}
    </div>
    <div class="art"><img src="img/hero-pfeil.png" alt="Goldener Pfeil nach rechts oben" width="500" height="500" style="mix-blend-mode:lighten">
      <p class="small" style="text-align:center;color:var(--mist);letter-spacing:.22em;margin-top:-10px">STRATEGIE × TECHNOLOGIE × MENSCH</p></div>
  </div>
  <div class="bar lk"><a href="ai-ads.html"><span class="neu">NEU</span> AI Ads {AR}</a><a href="google-ads.html">Google Ads</a><a href="social-ads.html">Social Ads</a><a href="#leistungen">Erfolgsmessung</a><a class="end" href="#anspruch">Entdecken {DOWN}</a></div>
</div></section>

<section class="sec" id="anspruch"><div class="w claim rv">
  <p class="eyebrow">01 / Unser Anspruch</p>
  <div><h2 class="h2">Online-Marketing.<br><span class="sub">Persönlich betreut.<br>Verständlich erklärt.</span></h2>
    <p class="t">Neue Kanäle, mehr Möglichkeiten, viele Fragen. Wir machen daraus eine klare Strategie. Mit den passenden Werbekanälen, persönlicher Betreuung und Zahlen, die verständlich sind.</p></div>
  <div><span class="big22">22<sup>+</sup></span><p>Jahre Online-Marketing-Erfahrung.</p></div>
</div></section>

<section class="sec" id="leistungen" style="border-top:1px solid #e3ddd2;padding-top:60px"><div class="w">
  <p class="eyebrow rv">02 / Unsere Leistungen</p>
  <div class="head2 rv" style="margin-top:30px"><h2 class="h2">Passende Werbung.<br>Für Ihr Unternehmen.</h2>
    <p class="aside">Ob Sie bei Google gefunden werden oder auf anderen Plattformen Interesse wecken möchten: Wir planen Ihre Kampagnen, richten sie ein und betreuen sie laufend.</p></div>
  <div class="aiad rv">
    <div class="l"><p class="eyebrow"><span class="neu">NEU</span> Werbung in ChatGPT</p>
      <h3>AI Ads.<br>Wenn Menschen fragen,<br>sichtbar werden.</h3>
      <p>Menschen suchen, vergleichen und entscheiden zunehmend mit KI.<br>Wir unterstützen Sie dabei, die Möglichkeiten von ChatGPT Ads gezielt für Ihr Unternehmen zu nutzen.</p>
      <p style="margin-top:20px"><a class="link" href="kontakt.html">Über AI Ads sprechen {AR}</a></p>
      <p class="note">Wir arbeiten bereits mit dem Ads Manager und verfolgen die Entwicklungen laufend. So können Sie mit uns frühzeitig die Möglichkeiten von AI Ads nutzen.</p></div>
    <a class="r" href="ai-ads.html" aria-label="Mehr über AI Ads"><img src="img/ai-grafik.png" alt="AI – mehr Kontext, neue Perspektiven" width="1046" height="876"></a>
  </div>
  <div class="cards3">
    <a class="svc rv" href="google-ads.html"><div class="top"><img src="img/icon-suche.png" alt="" width="50" height="50"><span>01</span></div><h3>Google Ads</h3><h4>Gefunden werden, wenn Menschen suchen.</h4><p>Erreichen Sie Menschen genau dann, wenn sie nach Ihrem Angebot suchen. Mit klar aufgebauten Kampagnen, relevanten Anzeigen und laufender Optimierung.</p><p class="tags muted">Suchanzeigen • Performance Max • YouTube</p><span class="go">{AR}</span></a>
    <a class="svc rv" href="social-ads.html"><div class="top"><img src="img/icon-social.png" alt="" width="50" height="50"><span>02</span></div><h3>Social Ads</h3><h4>Menschen erreichen, Interesse wecken.</h4><p>Erreichen Sie Menschen auch dann, wenn sie noch nicht aktiv nach Ihrem Unternehmen suchen. So machen Sie Ihre Leistungen und Produkte bekannt und sprechen potenzielle neue Kunden an.</p><p class="tags muted">Facebook • Instagram • LinkedIn</p><span class="go">{AR}</span></a>
    <a class="svc rv" href="kontakt.html"><div class="top"><img src="img/icon-messung.png" alt="" width="50" height="50"><span>03</span></div><h3>Erfolgsmessung</h3><h4>Wissen, was wirklich funktioniert.</h4><p>Verlässliche Messung und verständliche Auswertungen machen aus Daten eine Grundlage für bessere Entscheidungen. Die Ergebnisse bereiten wir verständlich für Sie auf.</p><p class="tags muted">Anfragen • Buchungen • Verkäufe</p><span class="go">{AR}</span></a>
  </div>
  <details class="acc rv"><summary>Was unsere Betreuung umfasst</summary><div class="steps4">
    <div><b>Erstgespräch &amp; Ziele</b><p>Wir besprechen Ihr Angebot, Ihre Zielgruppe und Ihre bisherigen Werbemaßnahmen. Gemeinsam klären wir, was Sie erreichen möchten.</p></div>
    <div><b>Strategie &amp; Kampagnenplanung</b><p>Wir planen passende Werbekanäle, Anzeigen und Werbebudgets.</p></div>
    <div><b>Einrichtung &amp; Kampagnenstart</b><p>Wir erstellen Ihre Anzeigen, richten die Kampagnen ein und kümmern uns um die Erfolgsmessung.</p></div>
    <div><b>Betreuung &amp; Optimierung</b><p>Wir prüfen die Ergebnisse und optimieren Ihre Anzeigen und Kampagneneinstellungen laufend.</p></div>
  </div></details>
</div></section>

<section class="sec white"><div class="w">
  <p class="eyebrow rv">03 / Referenzen</p>
  <div class="head2 rv" style="margin-top:30px"><h2 class="h2">Unterschiedliche Branchen.<br>Individuelle Lösungen.</h2>
    <p class="aside">Ein Einblick in unsere bisherigen Projekte unter dem Namen Mediadesignerin. Wir betreuen Unternehmen aus unterschiedlichen Branchen – mit langjähriger Erfahrung und persönlichem Kontakt.</p></div>
  <div class="refs rv">
    <div><img src="img/ref-destilat.png" alt="destilat Architecture + Design" width="380" height="252"></div>
    <div><img src="img/ref-blaha.png" alt="blaha Office" width="364" height="248"></div>
    <div><img src="img/ref-universal.png" alt="Universal Music Media" width="378" height="240"></div>
    <div><img src="img/ref-hauptverband.png" alt="Hauptverband des Österreichischen Buchhandels" width="460" height="224"></div>
  </div>
  <a class="link rv" href="https://mediadesignerin.com/#Referenzen">Referenzen ansehen {AR}</a>
</div></section>

<section class="sec"><div class="w team">
  <div class="rv"><p class="eyebrow">04 / Die Menschen dahinter</p>
    <h2 class="h2" style="margin:30px 0 24px">Neuer Name.<br>Gleiche Haltung.<br><span class="it">Gemeinsam voraus.</span></h2>
    <p class="muted" style="max-width:30em">Aus Mediadesignerin wird digital voraus. Mit dem neuen Namen richten wir den Blick nach vorne. Was bleibt: unsere Erfahrung, persönliche Betreuung und verständliche Beratung. Gemeinsam kümmern wir uns um Ihre Kampagnen und die Erfolgsmessung.</p></div>
  <div class="people">
    <div class="person rv"><span class="ini">SH</span><p class="role">01 / Kampagnen</p><h3>Sonja Hagen</h3><h4>Online-Marketing Managerin</h4><p>Bringt über 22 Jahre Online-Marketing-Erfahrung und Google-Partner-Expertise ein. Ihre Ansprechpartnerin für Strategie, Kampagnen und laufende Optimierung.</p></div>
    <div class="person rv"><span class="ini">AW</span><p class="role">02 / Erfolgsmessung</p><h3>Andreas Wukics-Hagen</h3><h4>Tracking &amp; Auswertung</h4><p>Richtet die Erfolgsmessung ein, behält ihre Funktion im Blick und bereitet Ergebnisse übersichtlich auf. Ihr Ansprechpartner für Tracking und verlässliche Auswertung.</p></div>
  </div>
</div></section>

<section class="sec navy1"><div class="w">
  <p class="eyebrow rv" style="color:var(--sky);margin-bottom:40px">05 / Kontakt</p>
  <div class="kband rv">
    <h2 class="mega">Was haben<br>Sie <span class="it">vor?</span><span class="arr">{AR_THIN}</span></h2>
    <div><p>Sie möchten neue Kunden erreichen, Ihre Werbung verbessern oder haben Fragen? Erzählen Sie uns kurz, worum es geht. Wir melden uns persönlich bei Ihnen.</p>
      {btn("Kontakt aufnehmen", "mailto:" + MAIL)}
      <a class="mail" href="mailto:{MAIL}">{MAIL}</a><p class="loc">Wien, Österreich</p></div>
  </div>
</div></section>'''
    page("index.html", "Home - digital voraus",
         "Online-Marketing aus Wien: AI Ads, Google Ads und Social Ads für Unternehmen. Persönlich betreut, verständlich erklärt.",
         body, "index.html")


# ---------------------------------------------------------------- AI Ads
def ai():
    dia = '<svg class="dia" viewBox="0 0 100 108" preserveAspectRatio="none" fill="none" stroke="#3a4760" stroke-width=".3"><path d="M50 0 100 54 50 108 0 54Z"/></svg>'
    body = f'''
<section class="hero"><div class="w">
  <div class="meta"><p class="eyebrow">AI Ads &amp; ChatGPT Ads für Unternehmen / Der nächste Werbekanal</p><p class="eyebrow">Österreich · Deutschland</p></div>
  <div class="grid">
    <div><p class="eyebrow gold kick">Neue Reichweite. Passend zur Frage.</p>
      <h1 class="mega">Mit ChatGPT<br>Ads neue<br><span class="it">Kunden<br>erreichen.</span></h1>
      <p class="txt s">Wir machen Ihr Unternehmen in ChatGPT sichtbar, wenn Menschen nach passenden Produkten, Dienstleistungen oder Lösungen suchen.</p>
      {btn("Unverbindlich informieren")}</div>
    <div class="art"><div class="box">{dia}{ic("spark")}<span class="ai">AI</span><span class="cap">Passend zur Suche</span></div></div>
  </div>
  {hero_bar(["Strategie", "Technologie", "Messbarkeit"])}
</div></section>

<section class="sec"><div class="w">
  {head3("01 / Warum ChatGPT Ads?", 'Ein neuer Weg,<br>Kunden zu erreichen.<br><span class="it">Im richtigen Moment.</span>', "Menschen nutzen ChatGPT, um Fragen zu stellen, Angebote zu vergleichen und passende Lösungen zu finden.")}
  {cols3([("Neue digitale Reichweite", "Erreichen Sie Menschen auch außerhalb klassischer Suchmaschinen – in einer Umgebung, die zunehmend für Recherche genutzt wird."),
          ("Passend zum Thema", "Ihre Anzeige kann erscheinen, wenn sich jemand gerade mit einem zu Ihrem Angebot passenden Thema beschäftigt."),
          ("Sinnvolle Ergänzung", "Erreichen Sie potenzielle Kunden zusätzlich zu Google Ads und Social Ads auch direkt in ChatGPT.")], small_caps=True)}
</div></section>

<section class="sky"><div class="w state rv">
  <h2>Menschen suchen nicht mehr nur.<br>Sie fragen, vergleichen und entscheiden.<br><i>Direkt im Chat-Verlauf.</i></h2>
  <div class="ap"><b>Unser Ansatz</b>Neue Möglichkeiten früh verstehen und dort einsetzen, wo sie für Ihr Unternehmen sinnvoll sind.</div>
</div></section>

<section class="sec white"><div class="w">
  {head3("02 / So starten wir", "In 4 Schritten<br>zu Ihrer Kampagne")}
  {steps([("Erstgespräch &amp; Ziele", "Wir besprechen Ihr Angebot, Ihre Zielgruppe und Ihre bisherigen Werbemaßnahmen.<br>Gemeinsam klären wir, was Sie erreichen möchten."),
          ("Strategie &amp; Kampagnenplanung", "Wir planen Ihre Zielregion, Themen, Anzeigentexte und ein passendes Werbebudget."),
          ("Einrichtung &amp; Kampagnenstart", "Wir richten Ihre Anzeigen und die Erfolgsmessung ein und starten die Kampagne."),
          ("Betreuung &amp; Optimierung", "Wir werten die Ergebnisse aus und optimieren ihre Anzeigen regelmäßig.")])}
</div></section>

<section class="sec sky"><div class="w">
  {head3("03 / So funktioniert die Ausspielung", 'Passende Anzeigen<br><span class="it">im richtigen Moment</span>', "Ihre Anzeige kann erscheinen, wenn Menschen nach passenden Produkten oder Dienstleistungen suchen.")}
  {tiles([("Suche", "Eine Person stellt ChatGPT eine Frage oder sucht nach einem Produkt, einer Dienstleistung oder einer Lösung."),
          ("Antwort", "ChatGPT beantwortet die Frage und liefert Informationen zu passenden Produkten, Dienstleistungen oder Lösungen."),
          ("Anzeige", "Unterhalb der Antwort kann Ihre passende und klar gekennzeichnete Anzeige erscheinen.")])}
  <p class="rv" style="font:13px var(--sys);margin-top:30px">Anzeigenformate und Ausspielung richten sich nach dem aktuellen Angebot von ChatGPT.</p>
</div></section>

<section class="sec navy"><div class="w">
  {head3("04 / Im Marketing Mix", 'Nicht entweder – oder.<br><span class="it">Sondern sinnvoll ergänzt.</span>')}
  <div class="tiles rv">
    <div class="tile o"><div class="n"><span>01</span></div><h3>Google Ads</h3><p>Menschen erreichen, die Ihr Angebot suchen.</p></div>
    <div class="tile o hi"><div class="n"><span>02 / NEU</span></div><h3>AI Ads</h3><p>Menschen erreichen, die sich in ChatGPT informieren.</p></div>
    <div class="tile o"><div class="n"><span>03</span></div><h3>Social Ads</h3><p>Aufmerksamkeit und Interesse aufbauen.</p></div>
  </div>
</div></section>

{faq([("Was sind ChatGPT Ads?", "ChatGPT Ads sind Werbeanzeigen, die passend zum aktuellen Thema einer Unterhaltung in ChatGPT erscheinen können. Sie werden klar als Werbung gekennzeichnet und führen direkt zur Website oder zum Angebot des Unternehmens."),
      ("Sind ChatGPT Ads für mein Unternehmen geeignet?", "Ob Hotel, Handwerksbetrieb oder Dienstleister: Wir prüfen, ob ChatGPT Ads zu Ihrem Unternehmen passen und Ihre Produkte oder Dienstleistungen aktuell beworben werden dürfen."),
      ("Wo und wem werden die Anzeigen gezeigt?", "Die Anzeigen können unterhalb einer passenden ChatGPT-Antwort erscheinen – in der kostenlosen Version und im Go-Tarif. Werbetreibende erhalten keinen Einblick in persönliche Gespräche oder Chatverläufe."),
      ("Was benötige ich für den Start?", "Sie benötigen eine bestehende Website, konkrete Produkte oder Dienstleistungen, die gewünschte Zielregion und ein Werbebudget. Wir übernehmen die Planung, Einrichtung und laufende Betreuung Ihrer Kampagne."),
      ("Muss meine Website angepasst werden?", "Nicht unbedingt. Wir prüfen vorab, ob Ihre bestehende Website für die Kampagne geeignet ist. Falls kleinere Anpassungen oder zusätzliches Tracking sinnvoll sind, besprechen wir diese vor dem Start."),
      ("Was kosten ChatGPT Ads?", "Die Gesamtkosten bestehen aus dem Werbebudget und den Kosten für Einrichtung und Betreuung. Das derzeitige Mindestbudget im Ads Manager beträgt 15 Euro pro Tag und Kampagne (Stand: Oktober 2026). Für unsere Leistungen erhalten Sie ein transparentes Angebot.")])}

{cta("06 / Bereit für den nächsten Schritt", "Vorsprung sichern.", "Starten wir gemeinsam.", "Wir informieren Sie über die aktuellen Möglichkeiten und bereiten Ihr<br>Unternehmen auf den neuen Werbekanal vor.", "Gemeinsam vorausgehen")}'''
    page("ai-ads.html", "AI Ads – Werbung in ChatGPT - digital voraus",
         "Mit ChatGPT Ads neue Kunden erreichen: Wir machen Ihr Unternehmen in ChatGPT sichtbar.", body, "ai-ads.html")


# ---------------------------------------------------------------- Google Ads
def google():
    body = f'''
<section class="hero"><div class="w">
  <div class="meta"><p class="eyebrow">Google Ads für Unternehmen</p><p class="eyebrow">Google Partner · Wien</p></div>
  <div class="grid">
    <div><p class="eyebrow gold kick">Gezielt werben. Persönlich betreut.</p>
      <h1 class="mega">Gefunden werden.<br>Wenn Menschen<br><span class="it">nach Ihnen suchen.</span></h1>
      <p class="txt s">Mit Google Ads erreichen Sie Menschen, die nach passenden Produkten oder Dienstleistungen suchen. Wir übernehmen die Planung, Einrichtung und laufende Betreuung Ihrer Kampagnen.</p>
      {btn("Google Ads besprechen")}</div>
    <div class="art" style="max-width:400px;margin-left:auto;width:100%"><div class="box" style="aspect-ratio:.7">{ic("search")}<div class="sol"><small>Ihre Kund:innen suchen</small><b>die passende Lösung</b></div><span class="cap">Sichtbar bei der Suche</span></div></div>
  </div>
  {hero_bar(["Suchanzeigen", "Performance Max", "YouTube"])}
</div></section>

<section class="sec"><div class="w">
  {head3("01 / Warum Google Ads ?", 'Menschen suchen<br><span class="it">Ihr Unternehmen wird sichtbar.</span>', "Ob Hotel, Handwerksbetrieb oder Dienstleister: Mit Suchanzeigen können Sie Menschen erreichen, die bei Google nach passenden Produkten oder Dienstleistungen suchen.")}
  {cols3([("Im richtigen Moment", "Ihre Suchanzeigen können erscheinen, wenn Menschen nach Ihren Produkten oder Dienstleistungen suchen."),
          ("Gezielt ausgerichtet", "Wir stimmen Ihre Kampagnen auf Ihre Zielgruppe, die gewünschte Region und Ihr Werbebudget ab."),
          ("Laufend verbessert", "Wir beobachten, testen und optimieren kontinuierlich auf Basis der ausgelesenen Daten und Ergebnisse.")])}
</div></section>

<section class="sky"><div class="w state rv">
  <h2>Mehr als Klicks.<br><i>Anfragen, Buchungen<br>und Verkäufe.</i></h2>
  <div class="ap"><b>Unser Ansatz</b>Wir richten Ihre Kampagnen darauf aus, was Sie erreichen möchten – ob mehr Anfragen, Buchungen oder Verkäufe. Die Ergebnisse helfen uns, Ihre Werbung laufend zu verbessern.</div>
</div></section>

<section class="sec white"><div class="w">
  {head3("02 / Unsere Google Ads-Betreuung", "In 4 Schritten<br>zu Ihrer Kampagne")}
  {steps([("Erstgespräch &amp; Ziele", "Wir besprechen Ihr Angebot, Ihre Zielgruppe und Ihre bisherigen Werbemaßnahmen. Gemeinsam klären wir, was Sie erreichen möchten."),
          ("Strategie &amp; Kampagnenplanung", "Wir planen Ihre Zielregion, passende Suchbegriffe, Anzeigen und Ihr Werbebudget."),
          ("Einrichtung &amp; Kampagnenstart", "Wir richten Ihre Anzeigen und die Erfolgsmessung ein und starten die Kampagne."),
          ("Betreuung &amp; Optimierung", "Wir werten die Ergebnisse aus und optimieren ihre Kampagnen regelmäßig.")])}
</div></section>

<section class="sec navy"><div class="w">
  {head3("03 / Passende Kampagnen", 'Die passende Werbung<br><span class="it">für Ihr Unternehmen.</span>', "Wir wählen die Kampagnen aus, die zu Ihrem Unternehmen, Ihren Zielen und Ihrem Budget passen.")}
  {otiles([("Suchanzeigen", "Menschen erreichen, die bei Google nach Ihren Produkten oder Dienstleistungen suchen."),
           ("Performance Max", "Mit Text-, Bild- und Videoanzeigen potenzielle Kunden auf mehreren Google-Kanälen erreichen."),
           ("YouTube &amp; Display", "Mit Video- und Bildanzeigen auf YouTube, Websites und in Apps Aufmerksamkeit und Interesse wecken.")],
          icons=["search", "sliders", "chart"], bold_first=True)}
</div></section>

<section class="sec sky"><div class="w">
  {head3("04 / Unsere Zusammenarbeit", 'Persönlich betreut.<br><span class="it">Transparent geführt.</span>')}
  {tiles([("Kennenlernen", "Wir lernen Ihr Unternehmen kennen, Ihre Wünsche und Ihre bisherigen Werbemaßnahmen."),
          ("Einrichten", "Wir erstellen Ihre Anzeigen, richten die Kampagnen ein und kümmern uns um die Erfolgsmessung."),
          ("Optimieren", "Wir prüfen die Ergebnisse und optimieren Ihre Anzeigen und Kampagneneinstellungen laufend.")])}
  {stat("22+", "Jahre Online-Marketing-Erfahrung.<br><strong>Zertifizierte Google Partnerin.</strong>", "Kurze Wege, nachvollziehbare Entscheidungen und eine Betreuung, die Ihr Unternehmen wirklich kennt.")}
</div></section>

{faq([("Für welche Unternehmen eignen sich Google Ads?", "Google Ads eignen sich für viele Unternehmen – vom Hotel über Handwerksbetriebe bis zu Dienstleistern und Onlineshops. Entscheidend ist, welche Kunden Sie erreichen möchten und was Sie anbieten. Gemeinsam prüfen wir, welche Kampagnen zu Ihrem Unternehmen und Ihrem Budget passen."),
      ("Wie können wir mit Google Ads starten?", "Sie benötigen eine bestehende Website und eine Vorstellung davon, welche Produkte oder Dienstleistungen Sie bewerben möchten. Gemeinsam klären wir Ihre Ziele, die gewünschte Region und das Werbebudget. Wir übernehmen die Planung und Einrichtung und stimmen den Starttermin mit Ihnen ab."),
      ("Wie schnell sehe ich erste Ergebnisse?", "Erste Klicks und Websitebesuche können bereits kurz nach dem Kampagnenstart entstehen. Wann daraus Anfragen, Buchungen oder Verkäufe werden, hängt unter anderem von Ihrer Branche, Ihrem Budget und Ihrer Website ab. Mit den gesammelten Ergebnissen verbessern wir Ihre Kampagnen laufend."),
      ("Muss ich mich langfristig binden?", "Die Dauer der Zusammenarbeit und die Kündigungsbedingungen vereinbaren wir vor dem Start. Sie erfahren transparent, welche Leistungen enthalten sind und welche Kosten entstehen."),
      ("Was beinhaltet die laufende Betreuung?", "Wir prüfen regelmäßig die Kosten und Ergebnisse Ihrer Google-Ads-Kampagnen und optimieren Anzeigen, Suchbegriffe und Einstellungen. Sie erhalten verständliche Auswertungen und persönliche Beratung zu den nächsten Schritten."),
      ("Übernehmen Sie auch bestehende Konten?", "Ja, wir übernehmen auch die Betreuung bestehender Google-Ads-Konten. Wir prüfen Ihre bisherigen Kampagnen, Anzeigen und Einstellungen und besprechen mit Ihnen, wo Verbesserungen sinnvoll sind. Darauf bauen wir die weitere Betreuung auf."),
      ("Was kosten Google Ads?", "Die Kosten setzen sich aus dem Werbebudget für Google, der einmaligen Einrichtung und der laufenden Betreuung zusammen. Das passende Werbebudget hängt von Ihrer Branche, Ihrer Zielregion und Ihren Zielen ab. Vor dem Start erhalten Sie ein transparentes Angebot für die Einrichtung und laufende Betreuung Ihrer Google-Ads-Kampagnen.")])}

{cta("06 / Bereit für den nächsten Schritt", "Google Ads.", "Starten wir gemeinsam.", "Sie möchten mit Google Ads starten oder bestehende Kampagnen verbessern? Gemeinsam klären wir, was für Ihr Unternehmen sinnvoll ist.", "Unverbindlich anfragen")}'''
    page("google-ads.html", "Google Ads - digital voraus",
         "Google Ads für Unternehmen: gefunden werden, wenn Menschen nach Ihnen suchen. Google Partner aus Wien.", body, "google-ads.html")


# ---------------------------------------------------------------- Social Ads
def social():
    body = f'''
<section class="hero"><div class="w">
  <div class="meta"><p class="eyebrow">Social Ads für Unternehmen</p><p class="eyebrow">Facebook ⋅ Instagram ⋅ LinkedIn ⋅ TikTok</p></div>
  <div class="grid">
    <div><p class="eyebrow gold kick">Neue Kunden auf Ihr Unternehmen aufmerksam machen.</p>
      <h1 class="mega">Menschen<br>erreichen.<br>Interesse wecken.<br><span class="it">Im Kopf bleiben.</span></h1>
      <p class="txt s">Mit Anzeigen auf Facebook, Instagram und LinkedIn machen Sie Menschen auf Ihr Unternehmen aufmerksam. Wir planen Ihre Kampagnen, erstellen Ihre Anzeigen und betreuen sie laufend.</p>
      {btn("Social Ads besprechen")}</div>
    <div class="art"><div class="box" style="aspect-ratio:1.12"><div class="msg"><div><small>IHR UNTERNEHMEN</small><p>Die richtige<br>Botschaft.<br><i>Für die richtigen Menschen.</i></p>{ic("heart").replace('class="ico"', '')}{ic("chat").replace('class="ico"', '')}</div></div><span class="cap">Bilder × Videos × Anzeigen</span></div></div>
  </div>
  {hero_bar(["Facebook", "Instagram", "LinkedIn", "TikTok"])}
</div></section>

<section class="sec"><div class="w">
  {head3("01 / Warum Social Ads?", 'Sichtbar werden.<br><span class="it">Neue Kunden erreichen.</span>', '<span class="muted">Mit Social Ads erreichen Sie Menschen auch dann, wenn sie noch nicht aktiv nach Ihrem Unternehmen suchen. So machen Sie Ihre Leistungen und Produkte bekannt und sprechen potenzielle neue Kunden an.</span>')}
  {cols3([("Menschen erreichen", "Wir richten Ihre Anzeigen auf Menschen aus, für die Ihre Leistungen oder Produkte interessant sein könnten."),
          ("Interesse wecken", "Social Ads machen Angebote sichtbar, auch wenn Ihre Zielgruppe noch nicht aktiv danach sucht."),
          ("Laufend optimieren", "Wir prüfen die Ergebnisse und optimieren regelmäßig Ihre Anzeigen und Einstellungen.")], muted=True)}
</div></section>

<section class="sky"><div class="w state rv">
  <h2>Reichweite allein<br>ist noch kein Erfolg.<br><i>Relevanz macht den Unterschied.</i></h2>
  <div class="ap"><b>Unser Ansatz</b>Wir planen Ihre Werbung passend zu Ihrem Unternehmen und Ihren möglichen Kunden. Dabei behalten wir Ihre Anzeigen und Erfolgsmessungen im Blick und setzen Ihr Werbebudget zielgerichtet ein.</div>
</div></section>

<section class="sec white"><div class="w">
  {head3("02 / Unsere Social-Ads-Betreuung", "In 4 Schritten<br>zu Ihrer Kampagne.")}
  {steps([("Erstgespräch &amp; Ziele", "Wir lernen Sie und Ihr Unternehmen kennen, besprechen Ihre Zielgruppe und Ihre bisherigen Werbemaßnahmen."),
          ("Strategie &amp; Kampagnenplanung", "Wir planen Ihre passenden Plattformen, Anzeigen und Werbebudgets für Ihre Kampagne."),
          ("Einrichtung &amp; Kampagnenstart", "Wir richten die Kampagnen ein, erstellen Ihre Anzeigen und kümmern uns um die Erfolgsmessung."),
          ("Betreuung &amp; Optimierung", "Wir prüfen die Ergebnisse und optimieren laufend Ihre Anzeigen und Kampagneneinstellungen.")])}
</div></section>

<section class="sec navy"><div class="w">
  {head3("03 / Plattformen &amp; Anzeigen", 'Dort sichtbar werden,<br><span class="it">wo Ihre Zielgruppe ist.</span>', "Facebook, Instagram oder LinkedIn: Wir wählen die Plattformen, Formate und Botschaften passend zu Ihrem Unternehmen und der Zielgruppe, die Sie erreichen möchten.")}
  {otiles([("Facebook &amp; Instagram", "Mit Bild- und Videoanzeigen auf Ihr Unternehmen aufmerksam machen und Interesse wecken."),
           ("LinkedIn", "Gezielte Ansprache von Unternehmen, Fachkräften und Entscheider:innen im beruflichen Umfeld."),
           ("Passende Anzeigen", "Feed, Stories, Reels, Video oder Carousel – abgestimmt auf Ihre Botschaft, Ziel und Plattform.")],
          icons=["heart", "users", "layout"])}
</div></section>

<section class="sec sky"><div class="w">
  {head3("04 / Unsere Zusammenarbeit", 'Persönlich betreut.<br><span class="it">Schritt für Schritt<br>optimiert.</span>')}
  {tiles([("Kennenlernen", "Wir lernen Ihr Unternehmen kennen und klären, wen Sie mit Ihrer Werbung erreichen möchten."),
          ("Umsetzen", "Wir erstellen Ihre Anzeigen und kümmern uns um die Einrichtung und den Start Ihrer Kampagnen."),
          ("Optimieren", "Wir prüfen die Ergebnisse und optimieren Ihre Anzeigen und Kampagneneinstellungen laufend.")])}
  {stat(ic("target"), "Strategie und Umsetzung aus einer Hand.<br><strong>Für Facebook, Instagram und LinkedIn.</strong>", "Kurze Wege, nachvollziehbare Entscheidungen und eine Betreuung, die Ihr Unternehmen wirklich kennt.")}
</div></section>

{faq([("Für welche Unternehmen eignen sich Social Ads?", "Social Ads eignen sich für Unternehmen, die ihre Leistungen oder Produkte bekannt machen und neue Kunden erreichen möchten. Dazu zählen z.B. Hotels, Handwerksbetriebe, Geschäfte und Dienstleister. Gemeinsam prüfen wir, welche Plattformen zu Ihrem Unternehmen passen."),
      ("Wie können wir mit Social Ads starten?", "In einem ersten Gespräch klären wir, was Sie bewerben und wen Sie erreichen möchten. Anschließend planen wir die Kampagne und das Werbebudget. Vor dem Start stimmen wir die Anzeigen und die weiteren Schritte mit Ihnen ab."),
      ("Welche Plattform ist für mein Unternehmen richtig?", "Das hängt davon ab, wen Sie erreichen und was Sie bewerben möchten. Facebook und Instagram bieten viele Möglichkeiten für Bild- und Videoanzeigen. LinkedIn eignet sich besonders für die Ansprache von Menschen im beruflichen Umfeld. Wir beraten Sie bei der Auswahl."),
      ("Brauche ich laufend neue Bilder und Videos?", "Sie müssen nicht ständig neue Inhalte erstellen. Wir prüfen gemeinsam, welche vorhandenen Bilder und Videos geeignet sind und was ergänzt werden sollte. Während der Betreuung sehen wir, wann neue Anzeigen sinnvoll sind."),
      ("Übernehmen Sie auch bestehende Werbekonten?", "Ja. Wir prüfen Ihre bestehenden Werbekonten und Kampagnen und besprechen, was sich verbessern lässt. Danach übernehmen wir die Betreuung und optimieren Ihre Anzeigen und Einstellungen laufend."),
      ("Was kosten Social Ads?", "Die Kosten bestehen aus dem Werbebudget, der einmaligen Einrichtung und unserer laufenden Betreuung. Das Werbebudget wird direkt über die jeweilige Plattform abgerechnet. Vor dem Start erhalten Sie ein Angebot mit allen Kosten.")])}

{cta("06 / Bereit für den nächsten Schritt?", "Social Ads.", "Starten wir gemeinsam.", "Sie möchten mit Social Ads starten oder bestehende Kampagnen verbessern? Wir freuen uns auf Ihre Anfrage.", "Unverbindlich anfragen", n1=True)}'''
    page("social-ads.html", "Social Ads - digital voraus",
         "Social Ads auf Facebook, Instagram und LinkedIn: Menschen erreichen, Interesse wecken, im Kopf bleiben.", body, "social-ads.html")


# ---------------------------------------------------------------- Über uns
def ueber():
    body = f'''
<section class="hero"><div class="w">
  <div class="meta"><p class="eyebrow">Über uns / Persönlich. Erfahren. Neugierig</p><p class="eyebrow">Online-Marketing · Wien</p></div>
  <div class="grid">
    <div><p class="eyebrow gold kick">Die Menschen hinter digital voraus</p>
      <h1 class="mega">Mit Kopf.<br>Mit Herz.<br><span class="it">Mit Weitblick.</span></h1></div>
    <div style="border-top:1px solid #3a4760;padding-top:24px"><p class="txt s" style="margin-top:0">Wir bringen langjährige Erfahrung im Online-Marketing mit und behalten neue Werbemöglichkeiten im Blick. Wir beraten Sie verständlich, betreuen Sie persönlich und nehmen uns Zeit für Ihr Unternehmen.</p>
      {btn("Kurz kennenlernen")}</div>
  </div>
  {hero_bar(["Strategie", "Kampagnen", "Betreuung", "Reporting"])}
</div></section>

<section class="sec"><div class="w claim rv">
  <p class="eyebrow">01 / Was uns ausmacht</p>
  <div><h2 class="h2">Erfahrung, die bleibt.<br><span class="it">Neugier, die weiterführt.</span></h2>
    <p class="t muted">Aus Mediadesignerin wird digital voraus. Mit dem neuen Namen richten wir den Blick nach vorne. Was bleibt: unsere Erfahrung, persönliche Betreuung und der Anspruch, verlässlich zu arbeiten und verständlich zu beraten.</p></div>
  <div><span class="big22">22<sup>+</sup></span><p class="muted" style="font-size:13px">Jahre Online-<br>Marketing-Erfahrung.</p></div>
</div></section>

<section class="sec sky"><div class="w">
  {head3("02 / Wir sind digital voraus", 'Zwei Perspektiven.<br><span class="it">Ein gemeinsames Ziel.</span>', '<span class="muted">Strategie und Daten greifen bei uns ineinander. So entstehen Maßnahmen, die nicht nur gut geplant, sondern auch sauber umgesetzt und gemessen werden.</span>')}
  {team("01 / Strategie", "Online-Marketing &amp; Kampagnen",
        'Sonja verbindet über 22 Jahre Erfahrung mit einem klaren Blick für neue Entwicklungen. Als Online-Marketing Managerin und <a href="https://www.google.com/partners/agency?id=8965448096"><strong>zertifizierte Google Partnerin</strong></a> begleitet sie Unternehmen von der Strategie bis zur laufenden Optimierung – persönlich, verlässlich und praxisnah.',
        "02 / Daten", "Erfolgsmessung &amp; Auswertung",
        "Andreas sorgt dafür, dass aus Maßnahmen verlässliche Erkenntnisse werden. Er richtet die Erfolgsmessung ein, prüft ihre Funktion und bereitet Daten übersichtlich auf – als klare Grundlage für bessere Entscheidungen.")}
</div></section>

<section class="sec white"><div class="w how">
  <div class="rv"><p class="eyebrow">03 / Unsere Arbeitsweise</p><h2 class="h2" style="margin-top:30px">Klare<br>Zusammenarbeit.<br><span class="it">Ohne Umwege.</span></h2></div>
  <table class="rv"><tr><td>Persönlich</td><td>Sie sprechen direkt mit uns – von der ersten Frage bis zur laufenden Betreuung.</td></tr>
    <tr><td>Transparent</td><td>Verständliche Empfehlungen und nachvollziehbare Ergebnisse.</td></tr>
    <tr><td>Verlässlich</td><td>Sorgfältige Umsetzung und laufender Blick auf Ihre Ziele.</td></tr></table>
</div></section>

{cta("04 / Lernen wir uns kennen", "Was haben<br>Sie", "vor?", "Erzählen Sie uns kurz von Ihrem Unternehmen und Ihren Zielen. Wir freuen uns auf<br>ein persönliches, unverbindliches Gespräch.", "Kontakt aufnehmen", n1=True).replace('<br><span class="it">vor?', ' <span class="it">vor?')}'''
    page("ueber-uns.html", "Über uns - digital voraus",
         "Die Menschen hinter digital voraus: Sonja Hagen und Andreas Wukics-Hagen. Online-Marketing aus Wien.", body, "ueber-uns.html")


# ---------------------------------------------------------------- Kontakt
def kontakt():
    body = f'''
<section class="hero"><div class="w">
  <div class="meta"><p class="eyebrow">Kontakt / Persönlich. Direkt. Unverbindlich.</p><p class="eyebrow">Online-Marketing · Wien</p></div>
  <div class="grid">
    <div><p class="eyebrow gold kick">Kommen wir ins Gespräch.</p>
      <h1 class="mega">Was haben<br>Sie <span class="it">vor?</span></h1></div>
    <div style="border-top:1px solid #3a4760;padding-top:24px"><p class="txt s" style="margin-top:0">Sie möchten neue Kunden erreichen, Ihre Werbung verbessern oder haben Fragen? Erzählen Sie uns kurz, worum es geht. Wir melden uns persönlich bei Ihnen.</p>
      {btn("Unverbindlich anfragen", "mailto:" + MAIL)}</div>
  </div>
  {hero_bar(["AI Ads", "Google Ads", "Social Ads"])}
</div></section>

<section class="sec"><div class="w">
  {head3("01 / Direkter Kontakt", 'Kurze Wege.<br><span class="it">Klare Antworten.</span>', '<span class="muted">Sie erreichen uns per E-Mail oder telefonisch. Gemeinsam klären wir Ihr Anliegen und wie wir Sie unterstützen können.</span>')}
  <div class="cols3 kcols rv">
    <div><div class="n">{ic("mail")}<span class="ar">{AR}</span></div><p class="lab">01 / E-Mail</p><a class="val" href="mailto:{MAIL}">kontakt@<br>digitalvoraus.com</a><p class="m">Schreiben Sie uns Ihr Anliegen. Wir antworten so rasch wie möglich.</p></div>
    <div><div class="n">{ic("phone")}<span class="ar">{AR}</span></div><p class="lab">02 / Telefon</p><a class="val" href="{TEL_HREF}">+43 699<br>126 021 84</a><p class="m">Rufen Sie uns an, wenn Sie Fragen haben oder einen Gesprächstermin vereinbaren möchten.</p></div>
    <div><div class="n">{ic("pin")}<span class="ar">{AR}</span></div><p class="lab">03 / Standort</p><p class="val">Wien,<br>Österreich</p><p class="m">Wir betreuen Unternehmen in Österreich und Deutschland – persönlich und digital.</p></div>
  </div>
</div></section>

<section class="sec sky"><div class="w">
  {head3("02 / Ihre<br>Ansprechpartner:innen", 'Gemeinsam voraus.<br><span class="it">Strategie und Daten.</span>', "Kurze Wege, persönliche Ansprechpartner:innen und Erfahrung, die sich ergänzt.")}
  {team("01 / Strategie", "Online-Marketing Managerin",
        "Ihre Ansprechpartnerin für die Planung, Einrichtung und laufende Betreuung Ihrer Kampagnen – mit über 22 Jahren Erfahrung im Online-Marketing.",
        "02 / Daten", "Erfolgsmessung &amp; Auswertung",
        "Ihr Ansprechpartner für die Einrichtung, Erfolgsmessung und verständliche Auswertungen. Er kümmert sich darum, dass die Ergebnisse Ihrer Kampagnen zuverlässig erfasst werden.")}
  <div class="kask rv"><p>Sie wissen noch nicht, welche Werbung zu Ihrem Unternehmen passt? Wir besprechen Ihre Wünsche und beraten Sie zu den Möglichkeiten.</p><a href="mailto:{MAIL}">Unverbindlich anfragen {AR}</a></div>
</div></section>

<section class="sec white"><div class="w firm">
  <div class="rv"><p class="eyebrow">03 / Unternehmen</p><h2 class="h2" style="margin-top:30px">Digital gedacht.<br><span class="it">Persönlich betreut.</span></h2></div>
  <div class="co rv"><b>MD / MEDIADESIGNERIN e.U.</b>Wien, Österreich</div>
  <div class="lk rv"><a href="mailto:{MAIL}">{MAIL} {AR_THIN}</a><a href="index.html">www.digitalvoraus.com {AR_THIN}</a></div>
</div></section>

{cta("04 / Der nächste Schritt", "Lernen wir", "uns kennen.", "Schreiben Sie uns kurz, worum es geht. Wir freuen uns darauf,<br>Sie und Ihr Unternehmen kennenzulernen.", "Kontakt aufnehmen", "mailto:" + MAIL)}'''
    page("kontakt.html", "Kontakt - digital voraus",
         f"Kontakt zu digital voraus: {MAIL}, {TEL}. Online-Marketing aus Wien.", body)


# ---------------------------------------------------------------- Rechtliches
def legal_hero(word, sub):
    return f'''<section class="hero legal-hero"><div class="w">
  <div class="meta"><p class="eyebrow">digital voraus / Rechtliches</p><p class="eyebrow">Stand: September 2026</p></div>
  <div style="padding:70px 0 60px"><p class="eyebrow gold kick">Transparent. Vollständig. Klar.</p>
    <h1 class="mega">{word}<i></i></h1><p class="txt s" style="margin:20px 0 0">{sub}</p></div>
</div></section>'''


def dl(title, rows, co=None):
    r = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    c = f'<p class="co">{co}</p>' if co else ""
    return f'<div class="dl rv"><h3>{title}</h3>{c}<dl>{r}</dl></div>'


def impressum():
    body = legal_hero("Impressum", "Informationen gemäß § 5 E-Commerce-Gesetz, § 14 Unternehmensgesetzbuch<br>und § 25 Mediengesetz.") + f'''
<section class="sec"><div class="w imp">
  <aside class="rv"><p class="eyebrow">01 / Medieninhaber</p><h2 class="h2" style="margin-top:20px">Wer hinter<br><span class="it">digital voraus</span><br>steht.</h2>
    <p>digital voraus ist ein Geschäftsauftritt von<br>MD/Mediadesignerin e.U.</p></aside>
  <div>
    {dl("Unternehmen", [("Inhaberin", "Sonja Hagen"), ("Rechtsform", "Eingetragenes Einzelunternehmen"), ("Anschrift und Sitz", "Hasnerstraße 124A/5/18<br>1160 Wien, Österreich")], "MD/Mediadesignerin e. U.")}
    {dl("Kontakt", [("Telefon", f'<a href="{TEL_HREF}">{TEL}</a>'), ("Email", f'<a href="mailto:{MAIL}">{MAIL}</a>'), ("Webseite", '<a href="index.html">www.digitalvoraus.com</a>')])}
    {dl("Firmenbuch &amp; Steuern", [("Firmenbuchnummer", "FN 340354x"), ("Firmengericht", "Handelsgericht Wien"), ("UID-Nummer", "ATU056449613")])}
    {dl("Gewerbe &amp; Berufsrecht", [("Unternehmensgegenstand", "Multimedia-Agentur / Online-Marketing"), ("GISA-Zahl", "268 18641"), ("Kammerzugehörigkeit", "Mitglied der Wirtschaftskammer Wien. Fachgruppe Werbung und Marktkommunikation"), ("Aufsichtsbehörde", "Magistratisches Bezirksamt für den 15. und 16. Bezirk"), ("Berufsrecht", 'Gewerbeordnung abrufbar im <a href="https://www.ris.bka.gv.at">Rechtsinformationssystem des Bundes</a>')])}
    {dl("Offenlegung nach § 25 Mediengesetz", [("Medieninhaberin", "Sonja Hagen"), ("Unternehmensgegenstand", "Multimedia-Agentur / Online-Marketing"), ("Grundlegende Richtung", "Mitglied der Wirtschaftskammer Wien. Fachgruppe Werbung und Marktkommunikation")])}
    {dl("Webseite", [("Konzeption &amp; Design", "digital voraus / MD/Mediadesignerin e.U."), ("Technische Umsetzung", "digital voraus")])}
  </div>
</div></section>'''
    page("impressum.html", "Impressum - digital voraus", "Impressum von digital voraus / MD/Mediadesignerin e.U., Wien.", body)


def datenschutz():
    toc = [("01-Allgemein", "01 Datenschutz auf einen Blick"), ("02-Hosting", "02 Hosting"),
           ("03-AllgemeineHinweiseundPflichtinformationen", "03 Hinweise und Pflicht­informationen"),
           ("04-Datenerfassung", "04 Datenerfassung auf dieser Webseite"), ("05-Analysetools", "05 Analyse-Tools und Werbung"),
           ("06-PluginsundTools", "06 Plugins und Tools"), ("07-Audio-undVideokonferenzen", "07 Audio-und Videokonferenzen"),
           ("08-Konferenz-Tools", "08 Konferenz-Tools")]
    inhalt = (ROOT / "src" / "datenschutz-inhalt.html").read_text(encoding="utf-8")
    body = legal_hero("Datenschutz", "Datenschutzerklärung und Cookie-Richtlinie") + f'''
<section class="sec"><div class="w ds">
  <nav aria-label="Inhalt"><b>Inhalt</b>{"".join(f'<a href="#{a}">{t}</a>' for a, t in toc)}</nav>
  <article>
{inhalt}  </article>
</div></section>'''
    page("datenschutz.html", "Datenschutz - digital voraus", "Datenschutzerklärung und Cookie-Richtlinie von digital voraus.", body)


if __name__ == "__main__":
    for f in (home, ai, google, social, ueber, kontakt, impressum, datenschutz):
        f()
    print("fertig:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))
