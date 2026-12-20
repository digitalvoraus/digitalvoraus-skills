"""digital voraus – Variante „MD-Stil“.
Aufbau wie die bisherige Seite mediadesignerin.com (One-Pager mit nummerierten Abschnitten,
Leistungen, Referenzen mit Filter, Über uns, Partner, Kontakt + Unterseiten AI Ads und Workshops),
aber im Look von digital voraus. Aufruf: python3 build.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOMAIN = "https://www.digitalvoraus.com"
MAIL = "kontakt@digitalvoraus.com"
TEL = "+43 699 126 021 84"
TEL_HREF = "tel:004369912602184"

# ------------------------------------------------------------ Icons
AR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'
ICONS = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14a5 5 0 0 1 5.5 5"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>',
    "board": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4"/>',
    "chart": '<path d="M4 20V4M4 20h16"/><path d="m7 15 4-4 3 3 5-6"/>',
    "map": '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "rocket": '<path d="M5 15c-1.5 1.5-2 5-2 5s3.5-.5 5-2"/><path d="M9 15 6.5 12.5C8 7 12 3.5 20 4c.5 8-3 12-8.5 13.5z"/><circle cx="14.5" cy="9.5" r="1.6"/>',
}
def ic(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>'

# ------------------------------------------------------------ Rahmen
NAV_HOME = [("index.html#start", "Home"), ("index.html#leistungen", "Leistungen"), ("index.html#referenzen", "Referenzen"),
            ("index.html#ueber-uns", "Über uns"), ("ai-ads.html", "AI Ads"), ("workshops.html", "Workshops"), ("index.html#kontakt", "Kontakt")]

def page(file, title, desc, body, ld=None, hero=""):
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV_HOME)
    ldtag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/{'' if file == 'index.html' else file}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website">
<link rel="icon" href="img/favicon-32.png" sizes="32x32"><link rel="icon" href="img/favicon-192.png" sizes="192x192">
<link rel="stylesheet" href="css/md.css">
{ldtag}
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
{hero}
<header class="nav" id="nav"><div class="w nav-in">
  <a class="logo" href="index.html" aria-label="digital voraus Startseite"><img src="img/logo.png" alt="digital voraus" width="150" height="46"></a>
  <nav class="links" aria-label="Hauptmenü">{nav}</nav>
  <a class="tel" href="{TEL_HREF}">{ic("phone")}<span>{TEL}</span></a>
  <button class="burger" aria-label="Menü" aria-expanded="false"><span></span><span></span></button>
</div></header>
<main id="inhalt">
{body}
</main>
<footer class="ft"><div class="w ft-in">
  <div><img src="img/logo-footer.png" alt="digital voraus" width="170" height="52" loading="lazy">
    <p>Online-Marketing &amp; KI-gestützte Werbung im digitalen Raum. Persönlich aus Wien.</p>
    <p class="ftc"><a href="{TEL_HREF}">{TEL}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p></div>
  <div><h4>Google Ads</h4><a href="index.html#leistungen">Google Partner</a><a href="index.html#leistungen">Konzeption &amp; Strategie</a><a href="index.html#leistungen">KI-gestützte Anzeigen</a><a href="index.html#leistungen">Laufende Optimierung</a><a href="index.html#leistungen">Monitoring</a></div>
  <div><h4>Social &amp; AI Ads</h4><a href="index.html#leistungen">Social Ads Strategie</a><a href="index.html#leistungen">Umsetzung &amp; Betreuung</a><a href="ai-ads.html">AI Ads in ChatGPT</a><a href="ai-ads.html#preise">AI Ads Pakete</a><a href="ai-ads.html#leistungen">Tracking</a></div>
  <div><h4>Workshops</h4><a href="workshops.html#angebot">Kostenloses Vorgespräch</a><a href="workshops.html#angebot">Social Media Einstieg</a><a href="workshops.html#angebot">Basis-Workshop</a><a href="workshops.html#preise">Follow-Up</a><a href="workshops.html#preise">1:1 Coaching</a></div>
</div>
<div class="w ft-b"><span>© 2026 digital voraus · MD/Mediadesignerin e.U.</span><span><a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a></span></div></footer>
<div class="mbar"><a href="{TEL_HREF}">{ic("phone")}Anrufen</a><a href="#kontakt" class="go">Kostenloses Erstgespräch</a></div>
<div class="vbadge">Entwurf · Variante MD-Stil</div>
<script src="js/md.js" defer></script>
</body>
</html>'''
    (ROOT / file).write_text(html, encoding="utf-8")


def sec_head(num, title, label, sub=""):
    return f'''<div class="sh rv"><span class="num" aria-hidden="true">{num}</span><h2>{title}</h2><p class="lab">{label}</p>{f'<p class="shs">{sub}</p>' if sub else ''}</div>'''


# ------------------------------------------------------------ Hero-Slider (wie das Original, in digital-voraus-Farben)
SLIDES = [
    ("Google Ads", "Effektive Anzeigen · laufende Optimierung · Monitoring", "Wenn jemand sucht, sind Sie da."),
    ("AI Ads", "Werbung in ChatGPT und KI-Plattformen", "Neu: dort werben, wo heute gefragt wird."),
    ("Social Ads", "Strategie · zielgruppengenaue Werbung", "Gesehen werden, bevor jemand sucht."),
    ("Workshops", "Social Media Basis-Workshop · 1:1 Coaching", "In 4 Stunden selbst sichtbar."),
]
DATA_BG = '''<svg class="databg" viewBox="0 0 1200 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <g fill="none" stroke="currentColor" stroke-width="2">
    <path class="dl" d="M120 470 190 400 230 430 300 350 350 360 410 290 470 300" />
    <path d="M120 520H520" opacity=".5"/>
    <circle class="dn" cx="590" cy="130" r="62" stroke-width="26" stroke-dasharray="290 400"/>
    <path class="dl" d="M780 190 880 70H1060"/>
    <circle cx="200" cy="300" r="52" opacity=".6"/><circle cx="200" cy="300" r="38" opacity=".35"/>
    <path d="M880 330H1080" opacity=".6"/><path d="M760 470H980" stroke-width="8" opacity=".5"/><path class="bar" d="M760 470H880" stroke-width="8"/>
  </g>
  <g fill="currentColor" font-family="Arial,sans-serif">
    <text class="cnt" x="1060" y="60" text-anchor="end" font-size="44" data-to="896541">896541</text><text x="1060" y="88" text-anchor="end" font-size="18" opacity=".8">Impressionen</text>
    <text class="cnt" x="1080" y="318" text-anchor="end" font-size="60" data-to="1074">1074</text><text x="1080" y="352" text-anchor="end" font-size="18" opacity=".8">Conversions</text>
    <text x="760" y="504" font-size="18" opacity=".8">0 %</text><text x="860" y="504" font-size="18" opacity=".8">32 %</text>
    <text class="cnt" x="350" y="560" font-size="30" data-to="270" data-suf=" %">270 %</text>
  </g>
</svg>'''

def hero():
    slides = "".join(f'''<div class="slide{' on' if i == 0 else ''}" role="group" aria-roledescription="Folie" aria-label="{i+1} von {len(SLIDES)}">
      <p class="k">{k}</p><h1 class="big">{t}</h1><p class="sub">{s}</p></div>''' for i, (t, s, k) in enumerate(SLIDES))
    dots = "".join(f'<button aria-label="Folie {i+1}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(len(SLIDES)))
    return f'''<section class="hero" id="start" aria-roledescription="Karussell" aria-label="Unsere Leistungen">
  {DATA_BG}
  <div class="w hero-in">
    <p class="tag">Online-Marketing &amp; KI-gestützte Werbung im digitalen Raum</p>
    <div class="slides" aria-live="polite">{slides}</div>
    <div class="hero-cta"><a class="btn" href="#kontakt">Kostenloses 10-Minuten-Gespräch {AR}</a><a class="btn ghost" href="{TEL_HREF}">{ic("phone")}{TEL}</a></div>
    <div class="dots">{dots}</div>
  </div>
  <button class="arr prev" aria-label="Vorherige Folie">‹</button><button class="arr next" aria-label="Nächste Folie">›</button>
</section>'''


# ------------------------------------------------------------ Kontakt (Formular schickt per anfrage.php an kontakt@)
def kontakt(num="06", chips=("AI Ads", "Google Ads", "Social Ads", "Workshop", "Weiß ich noch nicht"), title="Kontakt", label="Noch Fragen? Kommen wir ins Gespräch."):
    ch = "".join(f'<button type="button" aria-pressed="false">{c}</button>' for c in chips)
    return f'''<section class="sec dark" id="kontakt"><div class="w">
  {sec_head(num, title, label)}
  <div class="kgrid">
    <div class="kinfo rv">
      <p class="lead">Ein kurzer Anruf oder zwei Zeilen genügen. <b>Sonja oder Andreas</b> melden sich persönlich bei Ihnen.</p>
      <div class="direct"><a href="{TEL_HREF}">{ic("phone")}{TEL}</a><a href="mailto:{MAIL}">{ic("mail")}{MAIL}</a></div>
      <address><b>digital voraus</b><br>MD/Mediadesignerin e.U.<br>Sonja Hagen<br>Hasnerstraße 124A/5/18<br>1160 Wien, Österreich</address>
      <img class="gp" src="img/google-partner.jpg" alt="Google Partner" width="110" height="105" loading="lazy">
    </div>
    <form class="f rv" id="rf" novalidate>
      <h3>Rückruf <em>anfordern</em></h3>
      <div class="two"><label>Name<input id="f-name" autocomplete="name" required></label>
        <label>Telefon oder E-Mail<input id="f-kontakt" required></label></div>
      <label>Firma (optional)<input id="f-firma" autocomplete="organization"></label>
      <label class="hp" aria-hidden="true">Bitte leer lassen<input id="f-web" tabindex="-1" autocomplete="off"></label>
      <div><span class="lb">Was interessiert Sie?</span><div class="chips" id="f-chips">{ch}</div></div>
      <label>Ihre Nachricht (optional)<textarea id="f-msg" placeholder="z. B. Wir möchten mehr Anfragen über Google bekommen."></textarea></label>
      <button class="btn" type="submit">Kostenlos Rückruf anfordern {AR}</button>
      <p class="fine">Unverbindlich. Ihre Angaben nutzen wir nur für die Kontaktaufnahme, siehe <a href="datenschutz.html">Datenschutz</a>.</p>
      <div class="ok" id="f-ok" role="status"></div>
    </form>
  </div>
</div></section>'''


def team(intro=True):
    return f'''<div class="team">
  <article class="pc rv"><img src="img/team-sonja.jpg" alt="Sonja Hagen" width="800" height="1000" loading="lazy">
    <div><p class="role">Strategie &amp; Kampagnen</p><h3>Sonja Hagen</h3>
    <p>Online-Marketing-Managerin mit über 22 Jahren Erfahrung, davon sieben Jahre als geschäftsführende Gesellschafterin einer Multimedia-Agentur. Zertifizierte Google Partnerin. Ihre Ansprechpartnerin für Strategie, Kampagnen und laufende Optimierung.</p></div></article>
  <article class="pc rv"><img src="img/team-andreas.jpg" alt="Andreas Wukics-Hagen" width="800" height="1000" loading="lazy">
    <div><p class="role">Tracking &amp; Auswertung</p><h3>Andreas Wukics-Hagen</h3>
    <p>Richtet das Tracking technisch ein, prüft laufend, ob alle Daten richtig ankommen, und bereitet die Ergebnisse übersichtlich auf. Kennt Meta, TikTok, LinkedIn und YouTube im Detail und entwickelt seit über 20 Jahren Onlinevideos.</p></div></article>
</div>'''


# ------------------------------------------------------------ Referenzen (übernommen von mediadesignerin.com)
TAGS = ["Online Marketing", "Social Media Marketing", "Google Ads", "Facebook Ads", "Instagram Ads", "YouTube Ads"]
NAMEFIX = {"chalet-im-see-logo.png": "Chalet im See", "eap-institut-logo.png": "EAP Institut", "prime-law-rechtsanwalt-wien.png": "Prime Law Rechtsanwalt Wien",
           "archisphere-architekten.png": "archisphere Architekten", "gafa-ausbildunggastgewerbefachschule.png": "GAFA Gastgewerbefachschule",
           "weinzettl-rudle-logo.png": "Weinzettl Rudle", "roha-logo.png": "ROHA", "loadwick-logo-mariofischer.png": "loadwick / Mario Fischer",
           "schneider-krane.png": "Schneider Krane", "fengbao.png": "FENGBAO Kung Fu"}

def referenzen():
    refs = json.loads((ROOT / "src" / "referenzen.json").read_text(encoding="utf-8"))
    tabs = '<button aria-pressed="true" data-f="all">Alle</button>' + "".join(f'<button aria-pressed="false" data-f="{i}">{t}</button>' for i, t in enumerate(TAGS))
    tiles = ""
    for r in refs:
        name = NAMEFIX.get(r["img"], r["name"])
        f = r["img"].rsplit(".", 1)[0] + ".jpg"
        tags = " ".join(str(t) for t in r["tags"])
        cap = " · ".join(TAGS[t] for t in r["tags"] if t)
        tiles += f'<figure data-t="{tags}"><img src="img/ref/{f}" alt="{name}" width="300" height="200" loading="lazy"><figcaption><b>{name}</b>{cap}</figcaption></figure>'
    return f'''<div class="filter rv" role="group" aria-label="Referenzen filtern">{tabs}</div>
<div class="refs">{tiles}</div>'''


# ------------------------------------------------------------ Startseite
ORG = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": DOMAIN + "/#org", "name": "digital voraus",
       "alternateName": "MD/Mediadesignerin", "foundingDate": "2026", "url": DOMAIN + "/", "logo": DOMAIN + "/img/logo.png",
       "email": MAIL, "telephone": TEL, "slogan": "Neue Wege. Klare Ziele. Digital voraus.",
       "address": {"@type": "PostalAddress", "streetAddress": "Hasnerstraße 124A/5/18", "postalCode": "1160", "addressLocality": "Wien", "addressCountry": "AT"},
       "areaServed": ["AT", "DE"], "knowsAbout": ["Google Ads", "ChatGPT Ads", "AI Ads", "Social Ads", "Meta Ads", "LinkedIn Ads", "Tracking", "Social Media Workshops"],
       "employee": [{"@type": "Person", "name": "Sonja Hagen", "jobTitle": "Online-Marketing-Managerin", "image": DOMAIN + "/img/team-sonja.jpg"},
                    {"@type": "Person", "name": "Andreas Wukics-Hagen", "jobTitle": "Tracking & Auswertung", "image": DOMAIN + "/img/team-andreas.jpg"}]}

def home():
    body = f'''
<section class="sec" id="home"><div class="w">
  {sec_head("01", "Home", "Aus Mediadesignerin wird digital voraus.")}
  <div class="cols2">
    <article class="news rv">{ic("rocket", "ic big")}<div><p class="kick">Neu</p><h3>AI Ads: der nächste Werbekanal für Unternehmen</h3>
      <p>Neben Google Ads und Social Ads gibt es jetzt Anzeigen in KI-Plattformen. Mit ChatGPT Ads hat OpenAI diesen Kanal auch für Unternehmen in Österreich geöffnet. Wir helfen Ihnen, ihn früh und mit Plan zu nutzen: von der Einrichtung bis zur Auswertung.</p>
      <a class="more" href="ai-ads.html">Mehr über AI Ads {AR}</a></div></article>
    <div class="intro rv"><h3>Online-Marketing &amp; KI-gestützte Werbung</h3>
      <p>Hinter digital voraus stehen Sonja Hagen und Andreas Wukics-Hagen. Was Sonja über 22 Jahre als Mediadesignerin aufgebaut hat, führen wir seit Ende 2026 gemeinsam unter neuem Namen weiter: für kleine und große Unternehmen, persönlich und verständlich erklärt.</p>
      <ul class="pills"><li>Google Ads</li><li>Social Ads</li><li>AI Ads</li><li>Tracking</li><li>Workshops</li></ul></div>
  </div>
</div></section>

<section class="sec cream2" id="leistungen"><div class="w">
  {sec_head("02", "Leistungen", "Strategie · ChatGPT Ads · Google Ads &amp; Social Ads")}
  <div class="svc">
    <article class="rv feat">{ic("spark", "ic big")}<div><p class="kick">Neu</p><h3>ChatGPT Ads (AI Ads)</h3>
      <p>Ihre Anzeige erscheint in ChatGPT unter einer passenden Antwort, klar als Werbung gekennzeichnet. Sie erreichen Menschen, während sie recherchieren, vergleichen und sich entscheiden. Wir arbeiten bereits mit dem ChatGPT Ads Manager.</p>
      <ul class="ck two-col"><li>{ic("check")}Beratung: passen AI Ads zu Ihnen?</li><li>{ic("check")}Konto, Tracking und Kampagnen einrichten</li><li>{ic("check")}Anzeigen und Context Hints erstellen</li><li>{ic("check")}Laufend optimieren und auswerten</li></ul>
      <a class="more" href="ai-ads.html">Mehr über ChatGPT Ads {AR}</a></div></article>
    <article class="rv">{ic("chat", "ic big")}<h3>Online-Marketing-Beratung</h3>
      <p>Die Möglichkeiten wachsen, und damit auch die Fragen: Welche Plattform? Welche Daten? Was macht die KI? Wir behalten den Überblick und entwickeln mit Ihnen eine klare Strategie. Im Kern geht es immer um zwei Fragen:</p>
      <ul class="ck"><li>{ic("check")}Wie gewinnen Sie neue Kund:innen?</li><li>{ic("check")}Wie binden Sie bestehende Kund:innen langfristig?</li></ul>
      <p>Oft finden wir erste Antworten schon im <a href="#kontakt">kostenlosen Erstgespräch</a>.</p></article>
    <article class="rv">{ic("search", "ic big")}<h3>Google Ads</h3>
      <p>Ihre Anzeige erscheint genau dann, wenn jemand nach Ihrem Angebot sucht. Mit passenden Keywords, guter Kampagnenstruktur und KI-gestützter Optimierung, auch mit Formaten wie Performance Max.</p>
      <p>Sonja Hagen ist <b>zertifizierte Google Partnerin</b>. Wir planen, erstellen, betreuen und optimieren Ihre Kampagnen: transparent und ohne versteckte Kosten.</p></article>
    <article class="rv">{ic("users", "ic big")}<h3>Social Media Ads</h3>
      <p>Ihre Postings brauchen mehr Reichweite? Ihre Zielgruppe sieht Sie noch nicht? Wir planen, setzen um und betreuen Ihre Werbung auf Facebook, Instagram und LinkedIn, mit KI-gestütztem Targeting, damit die richtigen Menschen Sie sehen.</p></article>
    <article class="rv">{ic("board", "ic big")}<h3>Social Media Workshops</h3>
      <p>Für Unternehmer:innen mit wenig Social-Media-Erfahrung: in einer Kleingruppe mit maximal 3 Personen richten wir Ihre Profile gemeinsam ein. In 4 Stunden sind Sie startklar.</p>
      <a class="more" href="workshops.html">Workshops &amp; Preise {AR}</a></article>
  </div>
</div></section>

<section class="sec" id="referenzen"><div class="w">
  {sec_head("03", "Referenzen", "Ein Auszug unserer Projekte der letzten Jahre.")}
  {referenzen()}
</div></section>

<section class="sec sky" id="ueber-uns"><div class="w">
  {sec_head("04", "Über uns", "Mit Kopf und Herz bei der Sache.")}
  {team()}
  <div class="cols2 how">
    <div class="rv"><h3>Wie wir arbeiten</h3><p>Voller Einsatz für Ihr Online-Marketing. Genauigkeit, Verlässlichkeit und ein hohes Qualitätsbewusstsein prägen unsere tägliche Arbeit. Wir betreuen kleinere und größere Unternehmen, denn jede Aufgabe braucht ihre eigene Lösung.</p></div>
    <div class="rv"><h3>Klare Laufzeiten</h3><p>Sie wählen 4, 6 oder 12 Monate Betreuung: Je länger die Zusammenarbeit, desto günstiger der Monatspreis. Ihr Werbebudget weisen wir immer getrennt von unserem Honorar aus, damit Sie genau sehen, was wohin fließt. Durch laufende Weiterbildung arbeiten wir mit aktuellen Tools, Plattformen und KI-Systemen.</p></div>
  </div>
</div></section>

<section class="sec" id="partner"><div class="w">
  {sec_head("05", "Partner", "Full Service und noch mehr Know-how.")}
  <div class="partners">
    <article class="rv"><h3>rematic media</h3><p>Webdesign und Programmierung: von der persönlichen Microsite bis zur internationalen Plattform. Websites, die technisch sauber, skalierbar und zukunftssicher gebaut sind.</p></article>
    <article class="rv"><h3>LIFESTYLE TV</h3><p>Professionelle Film- und Videoproduktion. Video ist aus dem Marketing nicht mehr wegzudenken; gemeinsam bekommen Ihre Videos mehr Reichweite und den richtigen Platz in Ihren Kampagnen.</p></article>
    <article class="rv"><h3>krusche &amp; heger machen pr</h3><p>Texte, Content und Community Management mit dem richtigen Ton. Für klare Botschaften und eine starke Markenstimme im digitalen Raum.</p></article>
  </div>
</div></section>
{kontakt()}'''
    page("index.html", "digital voraus – Online-Marketing & KI-gestützte Werbung aus Wien",
         "Google Ads, Social Ads, AI Ads in ChatGPT und Social Media Workshops. Persönlich betreut von Sonja Hagen und Andreas Wukics-Hagen in Wien. Früher Mediadesignerin.",
         body, ORG, hero())


# ------------------------------------------------------------ Unterseiten-Kopf
def subhero(kicker, title, it, sub, cta="#kontakt", cta_t="Kostenloses Vorgespräch"):
    return f'''<section class="hero sub">{DATA_BG}<div class="w hero-in">
  <p class="tag">{kicker}</p><h1 class="big">{title} <i>{it}</i></h1><p class="sub">{sub}</p>
  <div class="hero-cta"><a class="btn" href="{cta}">{cta_t} {AR}</a><a class="btn ghost" href="{TEL_HREF}">{ic("phone")}{TEL}</a></div>
</div></section>'''


def price(name, dur, amount, unit, items, note="", hot=False, href="#kontakt"):
    li = "".join(f"<li>{ic('check')}{x}</li>" for x in items)
    return f'''<article class="pr{' hot' if hot else ''} rv">{f'<span class="badge">{note}</span>' if note else ''}<h3>{name}</h3><p class="dur">{dur}</p>
  <p class="amt">{amount}<small>{unit}</small></p><ul>{li}</ul><a class="btn{'' if hot else ' line'}" href="{href}">Anfrage {AR}</a></article>'''


# ------------------------------------------------------------ AI Ads
def ai():
    leist = ["Strategische Beratung zu AI Ads", "Vorbereitung auf ChatGPT Ads / OpenAI Ads", "Analyse, wo AI Ads für Sie sinnvoll sind",
             "Kampagnenplanung und Kampagnenstruktur", "Passende Context Hints entwickeln", "Anzeigen erstellen und optimieren",
             "Tracking und Erfolgsmessung", "Verbindung mit Google Ads und Social Ads", "Laufende Betreuung und Optimierung"]
    branchen = ["Dienstleistungsunternehmen", "Online-Shops und Produkte", "Tourismus, Hotels und Reisen", "Immobilien, Wohnen und Einrichtung",
                "Bildung und Weiterbildung", "Software und digitale Dienste", "Lokale Unternehmen"]
    vort = [("Neue Kontaktpunkte", "Erreichen Sie Menschen genau dann, wenn sie recherchieren und eine Entscheidung vorbereiten."),
            ("Passt zu Ihrem Marketing", "AI Ads planen wir nicht allein, sondern zusammen mit Google Ads, Social Ads und Tracking."),
            ("Von Anfang an messbar", "Jede Kampagne startet mit klaren Zielen und einer sauberen Erfolgsmessung."),
            ("Verständlich begleitet", "Neue Technik muss nicht kompliziert sein. Wir erklären Schritt für Schritt, was für Sie relevant ist.")]
    body = f'''
<section class="sec" id="was"><div class="w">
  {sec_head("01", "AI Ads", "Werbung in ChatGPT und KI-Plattformen")}
  <div class="cols2">
    <div class="rv"><h3>Was sind AI Ads?</h3><p>AI Ads sind Anzeigen innerhalb von KI-Angeboten. ChatGPT Ads von OpenAI sind das bekannteste Beispiel: Die Anzeige erscheint unter einer passenden Antwort, klar als Werbung gekennzeichnet.</p>
      <p>Wir helfen Ihnen, früh einzusteigen und AI Ads sinnvoll mit Ihren Google- und Social-Ads-Kampagnen zu verbinden.</p></div>
    <div class="rv"><h3>Warum jetzt?</h3><p>Google Ads erreicht Menschen, wenn sie einen Begriff suchen. Social Ads erzeugen Aufmerksamkeit. <b>AI Ads erreichen Menschen, während sie recherchieren, vergleichen und sich entscheiden.</b></p>
      <p>AI Ads ersetzen die anderen Kanäle nicht. Sie ergänzen sie um einen neuen Kontaktpunkt.</p></div>
  </div>
  <div class="note rv">{ic("spark", "ic big")}<div><b>Aktueller Stand</b>ChatGPT Ads wurden im August 2026 auf Österreich und weitere europäische Märkte ausgeweitet. Wir arbeiten bereits mit dem ChatGPT Ads Manager.</div></div>
</div></section>

<section class="sec cream2" id="leistungen"><div class="w">
  {sec_head("02", "Leistungen", "Vorbereitung, Strategie &amp; Umsetzung")}
  <ul class="grid3 ck">{"".join(f"<li class='rv'>{ic('check')}{x}</li>" for x in leist)}</ul>
</div></section>

<section class="sec" id="fuer-wen"><div class="w">
  {sec_head("03", "Für wen?", "Wenn Ihre Kund:innen vor dem Kauf recherchieren")}
  <div class="cols2">
    <ul class="pills big rv">{"".join(f"<li>{b}</li>" for b in branchen)}<li>u. v. m.</li></ul>
    <p class="rv">Ob AI Ads für Sie passen, hängt von Zielgruppe, Angebot, Budget und Ihrem bisherigen Marketing ab. Das klären wir gemeinsam, ehrlich und ohne Hype.</p>
  </div>
  <div class="adv">{"".join(f'<article class="rv"><h3>{t}</h3><p>{d}</p></article>' for t, d in vort)}</div>
</div></section>

<section class="sec cream2" id="preise"><div class="w">
  {sec_head("04", "Preise", "Unser Angebot")}
  <div class="prices five">
    {price("Vorgespräch", "10 Minuten", "kostenlos", "", ["Ihr Interesse klären", "Passt AI Ads zu Ihnen?", "Per Telefon, Zoom oder Teams"], "Start", True)}
    {price("AI Ads Einrichtung", "einmalig", "auf Anfrage", "", ["Konto &amp; Tracking einrichten", "Erste Kampagne aufsetzen"])}
    {price("AI Ads 4", "4 Monate", "auf Anfrage", "monatlich", ["Strategische Beratung", "Analyse &amp; Vorbereitung", "Kampagnen planen &amp; erstellen", "Tracking &amp; Erfolgsmessung", "Laufende Betreuung"])}
    {price("AI Ads 6", "6 Monate", "auf Anfrage", "monatlich", ["Strategische Beratung", "Analyse &amp; Vorbereitung", "Kampagnen planen &amp; erstellen", "Tracking &amp; Erfolgsmessung", "Laufende Betreuung"])}
    {price("AI Ads 12", "12 Monate", "auf Anfrage", "monatlich", ["Strategische Beratung", "Analyse &amp; Vorbereitung", "Kampagnen planen &amp; erstellen", "Tracking &amp; Erfolgsmessung", "Laufende Betreuung"], "1 Jahr")}
  </div>
  <p class="small rv" style="margin-top:18px">Je länger die Laufzeit, desto günstiger der Monatspreis. Ihr Werbebudget an OpenAI weisen wir getrennt von unserem Honorar aus.</p>
</div></section>

<section class="sec sky" id="team"><div class="w">
  {sec_head("05", "Über uns", "Gerne beraten wir Sie persönlich.")}
  {team()}
</div></section>
{kontakt("06", ("AI Ads", "Google Ads", "Social Ads", "Weiß ich noch nicht"), "Kontakt", "Bereit für die Zukunft, bevor sie da ist.")}'''
    ld = {"@context": "https://schema.org", "@type": "Service", "name": "AI Ads (ChatGPT Ads) Betreuung", "provider": {"@id": DOMAIN + "/#org"},
          "areaServed": ["AT", "DE"], "serviceType": "Werbung in ChatGPT und KI-Plattformen"}
    page("ai-ads.html", "AI Ads & ChatGPT Ads für Unternehmen – digital voraus",
         "Werbung in ChatGPT: Beratung, Einrichtung, Kampagnen und Tracking für AI Ads. Persönlich aus Wien von digital voraus.",
         body, ld, subhero("AI Ads für Unternehmen", "Werbung in", "ChatGPT.", "Der neue Werbekanal: dort sichtbar sein, wo Ihre Kund:innen heute Fragen stellen."))


# ------------------------------------------------------------ Workshops
def workshops():
    huerden = ["Ich habe keine Zeit, mich einzuarbeiten.", "Ich sehe den Nutzen von Social Media nicht.", "Ich weiß nicht, was und wie ich posten soll.", "Ich traue mir die Technik nicht zu."]
    fuer = ["Unternehmer:innen ohne Social-Media-Auftritt oder mit wenig Erfahrung", "Personen, die Social Media von Grund auf verstehen möchten",
            "EPUs und KMUs ohne eigene Marketingabteilung", "Kleine Teams, die eigenes Know-how aufbauen wollen",
            "Verantwortliche, die Social Media künftig selbst übernehmen", "Lokale Betriebe: Gesundheit, Gastronomie, Handel, Handwerk, Coaches",
            "Ü40-Unternehmer:innen, die den Anschluss nicht verpassen wollen"]
    body = f'''
<section class="sec" id="einstieg"><div class="w">
  {sec_head("01", "Einfacher Einstieg", "Ihr Social-Media-Start in 4 Stunden")}
  <div class="cols2">
    <div class="rv"><h3>Warum Social Media für viele eine Hürde ist</h3><p>Ohne Social Media bleiben Kundenkontakte und Reichweite ungenutzt. Trotzdem hören wir oft:</p>
      <ul class="quotes">{"".join(f"<li>„{h}“</li>" for h in huerden)}</ul></div>
    <div class="rv box"><h3>Nach dem Workshop haben Sie</h3><ul class="ck"><li>{ic("check")}ein fertiges Profil auf Facebook und Instagram</li><li>{ic("check")}Ihr erstes Posting</li><li>{ic("check")}einen Plan, der zu Ihnen passt</li></ul>
      <p class="small">Kleingruppe mit maximal 3 Teilnehmer:innen und 2 Trainer:innen. Sie arbeiten direkt an Ihren eigenen Accounts.</p></div>
  </div>
</div></section>

<section class="sec cream2" id="angebot"><div class="w">
  {sec_head("02", "Angebot", "Vier Schritte, Sie wählen, was Sie brauchen")}
  <ol class="steps">
    <li class="rv"><b>Kostenloses Vorgespräch</b><span>10 Minuten per Zoom, Teams oder Telefon: Wünsche, Erwartungen und Vorkenntnisse.</span></li>
    <li class="rv"><b>Social Media Einstieg</b><span>Noch keine Profile? Plattformen im Vergleich, Privatprofil oder Unternehmensseite, Grundlagen zu organischer Reichweite, Werbung und Content-Planung.</span></li>
    <li class="rv"><b>Basis-Workshop</b><span>Profile schon da? Status-Check, Accounts optimieren, Meta Business Suite, erstes Posting gemeinsam planen, Erfolgsmessung und Community.</span></li>
    <li class="rv"><b>Follow-Up &amp; Coaching</b><span>Nachbetreuung, wenn Fragen auftauchen, oder langfristige Begleitung im 1:1 Coaching.</span></li>
  </ol>
</div></section>

<section class="sec" id="fuer-wen"><div class="w">
  {sec_head("03", "Für wen?", "Individuell angepasst")}
  <ul class="grid3 ck">{"".join(f"<li class='rv'>{ic('check')}{x}</li>" for x in fuer)}</ul>
</div></section>

<section class="sec cream2" id="preise"><div class="w">
  {sec_head("04", "Preise", "Exklusiv, persönlich, praxisnah")}
  <div class="prices five">
    {price("Vorgespräch", "10 Minuten", "kostenlos", "", ["Ihre Wünsche &amp; Erwartungen", "Ihre Vorkenntnisse", "Per Zoom, Teams oder Telefon"], "Start", True)}
    {price("Social Media Einstieg", "4 Stunden", "€ 960,-", "einmalig", ["Noch keine Profile vorhanden", "Plattformen im Vergleich", "Profil oder Unternehmensseite", "Online-Marketing-Grundlagen", "Content-Planung"])}
    {price("Basis-Workshop", "4 Stunden", "€ 960,-", "einmalig", ["Eigene Profile vorhanden", "Status-Check &amp; Optimierung", "Meta Business Suite", "Posting gemeinsam planen", "Analyse &amp; Community"], "Beliebt")}
    {price("Follow-Up", "Nachbetreuung", "€ 120,-", "pro Stunde", ["60 Minuten per Zoom", "Offene Fragen", "Wiederholungen"])}
    {price("1:1 Coaching", "langfristig", "auf Anfrage", "", ["Je nach Laufzeit &amp; Intensität", "Abgestimmt auf Ihre Ziele"])}
  </div>
  <p class="small rv" style="margin-top:18px">Schulungsorte: direkt bei Ihnen im Unternehmen, in modernen Seminarräumen in Wien oder online per Zoom.</p>
</div></section>

<section class="sec sky" id="trainer"><div class="w">
  {sec_head("05", "Die Trainer:innen", "Ohne Fachjargon, mit viel Praxis.")}
  {team()}
</div></section>
{kontakt("06", ("Vorgespräch", "Social Media Einstieg", "Basis-Workshop", "Follow-Up", "1:1 Coaching"), "Workshop anfragen", "Wir freuen uns auf Ihre Nachricht.")}'''
    ld = {"@context": "https://schema.org", "@type": "Course", "name": "Social Media Basis-Workshop", "description": "Social-Media-Start in 4 Stunden, Kleingruppe mit max. 3 Personen.",
          "provider": {"@id": DOMAIN + "/#org"}, "offers": [{"@type": "Offer", "name": "Social Media Einstieg", "price": "960", "priceCurrency": "EUR"},
          {"@type": "Offer", "name": "Basis-Workshop", "price": "960", "priceCurrency": "EUR"}, {"@type": "Offer", "name": "Follow-Up (pro Stunde)", "price": "120", "priceCurrency": "EUR"}]}
    page("workshops.html", "Social Media Workshops in Wien – digital voraus",
         "In 4 Stunden auf Social Media startklar: Kleingruppen-Workshop mit max. 3 Personen. Einstieg und Basis-Workshop je € 960, Follow-Up € 120/Std.",
         body, ld, subhero("Social Media Workshops 2026", "In 4 Stunden", "sichtbar.", "Wir bringen Unternehmer:innen mit wenig Social-Media-Erfahrung unkompliziert an den Start.", "#preise", "Preise ansehen"))


# ------------------------------------------------------------ Rechtliches
def legal(file, title, inner):
    body = f'<section class="sec legal"><div class="w"><div class="sh"><h2>{title}</h2></div>{inner}</div></section>'
    page(file, f"{title} – digital voraus", f"{title} von digital voraus / MD/Mediadesignerin e.U., Wien.", body)

def impressum():
    rows = [("Unternehmen", "MD/Mediadesignerin e.U., Geschäftsauftritt: digital voraus"), ("Inhaberin", "Sonja Hagen"), ("Rechtsform", "Eingetragenes Einzelunternehmen"),
            ("Anschrift", "Hasnerstraße 124A/5/18, 1160 Wien, Österreich"), ("Telefon", f'<a href="{TEL_HREF}">{TEL}</a>'), ("E-Mail", f'<a href="mailto:{MAIL}">{MAIL}</a>'),
            ("Firmenbuch", "FN 340354x, Handelsgericht Wien"), ("UID-Nummer", "ATU056449613"), ("GISA-Zahl", "268 18641"),
            ("Unternehmensgegenstand", "Multimedia-Agentur / Online-Marketing"), ("Kammer", "Wirtschaftskammer Wien, Fachgruppe Werbung und Marktkommunikation"),
            ("Aufsichtsbehörde", "Magistratisches Bezirksamt für den 15. und 16. Bezirk"), ("Berufsrecht", 'Gewerbeordnung, abrufbar im <a href="https://www.ris.bka.gv.at">RIS</a>')]
    legal("impressum.html", "Impressum", '<dl class="dl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>")

def datenschutz():
    legal("datenschutz.html", "Datenschutz", '<article class="ds">' + (ROOT / "src" / "datenschutz-inhalt.html").read_text(encoding="utf-8") + "</article>")


if __name__ == "__main__":
    for f in (home, ai, workshops, impressum, datenschutz):
        f()
    print("fertig:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))
