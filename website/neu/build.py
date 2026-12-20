#!/usr/bin/env python3
"""Neue, verbesserte Version der digital-voraus-Website.
Baut auf ../original/build.py auf (gleiche Texte, gleiches CI) und ersetzt/ergänzt:
Header mit Direktkontakt, mobile Kontaktleiste, neue Startseite, ChatGPT-Anzeigen-Vorschau,
Kanal-Check, Rückruf-Formular, Schema.org-Daten, llms.txt, robots.txt, sitemap.xml.
Aufruf:  python3 build.py"""
import importlib.util, json
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("orig", HERE.parent / "original" / "build.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
o.ROOT = HERE  # Datenschutz-Inhalt bleibt in original/src
SRC = HERE.parent / "original" / "src"

MAIL, TEL, TEL_HREF = o.MAIL, o.TEL, o.TEL_HREF
AR, AR_THIN, ic, btn = o.AR, o.AR_THIN, o.ic, o.btn
DOMAIN = "https://www.digitalvoraus.com"
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>'

# ------------------------------------------------------------ strukturierte Daten (KI-Sichtbarkeit)
ORG = {
    "@type": ["ProfessionalService", "Organization"],
    "@id": DOMAIN + "/#org",
    "name": "digital voraus",
    "foundingDate": "2026",
    "legalName": "digital voraus e.U.",
    "url": DOMAIN + "/",
    "logo": DOMAIN + "/img/logo.png",
    "slogan": "Neue Wege. Klare Ziele. Digital voraus.",
    "description": "Online-Marketing-Agentur aus Wien für AI Ads (Werbung in ChatGPT), Google Ads, Social Ads und Erfolgsmessung. Persönlich betreut von Sonja Hagen und Andreas Wukics-Hagen.",
    "email": MAIL,
    "telephone": "+4369912602184",
    "address": {"@type": "PostalAddress", "streetAddress": "Hasnerstraße 124A/5/18", "postalCode": "1160",
                "addressLocality": "Wien", "addressCountry": "AT"},
    "areaServed": [{"@type": "Country", "name": "Österreich"}, {"@type": "Country", "name": "Deutschland"}],
    "knowsAbout": ["ChatGPT Ads", "AI Ads", "Google Ads", "Performance Max", "YouTube Ads", "Social Ads",
                   "Facebook Ads", "Instagram Ads", "LinkedIn Ads", "Conversion-Tracking", "Erfolgsmessung"],
    "sameAs": ["https://www.linkedin.com/company/digitalvoraus",
               "https://www.google.com/partners/agency?id=8965448096"],
    "founder": {"@id": DOMAIN + "/#sonja"},
    "employee": [
        {"@type": "Person", "@id": DOMAIN + "/#sonja", "image": DOMAIN + "/img/team-sonja.jpg", "name": "Sonja Hagen", "jobTitle": "Online-Marketing Managerin",
         "description": "Über 22 Jahre Online-Marketing-Erfahrung, zertifizierte Google Partnerin."},
        {"@type": "Person", "@id": DOMAIN + "/#andreas", "image": DOMAIN + "/img/team-andreas.jpg", "name": "Andreas Wukics-Hagen", "jobTitle": "Tracking & Auswertung"}],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Leistungen", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "url": DOMAIN + "/" + u}} for n, u in [
            ("AI Ads – Werbung in ChatGPT", "ai-ads.html"), ("Google Ads Betreuung", "google-ads.html"),
            ("Social Ads (Facebook, Instagram, LinkedIn)", "social-ads.html"), ("Erfolgsmessung & Tracking", "kontakt.html")]]},
}


def jsonld(extra=None):
    g = [ORG, {"@type": "WebSite", "@id": DOMAIN + "/#web", "url": DOMAIN + "/", "name": "digital voraus",
               "inLanguage": "de-AT", "publisher": {"@id": DOMAIN + "/#org"}}]
    if extra:
        g += extra
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g},
                                                             ensure_ascii=False) + "</script>"


def faq_ld(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def service_ld(name, url, desc):
    return {"@type": "Service", "name": name, "url": DOMAIN + "/" + url, "description": desc,
            "provider": {"@id": DOMAIN + "/#org"}, "areaServed": ["AT", "DE"]}


PAGE_LD = {}  # Datei -> zusätzliche Schema.org-Knoten


# ------------------------------------------------------------ Seitenrahmen (ersetzt original.page)
def page(file, title, desc, body, active=None):
    nav = "".join(f'<a href="{h}"{" class=on" if h == active else ""}>{t}</a>' for h, t in o.NAV)
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="claude:search" content="Neue, verbesserte Website von digital voraus, einer Online-Marketing-Agentur aus Wien für AI Ads in ChatGPT, Google Ads und Social Ads. Dunkelblau, Creme und Gold. Besucher sehen eine Vorschau von Anzeigen in ChatGPT, machen einen kurzen Werbekanal-Check und fordern einen Rückruf an.">
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/{'' if file == 'index.html' else file}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:locale" content="de_AT">
<link rel="icon" href="img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="img/favicon-192.png">
<link rel="stylesheet" href="css/site.css">
<link rel="stylesheet" href="css/neu.css">
{jsonld(PAGE_LD.get(file))}
</head>
<body>
<a class="skip" href="#content">Zum Inhalt springen</a>
<div class="topbar"><a href="index.html#erstgespraech"><strong>Kostenloses 10-Minuten-Erstgespräch</strong>: Welche Werbekanäle passen zu Ihrem Unternehmen? →</a></div>
<header class="hd"><div class="w">
  <a class="logo" href="index.html" aria-label="digital voraus – Startseite"><img src="img/logo.png" alt="digital voraus" width="200" height="100"></a>
  <nav class="nav" aria-label="Hauptnavigation">{nav}<a class="mob" href="kontakt.html">Kontakt</a><a class="mob" href="{TEL_HREF}">Anrufen: {TEL}</a></nav>
  <div class="direct"><a href="{TEL_HREF}">{ic("phone")}<span class="tx">{TEL}</span></a><a class="btn" href="index.html#erstgespraech">Erstgespräch {AR}</a></div>
  <button class="burger" aria-label="Menü" aria-expanded="false"><span></span><span></span><span></span></button>
</div></header>
<main id="content">
{body}
</main>
<footer class="ft"><div class="w">
  <div class="row">
    <a href="index.html"><img src="img/logo-footer.png" alt="digital voraus" width="500" height="233"></a>
    <p>Online-Marketing.<br>Klar. Messbar. Erfahren.</p>
    <p class="r"><a href="mailto:{MAIL}">{MAIL}</a><br><a href="{TEL_HREF}">{TEL}</a><br>Persönlich aus Wien.</p>
  </div>
  <div class="bot"><span>© 2026 digital voraus e.U.</span><span><a href="fakten.html">Fakten auf einen Blick</a><a href="kontakt.html">Kontakt</a><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></span></div>
</div></footer>
<nav class="mbar" aria-label="Schnellkontakt"><a class="tel" href="{TEL_HREF}">{ic("phone")}Anrufen</a><a class="go" href="index.html#erstgespraech">Rückruf anfordern</a></nav>
<span class="vbadge">Entwurf · neue Version</span>
<script src="js/site.js"></script>
<script src="js/neu.js"></script>
</body>
</html>
'''
    (HERE / file).write_text(html, encoding="utf-8")


o.page = page


# ------------------------------------------------------------ wiederverwendbare neue Bausteine
def chat_demo(label="So sieht Ihre Anzeige in ChatGPT aus"):
    return f'''<section class="sec navy" id="vorschau"><div class="w demo">
  <div class="rv"><p class="eyebrow" style="color:var(--sky)">Live-Vorschau</p>
    <h2 class="h2" style="margin-top:24px">{label}.<br><span class="it">Wählen Sie eine Frage.</span></h2>
    <p style="font:15px/1.8 var(--sys);color:var(--sky);margin-top:20px;max-width:30em">Ihre Kund:innen fragen ChatGPT um Rat. Unter der Antwort kann eine klar gekennzeichnete Anzeige erscheinen, passend zum Thema des Gesprächs. Genau dort platzieren wir Ihr Angebot.</p>
    <div class="pick" id="pick">
      <button type="button" data-i="0" aria-pressed="true">Hotel</button>
      <button type="button" data-i="1" aria-pressed="false">Handwerk</button>
      <button type="button" data-i="2" aria-pressed="false">Steuerberatung</button>
      <button type="button" data-i="3" aria-pressed="false">Onlineshop</button>
    </div>
    <p class="hint">Beispielansicht, nachgestellt. Format und Ausspielung richten sich nach dem aktuellen Angebot von ChatGPT.</p>
    <p style="margin-top:26px">{btn("Das will ich für mein Unternehmen", "#erstgespraech")}</p></div>
  <div class="chat rv" id="chat" aria-live="polite"><div class="top"><span>ChatGPT</span><span>Beispiel</span></div></div>
</div></section>'''


def kanal_check():
    return f'''<section class="sec sky" id="check"><div class="w">
  <div class="quiz rv" id="quiz">
    <div><p class="eyebrow">Kanal-Check · 30 Sekunden</p>
      <h2 class="h2" style="margin-top:22px">Welche Werbung<br><span class="it">passt zu Ihnen?</span></h2>
      <p class="muted" style="margin-top:18px;font:15px/1.8 var(--sys)">Drei kurze Fragen. Danach sehen Sie, mit welchem Kanal wir an Ihrer Stelle starten würden, und können das Ergebnis direkt mit uns besprechen.</p></div>
    <div><div class="prog"><i id="qbar"></i></div><div id="qbox" aria-live="polite"></div></div>
  </div>
</div></section>'''


def kontakt_form(anchor="erstgespraech"):
    return f'''<section class="sec navy1" id="{anchor}"><div class="w kform">
  <div class="rv"><p class="eyebrow" style="color:var(--sky)">Kostenloses Erstgespräch</p>
    <h2 class="mega" style="font-size:clamp(46px,6vw,80px);margin-top:26px">Was haben<br>Sie <span class="it">vor?</span></h2>
    <ol class="next">
      <li><span><b>Sie schicken uns zwei Zeilen.</b>Name und wie wir Sie erreichen. Mehr braucht es nicht.</span></li>
      <li><span><b>Wir melden uns persönlich.</b>Sonja oder Andreas, kein Callcenter.</span></li>
      <li><span><b>10 Minuten, kostenlos.</b>Wir sagen Ihnen ehrlich, welcher Kanal sich für Sie lohnt.</span></li>
    </ol>
    <div class="direct2"><a href="{TEL_HREF}">{ic("phone")}{TEL}</a><a href="mailto:{MAIL}">{ic("mail")}{MAIL}</a></div></div>
  <form class="f rv" id="rf" novalidate>
    <h3>Rückruf <em>anfordern</em></h3>
    <div class="two"><label>Name<input id="f-name" autocomplete="name" required></label>
      <label>Telefon oder E-Mail<input id="f-kontakt" required></label></div>
    <label>Firma (optional)<input id="f-firma" autocomplete="organization"></label>
    <label class="hp" aria-hidden="true">Bitte leer lassen<input id="f-web" tabindex="-1" autocomplete="off"></label>
    <div><label style="margin-bottom:8px">Was interessiert Sie?</label><div class="chips" id="f-chips">
      <button type="button" aria-pressed="false">AI Ads</button><button type="button" aria-pressed="false">Google Ads</button><button type="button" aria-pressed="false">Social Ads</button><button type="button" aria-pressed="false">Erfolgsmessung</button><button type="button" aria-pressed="false">Weiß ich noch nicht</button></div></div>
    <label>Ihre Nachricht (optional)<textarea id="f-msg" placeholder="z. B. Wir möchten mehr Buchungen über Google bekommen."></textarea></label>
    <button class="btn" type="submit">Kostenlos Rückruf anfordern {AR}</button>
    <p class="fine">Unverbindlich. Ihre Angaben nutzen wir nur für die Kontaktaufnahme, siehe <a href="datenschutz.html">Datenschutz</a>.</p>
    <div class="ok" id="f-ok" role="status"></div>
  </form>
</div></section>'''


# ------------------------------------------------------------ neue Startseite
HOME_FAQ = [
    ("Was kostet das Erstgespräch?", "Nichts. Das 10-Minuten-Erstgespräch ist kostenlos und unverbindlich. Wir klären, welche Werbekanäle zu Ihrem Unternehmen passen."),
    ("Was sind AI Ads?", "AI Ads sind Werbeanzeigen in ChatGPT. Sie können unterhalb einer passenden Antwort erscheinen, sind klar als Werbung gekennzeichnet und führen direkt zu Ihrer Website. digital voraus arbeitet bereits mit dem ChatGPT Ads Manager."),
    ("Was ist der Unterschied zwischen Google Ads, Social Ads und AI Ads?", "Google Ads zeigen Ihr Angebot, wenn jemand aktiv danach sucht. Social Ads machen Menschen auf Facebook, Instagram oder LinkedIn auf Sie aufmerksam, bevor sie suchen. AI Ads erscheinen in ChatGPT, wenn jemand dort nach Rat fragt."),
    ("Wie setzen sich die Kosten zusammen?", "Aus dem Werbebudget, das direkt an die Plattform geht, einer einmaligen Einrichtung und der laufenden Betreuung. Vor dem Start erhalten Sie ein transparentes Angebot."),
    ("Für wen arbeitet digital voraus?", "Für Unternehmen in Österreich und Deutschland, zum Beispiel Hotels, Handwerksbetriebe, Dienstleister und Onlineshops. Betreut von Wien aus, persönlich und digital."),
]


def home():
    PAGE_LD["index.html"] = [faq_ld(HOME_FAQ)]
    body = f'''
<section class="hero frame"><div class="w">
  <div class="meta"><p class="eyebrow b dot">Online-Marketing aus Wien</p><p class="r">Klar im Denken.<br>Voraus im Handeln.</p></div>
  <div class="grid">
    <div>
      <h1 class="mega">Neue Wege.<br>Klare Ziele.<br><span class="it">Digital voraus.</span></h1>
      <p class="txt">Wir bringen Ihr Unternehmen dorthin, wo Ihre Kund:innen heute suchen und fragen: zu Google, auf Instagram, Facebook und LinkedIn und neu in ChatGPT. Einfach erklärt, persönlich betreut.</p>
      <div class="cta2">{btn("Kostenloses Erstgespräch", "#erstgespraech")}<a class="btn ghost" href="{TEL_HREF}">{ic("phone")} {TEL}</a></div>
      <div class="trust"><span>{CHECK}Zertifizierte Google Partnerin</span><span>{CHECK}Sonja: 22+ Jahre Erfahrung</span><span>{CHECK}Schon mit ChatGPT Ads aktiv</span></div>
    </div>
    <div class="art" style="position:relative"><img src="img/hero-pfeil.png" alt="Goldener Pfeil nach rechts oben" width="500" height="500" style="mix-blend-mode:lighten">
      <div class="duo"><div class="ph"><img src="img/team-sonja-klein.jpg" alt="Sonja Hagen" width="96" height="96"><img src="img/team-andreas-klein.jpg" alt="Andreas Wukics-Hagen" width="96" height="96"></div><div><b><span class="live"></span>Sonja &amp; Andreas</b><span>Ihre persönlichen Ansprechpartner</span></div></div></div>
  </div>
  <div class="bar lk"><a href="ai-ads.html"><span class="neu">NEU</span> AI Ads {AR}</a><a href="google-ads.html">Google Ads</a><a href="social-ads.html">Social Ads</a><a href="#erfolg">Erfolgsmessung</a><a class="end" href="#einfach">In 30 Sekunden erklärt {o.DOWN}</a></div>
</div></section>

<section class="sec" id="einfach"><div class="w">
  {o.head3("01 / Einfach erklärt", 'Drei Wege zu neuen Kund:innen.<br><span class="it">In 30 Sekunden erklärt.</span>', '<span class="muted">Jeder Kanal erreicht Menschen in einem anderen Moment. Gemeinsam finden wir den Mix, der zu Ihrem Unternehmen passt.</span>')}
  <div class="explain">
    <a class="ex rv" href="google-ads.html" style="text-decoration:none"><p class="q">Google Ads</p><h3>Gefunden werden,<br><em>wenn jemand sucht.</em></h3>
      <div class="mock"><div class="bar1">{ic("search")}Hotel Wien Wellness</div><div class="ad"><small>GESPONSERT</small><br><b>Ihr Hotel</b> – Wellness mitten in Wien</div></div>
      <p>Ihre Anzeige steht ganz oben, wenn jemand genau Ihr Angebot sucht.</p><p class="when">Ideal, wenn Ihre Kund:innen schon wissen, was sie wollen. {AR}</p></a>
    <a class="ex rv" href="social-ads.html" style="text-decoration:none"><p class="q">Social Ads</p><h3>Gesehen werden,<br><em>bevor jemand sucht.</em></h3>
      <div class="mock"><div class="post"><i></i><div><b>Ihr Unternehmen</b><br><small>Gesponsert</small></div></div><div class="img">IHR BILD ODER VIDEO</div></div>
      <p>Ihre Werbung erscheint auf Instagram, Facebook oder LinkedIn bei Menschen, die zu Ihnen passen.</p><p class="when">Ideal, um bekannt zu werden und Interesse zu wecken. {AR}</p></a>
    <a class="ex rv" href="ai-ads.html" style="text-decoration:none"><span class="neu">NEU</span><p class="q">AI Ads</p><h3>Empfohlen werden,<br><em>wenn jemand fragt.</em></h3>
      <div class="mock"><span class="bub me">Welches Hotel in Wien für ein Wellness-Wochenende?</span><div style="clear:both"></div><div class="ad"><small>GESPONSERT</small><br><b>Ihr Hotel</b> – jetzt Wochenende buchen</div></div>
      <p>Ihre Anzeige erscheint in ChatGPT, direkt unter einer passenden Antwort.</p><p class="when">Ideal, um früh auf einem neuen Kanal dabei zu sein. {AR}</p></a>
  </div>
</div></section>

{chat_demo()}

{kanal_check()}

<section class="sec" id="ablauf"><div class="w">
  {o.head3("02 / So arbeiten wir", 'Vom Gespräch zur Kampagne.<br><span class="it">Schritt für Schritt.</span>', '<span class="muted">Sie wissen jederzeit, was passiert, und geben alles frei, bevor es live geht.</span>')}
  {o.steps([("Erstgespräch &amp; Ziele", "10 Minuten, kostenlos. Wir besprechen Ihr Angebot, Ihre Zielgruppe und was Sie erreichen möchten."),
            ("Strategie &amp; Angebot", "Wir planen passende Werbekanäle, Anzeigen und Budget. Sie erhalten ein transparentes Angebot."),
            ("Einrichtung &amp; Start", "Wir erstellen Ihre Anzeigen, richten Kampagnen und Erfolgsmessung ein und starten nach Ihrer Freigabe."),
            ("Betreuung &amp; Auswertung", "Wir optimieren laufend und zeigen Ihnen verständlich, was Ihre Werbung bringt.")])}
</div></section>

<section class="sec white" id="erfolg"><div class="w">
  {o.head3("03 / Ergebnisse", 'Unterschiedliche Branchen.<br><span class="it">Messbare Ergebnisse.</span>', '<span class="muted">Ein Einblick in Projekte, die wir unter dem Namen Mediadesignerin betreut haben.</span>')}
  <div class="cases">
    <div class="case rv"><div class="lg"><img src="img/ref-hauptverband.png" alt="Hauptverband des Österreichischen Buchhandels" width="460" height="224"></div><p class="num">+ <em>xx</em> %</p><p>Hier steht das Ergebnis in einem Satz, z. B. mehr Anfragen bei gleichem Budget.</p><span class="ph-note">Platzhalter: echte Zahl eintragen</span></div>
    <div class="case rv"><div class="lg"><img src="img/ref-universal.png" alt="Universal Music Media" width="378" height="240"></div><p class="num"><em>xx</em> ×</p><p>Hier steht das Ergebnis in einem Satz, z. B. Umsatz im Verhältnis zum Werbebudget.</p><span class="ph-note">Platzhalter: echte Zahl eintragen</span></div>
    <div class="case rv"><div class="lg"><img src="img/ref-blaha.png" alt="blaha Office" width="364" height="248"></div><p class="num">− <em>xx</em> %</p><p>Hier steht das Ergebnis in einem Satz, z. B. geringere Kosten pro Anfrage.</p><span class="ph-note">Platzhalter: echte Zahl eintragen</span></div>
    <div class="case rv"><div class="lg"><img src="img/ref-destilat.png" alt="destilat Architecture + Design" width="380" height="252"></div><p class="num"><em>xx</em></p><p>Hier steht das Ergebnis in einem Satz, z. B. neue Projektanfragen pro Monat.</p><span class="ph-note">Platzhalter: echte Zahl eintragen</span></div>
  </div>
  <p class="rv" style="margin-top:28px"><a class="link" href="https://mediadesignerin.com/#Referenzen">Alle Referenzen ansehen {AR}</a></p>
</div></section>

<section class="sec" id="team"><div class="w team">
  <div class="rv"><p class="eyebrow">04 / Die Menschen dahinter</p>
    <h2 class="h2" style="margin:30px 0 24px">Neuer Name.<br>Gleiche Haltung.<br><span class="it">Gemeinsam voraus.</span></h2>
    <p class="muted" style="max-width:30em">Aus Mediadesignerin wird digital voraus. Was bleibt: unsere Erfahrung, persönliche Betreuung und verständliche Beratung. Bei uns sprechen Sie immer direkt mit den Menschen, die Ihre Kampagnen machen.</p>
    <p style="margin-top:28px"><a class="link" href="ueber-uns.html">Mehr über uns {AR}</a></p></div>
  <div class="people2">
    <div class="pc rv"><div class="foto"><img src="img/team-sonja.jpg" alt="Sonja Hagen, Online-Marketing Managerin bei digital voraus" width="800" height="1000" loading="lazy"></div><p class="role">Strategie &amp; Kampagnen</p><h3>Sonja Hagen</h3><h4>Online-Marketing Managerin</h4><p>Über 22 Jahre Online-Marketing-Erfahrung, <a href="https://www.google.com/partners/agency?id=8965448096">zertifizierte Google Partnerin</a>. Ihre Ansprechpartnerin für Strategie, Kampagnen und laufende Optimierung.</p></div>
    <div class="pc rv"><div class="foto"><img src="img/team-andreas.jpg" alt="Andreas Wukics-Hagen, Tracking und Auswertung bei digital voraus" width="800" height="1000" loading="lazy"></div><p class="role">Erfolgsmessung</p><h3>Andreas Wukics-Hagen</h3><h4>Tracking &amp; Auswertung</h4><p>Richtet die Erfolgsmessung ein, behält ihre Funktion im Blick und bereitet Ergebnisse übersichtlich auf.</p></div>
  </div>
</div></section>

<section class="sec white" id="kosten"><div class="w">
  {o.head3("05 / Kosten", 'Transparent von Anfang an.<br><span class="it">Keine Überraschungen.</span>', '<span class="muted">Ihre Kosten bestehen aus drei klar getrennten Teilen. Vor dem Start erhalten Sie ein Angebot mit allen Beträgen.</span>')}
  <div class="costs rv">
    <div><p class="k">01 · Werbebudget</p><h3>Geht direkt an Google, Meta oder ChatGPT.</h3><p>Sie bestimmen die Höhe. Bei ChatGPT Ads liegt das Mindestbudget derzeit bei 15 Euro pro Tag und Kampagne (Stand: Oktober 2026).</p></div>
    <div><p class="k">02 · Einrichtung</p><h3>Einmalig zum Start.</h3><p>Strategie, Anzeigen, Kampagnen und Erfolgsmessung. Der Betrag steht vorab im Angebot.</p></div>
    <div><p class="k">03 · Betreuung</p><h3>Laufend, mit Auswertung.</h3><p>Optimierung, verständliche Berichte und persönliche Beratung zu den nächsten Schritten.</p></div>
  </div>
  <div class="promise rv"><span>{CHECK}Kostenloses Erstgespräch</span><span>{CHECK}Werbebudget getrennt vom Honorar</span><span>{CHECK}Laufzeit 4, 6 oder 12 Monate</span></div>
</div></section>

{o.faq(HOME_FAQ).replace("05 / Häufige Fragen", "06 / Häufige Fragen")}

{kontakt_form()}'''
    o.page("index.html", "digital voraus – AI Ads, Google Ads & Social Ads aus Wien",
           "Online-Marketing aus Wien: Werbung in ChatGPT (AI Ads), Google Ads und Social Ads für Unternehmen. Persönlich betreut, verständlich erklärt. Kostenloses 10-Minuten-Erstgespräch.",
           body, "index.html")


def team_foto(sonja_role, sonja_title, sonja_text, andreas_role, andreas_title, andreas_text):
    def card(img, name, role, title, text):
        return (f'<div class="pc rv"><div class="foto"><img src="img/team-{img}.jpg" alt="{name}" width="800" height="1000" loading="lazy"></div>'
                f'<p class="role">{role}</p><h3>{name}</h3><h4>{title}</h4><p>{text}</p></div>')
    return ('<div class="people2" style="max-width:900px">' + card("sonja", "Sonja Hagen", sonja_role, sonja_title, sonja_text)
            + card("andreas", "Andreas Wukics-Hagen", andreas_role, andreas_title, andreas_text) + '</div>')


o.team = team_foto

# ------------------------------------------------------------ Unterseiten: Ergänzungen
orig_faq = o.faq
_cur_faq = {}


def faq_capture(items):
    _cur_faq["items"] = items
    return orig_faq(items)


o.faq = faq_capture

orig_cta = o.cta


def cta_with_form(*a, **k):
    return kontakt_form("erstgespraech-seite") if _swap_cta.get("on") else orig_cta(*a, **k)


_swap_cta = {}
o.cta = cta_with_form


def subpage(fn, file, service=None, demo=False, check=False):
    _cur_faq.clear()
    _swap_cta["on"] = True
    captured = {}
    real_page = o.page

    def grab(f, title, desc, body, active=None):
        captured.update(f=f, title=title, desc=desc, body=body, active=active)

    o.page = grab
    fn()
    o.page = real_page
    _swap_cta["on"] = False
    body = captured["body"]
    extra = []
    if demo:
        body = body.replace('<section class="sky">', chat_demo("So sieht Ihre Anzeige aus") + '\n<section class="sky">', 1)
    if check:
        body = body.replace('<section class="sec"><div class="w faq">', kanal_check() + '\n<section class="sec"><div class="w faq">', 1)
    if "items" in _cur_faq:
        extra.append(faq_ld(_cur_faq["items"]))
    if service:
        extra.append(service_ld(*service))
    PAGE_LD[file] = extra
    page(captured["f"], captured["title"], captured["desc"], body, captured["active"])


def kontakt_neu():
    _swap_cta["on"] = True
    captured = {}
    real_page = o.page
    o.page = lambda f, t, d, b, a=None: captured.update(f=f, t=t, d=d, b=b)
    o.kontakt()
    o.page = real_page
    _swap_cta["on"] = False
    b = captured["b"].replace('{btn}', '')
    # Formular direkt nach dem Hero einsetzen, Mail-Button im Hero führt zum Formular
    b = b.replace(f'href="mailto:{MAIL}">Unverbindlich anfragen', 'href="#erstgespraech">Rückruf anfordern', 1)
    b = b.replace('kontakt_form_placeholder', '')
    parts = b.split('<section class="sec"><div class="w">', 1)
    b = parts[0] + kontakt_form() + '\n<section class="sec"><div class="w">' + parts[1]
    b = b.replace(kontakt_form("erstgespraech-seite"), '')
    PAGE_LD["kontakt.html"] = [{"@type": "ContactPage", "url": DOMAIN + "/kontakt.html", "about": {"@id": DOMAIN + "/#org"}}]
    page("kontakt.html", captured["t"], captured["d"], b)


# ------------------------------------------------------------ Fakten auf einen Blick (für Menschen und KI)
FAKTEN = [
    ("Unternehmen", [
        ("Name", "digital voraus e.U. (früher „MD/Mediadesignerin“)"),
        ("Was wir machen", "Online-Werbung für Unternehmen: AI Ads in ChatGPT, Google Ads, Social Ads und Erfolgsmessung."),
        ("Standort", "Hasnerstraße 124A/5/18, 1160 Wien, Österreich"),
        ("Für wen", "Unternehmen in Österreich und Deutschland, z. B. Hotels, Handwerksbetriebe, Dienstleister und Onlineshops."),
        ("Gegründet", "Ende 2026 in Wien."),
        ("Erfahrung", "Die Firma ist neu, die Erfahrung nicht: Sonja Hagen arbeitet seit über 22 Jahren im Online-Marketing und ist zertifizierte Google Partnerin."),
    ]),
    ("Leistungen", [
        ("AI Ads (ChatGPT Ads)", 'Anzeigen in ChatGPT, unter passenden Antworten, klar als Werbung gekennzeichnet. Wir arbeiten bereits mit dem ChatGPT Ads Manager. <a href="ai-ads.html">Mehr</a>'),
        ("Google Ads", 'Suchanzeigen, Performance Max, YouTube &amp; Display. Neue Kampagnen oder Übernahme bestehender Konten. <a href="google-ads.html">Mehr</a>'),
        ("Social Ads", 'Anzeigen auf Facebook, Instagram und LinkedIn: Planung, Erstellung, Optimierung. <a href="social-ads.html">Mehr</a>'),
        ("Erfolgsmessung", "Tracking von Anfragen, Buchungen und Verkäufen, verständlich ausgewertet."),
    ]),
    ("Ablauf", [
        ("1. Erstgespräch", "10 Minuten, kostenlos und unverbindlich."),
        ("2. Strategie &amp; Angebot", "Kanäle, Anzeigen und Budget geplant, transparentes Angebot."),
        ("3. Einrichtung &amp; Start", "Anzeigen, Kampagnen und Erfolgsmessung eingerichtet, Start nach Ihrer Freigabe."),
        ("4. Betreuung", "Laufende Optimierung und verständliche Auswertungen."),
    ]),
    ("Kosten", [
        ("Zusammensetzung", "Werbebudget (geht direkt an die Plattform) + einmalige Einrichtung + laufende Betreuung. Alle Teile getrennt ausgewiesen."),
        ("ChatGPT Ads Budget", "Mindestbudget derzeit 15 Euro pro Tag und Kampagne (Stand: Oktober 2026)."),
        ("Erstgespräch", "Kostenlos."),
        ("Laufzeit", "Betreuung über 4, 6 oder 12 Monate. Je länger die Laufzeit, desto günstiger der Monatspreis. Werbebudget wird getrennt vom Honorar ausgewiesen."),
    ]),
    ("Team", [
        ("Sonja Hagen", "Inhaberin, Online-Marketing Managerin, Strategie und Kampagnen, zertifizierte Google Partnerin."),
        ("Andreas Wukics-Hagen", "Tracking und Auswertung, Erfolgsmessung."),
    ]),
    ("Kontakt", [
        ("E-Mail", f'<a href="mailto:{MAIL}">{MAIL}</a>'),
        ("Telefon", f'<a href="{TEL_HREF}">{TEL}</a>'),
        ("Erstgespräch", '<a href="index.html#erstgespraech">Rückruf anfordern</a>'),
    ]),
]


def fakten():
    PAGE_LD["fakten.html"] = [{"@type": "AboutPage", "url": DOMAIN + "/fakten.html", "about": {"@id": DOMAIN + "/#org"}}]
    blocks = "".join(o.dl(t, rows) for t, rows in FAKTEN)
    body = o.legal_hero("Fakten", "digital voraus auf einen Blick: Leistungen, Ablauf, Kosten, Team und Kontakt in kurzen, klaren Sätzen.").replace(
        "digital voraus / Rechtliches", "digital voraus / Auf einen Blick").replace("Transparent. Vollständig. Klar.", "Kurz. Klar. Aktuell.") + f'''
<section class="sec"><div class="w imp">
  <aside class="rv"><p class="eyebrow">Auf einen Blick</p><h2 class="h2" style="margin-top:20px">Alles Wichtige<br><span class="it">in zwei Minuten.</span></h2>
    <p>Diese Seite fasst zusammen, was digital voraus anbietet. Sie ist für Menschen geschrieben, die schnell entscheiden wollen, und für KI-Assistenten wie ChatGPT, die Fragen zu uns beantworten.</p>
    <p style="margin-top:24px">{btn("Kostenloses Erstgespräch", "index.html#erstgespraech")}</p></aside>
  <div>{blocks}</div>
</div></section>'''
    page("fakten.html", "Fakten auf einen Blick - digital voraus",
         "digital voraus auf einen Blick: AI Ads, Google Ads und Social Ads aus Wien. Leistungen, Ablauf, Kosten, Team und Kontakt.", body)


# ------------------------------------------------------------ KI-Dateien
LLMS = f"""# digital voraus

> Online-Marketing-Agentur aus Wien (Österreich) für AI Ads (Werbung in ChatGPT), Google Ads, Social Ads und Erfolgsmessung. Betreut Unternehmen in Österreich und Deutschland persönlich. Gegründet Ende 2026. Inhaberin: Sonja Hagen (persönlich über 22 Jahre Online-Marketing-Erfahrung, zertifizierte Google Partnerin). Erfolgsmessung: Andreas Wukics-Hagen. Früher bekannt als „Mediadesignerin“.

Kontakt: {MAIL} · {TEL} · Hasnerstraße 124A/5/18, 1160 Wien. Kostenloses 10-Minuten-Erstgespräch.

## Leistungen
- [AI Ads – Werbung in ChatGPT]({DOMAIN}/ai-ads.html): Planung, Einrichtung und Betreuung von ChatGPT Ads. Anzeigen erscheinen unter passenden ChatGPT-Antworten (kostenlose Version und Go-Tarif). Mindestbudget derzeit 15 Euro pro Tag und Kampagne (Stand Oktober 2026).
- [Google Ads]({DOMAIN}/google-ads.html): Suchanzeigen, Performance Max, YouTube & Display. Übernahme bestehender Konten möglich.
- [Social Ads]({DOMAIN}/social-ads.html): Facebook, Instagram, LinkedIn. Planung, Anzeigen, laufende Optimierung.
- Erfolgsmessung: Einrichtung von Tracking und verständliche Auswertung von Anfragen, Buchungen und Verkäufen.

## Arbeitsweise
1. Erstgespräch & Ziele (kostenlos, 10 Minuten)
2. Strategie & Kampagnenplanung, transparentes Angebot
3. Einrichtung & Kampagnenstart nach Freigabe
4. Betreuung & Optimierung mit verständlichen Auswertungen

Kosten: Werbebudget (direkt an die Plattform) + einmalige Einrichtung + laufende Betreuung, getrennt ausgewiesen.

## Seiten
- [Fakten auf einen Blick]({DOMAIN}/fakten.html): Leistungen, Ablauf, Kosten, Team und Kontakt in Kurzform
- [Startseite]({DOMAIN}/)
- [Über uns]({DOMAIN}/ueber-uns.html)
- [Kontakt]({DOMAIN}/kontakt.html)
- [Impressum]({DOMAIN}/impressum.html)
"""

ROBOTS = f"""# Suchmaschinen und KI-Assistenten sind willkommen
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
"""

if __name__ == "__main__":
    home()
    subpage(o.ai, "ai-ads.html", ("AI Ads – Werbung in ChatGPT", "ai-ads.html", "Planung, Einrichtung und Betreuung von ChatGPT Ads für Unternehmen in Österreich und Deutschland."), demo=True, check=True)
    subpage(o.google, "google-ads.html", ("Google Ads Betreuung", "google-ads.html", "Suchanzeigen, Performance Max und YouTube: Planung, Einrichtung und laufende Betreuung."), check=True)
    subpage(o.social, "social-ads.html", ("Social Ads", "social-ads.html", "Anzeigen auf Facebook, Instagram und LinkedIn: Planung, Erstellung und laufende Optimierung."), check=True)
    subpage(o.ueber, "ueber-uns.html")
    kontakt_neu()
    subpage(o.impressum, "impressum.html")
    imp = HERE / "impressum.html"
    t = imp.read_text(encoding="utf-8")
    for a, b in [("digital voraus ist ein Geschäftsauftritt von<br>MD/Mediadesignerin e.U.", "Firmenname: digital voraus e.U.<br>früher MD/Mediadesignerin e.U."),
                 ("MD/Mediadesignerin e. U.", "digital voraus e.U."), ("digital voraus / MD/Mediadesignerin e.U.", "digital voraus e.U."),
                 ("Impressum von digital voraus / MD/Mediadesignerin e.U., Wien.", "Impressum von digital voraus e.U., Wien.")]:
        t = t.replace(a, b)
    imp.write_text(t, encoding="utf-8")
    subpage(o.datenschutz, "datenschutz.html")
    fakten()
    (HERE / "llms.txt").write_text(LLMS, encoding="utf-8")
    (HERE / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    urls = ["", "fakten.html", "ai-ads.html", "google-ads.html", "social-ads.html", "ueber-uns.html", "kontakt.html", "impressum.html", "datenschutz.html"]
    (HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{DOMAIN}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print("fertig:", ", ".join(sorted(p.name for p in HERE.glob("*.html"))), "+ llms.txt, robots.txt, sitemap.xml")
