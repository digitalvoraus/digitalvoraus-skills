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
    lds = ld if isinstance(ld, list) else ([ld] if ld else [])
    ldtag = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    url = f"{DOMAIN}/{'' if file == 'index.html' else file}"
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/{'' if file == 'index.html' else file}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website">
<meta property="og:url" content="{url}"><meta property="og:site_name" content="digital voraus"><meta property="og:locale" content="de_AT">
<meta property="og:image" content="{DOMAIN}/img/og-bild.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="robots" content="index, follow, max-image-preview:large">
<link rel="icon" href="img/favicon-32.png" sizes="32x32"><link rel="icon" href="img/favicon-192.png" sizes="192x192"><link rel="apple-touch-icon" href="img/favicon-192.png"><meta name="theme-color" content="#17243B">
<link rel="stylesheet" href="css/md.css">
{ldtag}
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
{hero}
<header class="nav" id="nav"><div class="w nav-in">
  <a class="logo" href="index.html" title="Zur Startseite">{logo_svg()}</a>
  <nav class="links" aria-label="Hauptmenü">{nav}</nav>
  <a class="tel" href="{TEL_HREF}" aria-label="Anrufen: {TEL}">{ic("phone")}<span>{TEL}</span></a>
  <a class="navcta" href="index.html#kontakt">Erstgespräch {AR}</a>
  <button class="burger" aria-label="Menü" aria-expanded="false"><span></span><span></span></button>
</div></header>
<main id="inhalt">
{body}
</main>
<footer class="ft"><div class="w ft-in">
  <div>{logo_svg("#F7F3EC", "lg ftl")}
    <p>Online-Marketing &amp; KI-gestützte Werbung im digitalen Raum. Persönlich aus Wien.</p>
    <p class="ftc"><a href="{TEL_HREF}">{TEL}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p></div>
  <div><p class="fh">Google Ads</p><a href="index.html#leistungen">Google Partner</a><a href="index.html#leistungen">Konzeption &amp; Strategie</a><a href="index.html#leistungen">KI-gestützte Anzeigen</a><a href="index.html#leistungen">Laufende Optimierung</a><a href="index.html#leistungen">Monitoring</a></div>
  <div><p class="fh">Social &amp; AI Ads</p><a href="index.html#leistungen">Social Ads Strategie</a><a href="index.html#leistungen">Umsetzung &amp; Betreuung</a><a href="ai-ads.html">AI Ads in ChatGPT</a><a href="ai-ads.html#preise">AI Ads Pakete</a><a href="ai-ads.html#leistungen">Tracking</a></div>
  <div><p class="fh">Workshops</p><a href="workshops.html#angebot">Kostenloses Vorgespräch</a><a href="workshops.html#angebot">Social Media Einstieg</a><a href="workshops.html#angebot">Basis-Workshop</a><a href="workshops.html#preise">Follow-Up</a><a href="workshops.html#preise">1:1 Coaching</a></div>
</div>
<div class="w ft-b"><span>© 2026 digital voraus e.U.</span><span><a href="fakten.html">Fakten auf einen Blick</a> · <a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a></span></div></footer>
<div class="mbar"><a href="{TEL_HREF}">{ic("phone")}Anrufen</a><a href="#kontakt" class="go">Kostenloses Erstgespräch</a></div>
<div class="vbadge">Entwurf · Variante MD-Stil</div>
<script src="js/md.js" defer></script>
</body>
</html>'''
    (ROOT / file).write_text(html, encoding="utf-8")


def logo_svg(text="#17243B", cls="lg"):
    """Logo als Vektor: scharf in jeder Größe, Farbe je nach Hintergrund."""
    return (f'<svg class="{cls}" viewBox="0 0 232 112" role="img" aria-label="digital voraus">'
            f'<g fill="{text}" font-family="Arial,Helvetica,\'Liberation Sans\',sans-serif" font-weight="700" font-size="52" letter-spacing="-1.6">'
            '<text x="0" y="44">digital</text><text x="0" y="100">voraus</text></g>'
            '<path class="la" d="M187 101 221 67M197 64h27v27" fill="none" stroke="#C3A16A" stroke-width="9" stroke-linecap="square"/></svg>')


def sec_head(num, title, label, sub=""):
    return f'''<div class="sh rv"><span class="num" data-n="{num}" aria-hidden="true"></span><h2>{title}</h2><p class="lab">{label}</p>{f'<p class="shs">{sub}</p>' if sub else ''}</div>'''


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
    <circle class="dn" cx="110" cy="110" r="62" stroke-width="26" stroke-dasharray="290 400"/>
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
      <p class="k">{k}</p><p class="big">{t}</p><p class="hsub">{s}</p></div>''' for i, (t, s, k) in enumerate(SLIDES))
    dots = "".join(f'<button aria-label="Folie {i+1}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(len(SLIDES)))
    return f'''<section class="hero" id="start" aria-roledescription="Karussell" aria-label="Unsere Leistungen">
  {DATA_BG}
  <div class="w hero-in">
    {logo_svg("#F7F3EC", "lg hlogo")}
    <h1 class="tag">Online-Marketing aus Wien: Google Ads, Social Ads &amp; ChatGPT Ads</h1>
    <div class="slides" aria-live="polite">{slides}</div>
    <div class="hero-cta"><a class="btn" href="#kontakt">Kostenloses 10-Minuten-Gespräch {AR}</a><a class="btn ghost" href="{TEL_HREF}">{ic("phone")}{TEL}</a></div>
    <ul class="trust"><li>{ic("check")}Zertifizierte Google Partnerin</li><li>{ic("check")}22+ Jahre Erfahrung</li><li>{ic("check")}Schon mit ChatGPT Ads aktiv</li></ul>
    <div class="dots">{dots}</div>
  </div>
  <button class="arr prev" aria-label="Vorherige Folie">‹</button><button class="arr next" aria-label="Nächste Folie">›</button>
</section>'''


# ------------------------------------------------------------ Kontakt (Formular schickt per anfrage.php an kontakt@)
def kontakt(num="09", chips=("ChatGPT Ads", "Google Ads", "Social Ads", "Workshop", "Weiß ich noch nicht"), title="Kontakt", label="Noch Fragen? Kommen wir ins Gespräch."):
    ch = "".join(f'<button type="button" aria-pressed="false">{c}</button>' for c in chips)
    return f'''<section class="sec dark" id="kontakt"><div class="w">
  {sec_head(num, title, label)}
  <div class="kgrid">
    <div class="kinfo rv">
      <p class="lead">Ein kurzer Anruf oder zwei Zeilen genügen. <b>Sonja oder Andreas</b> melden sich persönlich bei Ihnen.</p>
      <ol class="next"><li><b>Sie melden sich</b><span>per Formular, Telefon oder E-Mail.</span></li><li><b>Wir rufen zurück</b><span>und hören zu: Was bieten Sie an, wen wollen Sie erreichen?</span></li><li><b>Sie wissen, was sich lohnt</b><span>Nach 10 Minuten haben Sie eine ehrliche Einschätzung, kostenlos und unverbindlich.</span></li></ol>
      <div class="direct"><a href="{TEL_HREF}">{ic("phone")}{TEL}</a><a href="mailto:{MAIL}">{ic("mail")}{MAIL}</a></div>
      <address><b>digital voraus e.U.</b><br>Sonja Hagen<br>Hasnerstraße 124A/5/18<br>1160 Wien, Österreich</address>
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


# ------------------------------------------------------------ Beispiel-Anzeigen und Beispielbericht (Musterinhalte)
def mock_google():
    return f"""<div class="m-g" aria-label="Beispiel einer Google-Anzeige">
  <div class="m-bar">{ic("search")}<span>installateur wien notdienst</span></div>
  <div class="m-res ad"><p class="sp">Gesponsert</p><p class="url"><i>I</i>www.ihre-firma.at</p>
    <p class="tt">Installateur in Wien: Notdienst rund um die Uhr</p>
    <p class="ds">In 60 Minuten bei Ihnen. Fixpreis vor Arbeitsbeginn. 4,9 ★ bei Google. Jetzt anrufen!</p>
    <p class="sl"><span>Rohrbruch</span><span>Heizung</span><span>Preise</span></p>
    <span class="call">{ic("phone")}Anrufen</span></div>
  <div class="m-res"><p class="url">www.mitbewerber.at</p><p class="tt dim">Installateur Wien – Startseite</p><p class="ds">Wir sind Ihr Partner für Sanitär …</p></div>
</div>"""

def mock_insta():
    return f"""<div class="m-ig" aria-label="Beispiel einer Instagram-Anzeige">
  <div class="ig-h"><i></i><div><b>ihr_hotel_am_see</b><small>Gesponsert</small></div><span>···</span></div>
  <div class="ig-img"><svg viewBox="0 0 300 240" aria-hidden="true"><defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D9A8"/><stop offset="1" stop-color="#DCEAF0"/></linearGradient></defs>
    <rect width="300" height="240" fill="url(#sk)"/><circle cx="220" cy="70" r="26" fill="#fff" opacity=".8"/>
    <path d="M0 150 70 80l50 45 40-35 80 70 60-40v120H0z" fill="#17243B" opacity=".85"/><path d="M0 175h300v65H0z" fill="#5B8FA8"/>
    <path d="M30 195h60M150 205h90M60 220h50" stroke="#fff" stroke-width="2" opacity=".5"/></svg>
    <span class="ig-tag">Wochenende ab 189 €</span></div>
  <div class="ig-cta"><span>Jetzt buchen</span><span>›</span></div>
  <p class="ig-t"><b>ihr_hotel_am_see</b> Raus aus dem Alltag: 2 Nächte mit Frühstück und Seeblick. Nur noch wenige Termine im Frühling frei 🌿</p>
</div>"""

def mock_chat():
    return f"""<div class="m-c" aria-label="Beispiel einer Anzeige in ChatGPT">
  <p class="q">Welche Steuerberatung in Wien hilft bei einer Firmengründung?</p>
  <p class="think" aria-hidden="true"><i></i><i></i><i></i></p>
  <p class="a">Achte bei der Auswahl auf Erfahrung mit Gründungen, transparente Pauschalen und digitale Zusammenarbeit. Hilfreich ist ein kostenloses Erstgespräch …</p>
  <div class="spons"><small>Gesponsert</small><b>Ihre Steuerberatung</b><span>Gründungspaket: Beratung, Buchhaltung und Jahresabschluss zum Fixpreis.</span><em>Termin vereinbaren ›</em></div>
  <button class="replay" type="button" hidden>↻ Nochmal abspielen</button>
</div>"""

KPIS = [("Impressionen", 48210, "", "Wie oft Ihre Anzeigen gezeigt wurden"), ("Klicks", 1932, "", "Menschen, die auf Ihre Website kamen"),
        ("Anfragen", 87, "", "Anrufe, Formulare und Buchungen"), ("Kosten pro Anfrage", 14.3, " €", "Was eine neue Anfrage gekostet hat")]
WEEKS = [9, 12, 11, 15, 14, 18, 17, 21]

def report():
    tiles = "".join(f'<div class="kpi"><span>{n}</span><b class="cu" data-to="{v}" data-suf="{suf}">{v}{suf}</b><small>{d}</small></div>' for n, v, suf, d in KPIS)
    mx = max(WEEKS); pts = " ".join(f"{20 + i * 60},{170 - v / mx * 140:.0f}" for i, v in enumerate(WEEKS))
    dots = "".join(f'<circle cx="{20 + i * 60}" cy="{170 - v / mx * 140:.0f}" r="4"/><text x="{20 + i * 60}" y="{160 - v / mx * 140:.0f}">{v}</text>' for i, v in enumerate(WEEKS))
    ch = [("Google Ads", 52, 11.8), ("Social Ads", 23, 17.4), ("ChatGPT Ads", 12, 19.1)]
    bars = "".join(f'<div class="cb"><span>{n}</span><div class="track"><i style="--w:{a / 52 * 100:.0f}%"></i></div><b>{a}</b><small>{str(c).replace(".", ",")} € / Anfrage</small></div>' for n, a, c in ch)
    return f"""<div class="rep rv">
  <div class="rep-h"><div><p class="kick">Monatsbericht · Beispiel</p><h3>Muster-Firma · März</h3></div><span class="stamp">Musterwerte, keine echten Kundendaten</span></div>
  <div class="kpis">{tiles}</div>
  <div class="rep-g">
    <div class="chart"><p class="ct">Anfragen pro Woche</p>
      <svg viewBox="0 0 460 190" aria-label="Linie: Anfragen steigen von 9 auf 21 pro Woche"><path d="M20 170H450" class="ax"/><polyline points="{pts}" class="ln"/>{dots}</svg></div>
    <div class="chart"><p class="ct">Anfragen nach Kanal</p>{bars}</div>
  </div>
  <div class="rep-f">
    <div><b>Was die Zahlen für Sie bedeuten</b><p>87 Anfragen bei 1.243 € Werbebudget: Jede Anfrage hat rund 14 € gekostet. Google bringt die meisten und günstigsten Anfragen, ChatGPT Ads wachsen.</p></div>
    <div><b>Was wir als Nächstes tun</b><p>Mehr Budget auf die stärksten Google-Suchbegriffe, neue Bilder für Instagram testen, ChatGPT-Anzeigen auf zwei weitere Themen ausweiten.</p></div>
  </div>
</div>
<ul class="rep-why">
  <li class="rv">{ic("chart", "ic big")}<b>Verständlich statt Fachchinesisch</b><span>Ein Bericht in klaren Worten: was passiert ist, was es gebracht hat, was als Nächstes kommt.</span></li>
  <li class="rv">{ic("check", "ic big")}<b>Echte Ergebnisse statt Klicks</b><span>Andreas richtet das Tracking so ein, dass Anrufe, Formulare und Buchungen gezählt werden, nicht nur Aufrufe.</span></li>
  <li class="rv">{ic("users", "ic big")}<b>Persönlich besprochen</b><span>Auf Wunsch gehen wir den Bericht gemeinsam durch, am Telefon oder per Video.</span></li>
</ul>"""


# ------------------------------------------------------------ Startseite
ORG = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": DOMAIN + "/#org", "name": "digital voraus",
       "legalName": "digital voraus e.U.", "alternateName": "Mediadesignerin", "foundingDate": "2026", "url": DOMAIN + "/", "logo": DOMAIN + "/img/logo.png",
       "email": MAIL, "telephone": TEL, "slogan": "Neue Wege. Klare Ziele. Digital voraus.",
       "address": {"@type": "PostalAddress", "streetAddress": "Hasnerstraße 124A/5/18", "postalCode": "1160", "addressLocality": "Wien", "addressCountry": "AT"},
       "areaServed": ["AT", "DE"], "knowsAbout": ["Google Ads", "ChatGPT Ads", "AI Ads", "Social Ads", "Meta Ads", "LinkedIn Ads", "Tracking", "Social Media Workshops"],
       "employee": [{"@type": "Person", "name": "Sonja Hagen", "jobTitle": "Online-Marketing-Managerin", "image": DOMAIN + "/img/team-sonja.jpg"},
                    {"@type": "Person", "name": "Andreas Wukics-Hagen", "jobTitle": "Tracking & Auswertung", "image": DOMAIN + "/img/team-andreas.jpg"}]}

def home():
    body = f'''
<section class="sec" id="home"><div class="w">
  {sec_head("01", "Willkommen", "Aus Mediadesignerin wird digital voraus.")}
  <div class="cols2">
    <div class="intro rv"><h3 class="h3big">Mehr Anfragen. <i>Planbar und messbar.</i></h3>
      <p>Ihre Kund:innen suchen auf Google, scrollen durch Instagram und fragen ChatGPT um Rat. Wir sorgen dafür, dass sie dabei <b>Ihr Unternehmen</b> finden, und zeigen Ihnen jeden Monat schwarz auf weiß, was Ihre Werbung gebracht hat.</p>
      <p>Hinter digital voraus stehen Sonja Hagen und Andreas Wukics-Hagen. Sonja bringt über 22 Jahre Online-Marketing-Erfahrung als Mediadesignerin mit, seit Ende 2026 arbeiten wir gemeinsam unter neuem Namen.</p>
      <ul class="pills"><li>Google Ads</li><li>Social Ads</li><li>ChatGPT Ads</li><li>Tracking</li><li>Workshops</li></ul></div>
    <article class="news rv">{ic("rocket", "ic big")}<div><p class="kick">Neu</p><h3>Werben, wo heute gefragt wird: in ChatGPT</h3>
      <p>Immer mehr Menschen fragen ChatGPT, bevor sie kaufen oder buchen. Seit 2026 können Unternehmen in Österreich dort werben. Wer jetzt startet, ist sichtbar, bevor es die Konkurrenz ist.</p>
      <a class="more" href="ai-ads.html">Mehr über ChatGPT Ads {AR}</a></div></article>
  </div>
</div></section>

<section class="sec cream2" id="nutzen"><div class="w">
  {sec_head("02", "Ihr Nutzen", "Warum sich Werbung für Sie lohnt.")}
  <div class="benefits">
    <article class="rv"><span class="bn">01</span><h3>Gefunden werden, wenn jemand kaufen will</h3><p>Wer „Installateur Wien Notdienst“ sucht, braucht jetzt Hilfe. Ihre Anzeige steht genau in diesem Moment ganz oben.</p></article>
    <article class="rv"><span class="bn">02</span><h3>Ab dem ersten Tag sichtbar</h3><p>Kein monatelanges Warten wie bei Suchmaschinen-Optimierung. Kampagne live, Anfragen können noch am selben Tag kommen.</p></article>
    <article class="rv"><span class="bn">03</span><h3>Sie bestimmen das Budget</h3><p>Ob 300 oder 3.000 Euro im Monat: Sie legen fest, was Sie ausgeben, und können es jederzeit anpassen. Bei Google zahlen Sie nur, wenn jemand klickt.</p></article>
    <article class="rv"><span class="bn">04</span><h3>Genau Ihre Zielgruppe</h3><p>Nur in Ihrer Region, nur zu Ihren Öffnungszeiten, nur für Menschen, die zu Ihrem Angebot passen. Kein Streuverlust wie bei Flyern oder Plakaten.</p></article>
    <article class="rv"><span class="bn">05</span><h3>Jeder Euro wird messbar</h3><p>Sie sehen, wie viele Anrufe, Anfragen oder Buchungen Ihre Werbung bringt und was eine neue Kundin, ein neuer Kunde kostet.</p></article>
    <article class="rv"><span class="bn">06</span><h3>Mehr Zeit für Ihr Geschäft</h3><p>Wir kümmern uns um Einrichtung, Texte, Optimierung und Auswertung. Sie bekommen einen verständlichen Bericht und eine persönliche Ansprechperson.</p></article>
  </div>

  <div class="calc rv" id="rechner">
    <div class="calc-in">
      <p class="kick">Rechenbeispiel</p><h3>Was kann Werbung für Sie bringen?</h3>
      <p class="small">Schieben Sie die Regler. Die Werte sind ein Beispiel, keine Garantie: Klickpreise und Anfragequoten hängen von Branche und Region ab. Ihre echten Zahlen besprechen wir im Erstgespräch.</p>
      <label>Werbebudget pro Monat <output id="o-b">500 €</output><input type="range" id="c-b" min="100" max="5000" step="50" value="500"></label>
      <label>Kosten pro Klick <output id="o-k">1,20 €</output><input type="range" id="c-k" min="0.2" max="5" step="0.05" value="1.2"></label>
      <label>Von 100 Besucher:innen fragen an <output id="o-q">5</output><input type="range" id="c-q" min="1" max="20" step="0.5" value="5"></label>
      <label>Daraus wird ein Auftrag (von 10 Anfragen) <output id="o-a">3</output><input type="range" id="c-a" min="1" max="10" step="1" value="3"></label>
      <label>Durchschnittlicher Auftragswert <output id="o-w">400 €</output><input type="range" id="c-w" min="50" max="5000" step="50" value="400"></label>
    </div>
    <div class="calc-out" aria-live="polite">
      <div><span>Besucher:innen auf Ihrer Website</span><b id="r-klicks">417</b></div>
      <div><span>Anfragen</span><b id="r-anfr">21</b></div>
      <div><span>Neue Aufträge</span><b id="r-auf">6</b></div>
      <div><span>Kosten pro Anfrage</span><b id="r-cpa">24 €</b></div>
      <div class="tot"><span>Möglicher Umsatz pro Monat</span><b id="r-ums">2.400 €</b><em id="r-roi">4,8 € Umsatz pro 1 € Werbung</em></div>
    </div>
  </div>
</div></section>

<section class="sec" id="leistungen"><div class="w">
  {sec_head("03", "Leistungen", "So sieht Ihre Werbung aus.", "Beispiel-Anzeigen, wie Ihre Kund:innen sie sehen. Inhalte und Firmennamen sind Muster.")}
  <div class="svc2">
    <article class="rv">
      <div class="mock">{mock_google()}</div>
      <div class="txt"><p class="kick">Google Ads</p><h3>Ganz oben, wenn Kund:innen suchen</h3>
      <p>Menschen, die auf Google suchen, haben ein konkretes Anliegen. Mit Ihrer Anzeige stehen Sie vor der Konkurrenz und bekommen Anrufe, Anfragen oder Buchungen direkt aus der Suche.</p>
      <ul class="ck"><li>{ic("check")}Sie zahlen nur, wenn jemand klickt</li><li>{ic("check")}Anruf-Button direkt in der Anzeige</li><li>{ic("check")}Betreut von einer zertifizierten Google Partnerin</li></ul></div>
    </article>
    <article class="rv">
      <div class="mock">{mock_insta()}</div>
      <div class="txt"><p class="kick">Social Ads</p><h3>Gesehen werden, bevor jemand sucht</h3>
      <p>Auf Instagram, Facebook und LinkedIn wecken Sie Interesse bei Menschen, die Sie noch nicht kennen, aber genau zu Ihnen passen: nach Region, Alter und Interessen.</p>
      <ul class="ck"><li>{ic("check")}Bilder und Videos, die auffallen</li><li>{ic("check")}Neue Kund:innen in Ihrer Umgebung</li><li>{ic("check")}Wer Ihre Seite besucht hat, sieht Sie wieder</li></ul></div>
    </article>
    <article class="rv">
      <div class="mock">{mock_chat()}</div>
      <div class="txt"><p class="kick">ChatGPT Ads · Neu</p><h3>Empfohlen, während Kund:innen fragen</h3>
      <p>Wer ChatGPT um Rat fragt, steht kurz vor einer Entscheidung. Ihre Anzeige erscheint unter der passenden Antwort, klar als Werbung gekennzeichnet. Noch nutzen das wenige Unternehmen: Ihr Vorsprung.</p>
      <ul class="ck"><li>{ic("check")}Neuer Kanal mit wenig Konkurrenz</li><li>{ic("check")}Ergänzt Google und Social Ads</li><li>{ic("check")}Wir arbeiten bereits mit dem ChatGPT Ads Manager</li></ul>
      <a class="more" href="ai-ads.html">Mehr über ChatGPT Ads {AR}</a></div>
    </article>
  </div>
  <div class="svc">
    <article class="rv">{ic("chat", "ic big")}<h3>Beratung: Welcher Kanal lohnt sich für Sie?</h3>
      <p>Sie müssen nicht überall werben. Wir schauen gemeinsam auf Ihr Angebot, Ihre Zielgruppe und Ihr Budget und sagen Ihnen ehrlich, wo Ihr Geld am meisten bringt. Im Kern geht es um zwei Fragen:</p>
      <ul class="ck"><li>{ic("check")}Wie gewinnen Sie neue Kund:innen?</li><li>{ic("check")}Wie binden Sie bestehende Kund:innen langfristig?</li></ul>
      <p>Oft gibt es erste Antworten schon im <a href="#kontakt">kostenlosen Erstgespräch</a>.</p></article>
    <article class="rv">{ic("board", "ic big")}<h3>Workshops: Social Media selbst können</h3>
      <p>Sie wollen Ihre Kanäle selbst betreuen? In einer Kleingruppe mit maximal 3 Personen richten wir Ihre Profile gemeinsam ein. Nach 4 Stunden haben Sie ein fertiges Profil, Ihr erstes Posting und einen Plan.</p>
      <a class="more" href="workshops.html">Workshops &amp; Preise {AR}</a></article>
  </div>
</div></section>

<section class="sec dark" id="bericht"><div class="w">
  {sec_head("04", "Ihr Bericht", "Sie sehen jeden Monat, was Ihre Werbung bringt.")}
  {report()}
</div></section>

<section class="sec" id="referenzen"><div class="w">
  {sec_head("05", "Referenzen", "Unternehmen, die wir in den letzten Jahren betreut haben.", "Vom Hotel bis zur Anwaltskanzlei, vom Möbelhaus bis zum Musiklabel: Wir kennen die Fragen vieler Branchen und wissen, was dort funktioniert. Filtern Sie nach Werbekanal.")}
  {referenzen()}
</div></section>

<section class="sec sky" id="ueber-uns"><div class="w">
  {sec_head("06", "Über uns", "Mit Kopf und Herz bei der Sache.")}
  {team()}
  <div class="get">
    <h3 class="rv">Was Sie bei uns bekommen</h3>
    <div class="get-g">
      <article class="rv"><b>Eine feste Ansprechperson</b><p>Sie sprechen immer mit Sonja oder Andreas, nicht mit einem Callcenter oder wechselnden Junior-Teams.</p></article>
      <article class="rv"><b>Ehrliche Beratung</b><p>Wenn sich ein Kanal für Sie nicht lohnt, sagen wir es Ihnen. Lieber weniger Werbung, die wirkt, als viel, die verpufft.</p></article>
      <article class="rv"><b>Klare Kosten</b><p>Werbebudget und Honorar getrennt ausgewiesen, keine versteckten Gebühren. Laufzeit 4, 6 oder 12 Monate, je länger, desto günstiger.</p></article>
      <article class="rv"><b>Immer auf dem neuesten Stand</b><p>Laufende Weiterbildung und Google-Partner-Zertifizierung: Sie profitieren von neuen Formaten wie ChatGPT Ads, sobald sie verfügbar sind.</p></article>
    </div>
  </div>
</div></section>

<section class="sec" id="partner"><div class="w">
  {sec_head("07", "Partner", "Alles aus einer Hand: Website, Video und Texte.", "Gute Werbung braucht eine gute Website, starke Bilder und die richtigen Worte. Dafür arbeiten wir mit erfahrenen Partnern zusammen, Sie haben trotzdem nur eine Ansprechperson.")}
  <div class="partners">
    <article class="rv"><h3>rematic media</h3><p>Webdesign und Programmierung: von der persönlichen Microsite bis zur internationalen Plattform. Websites, die technisch sauber, skalierbar und zukunftssicher gebaut sind.</p></article>
    <article class="rv"><h3>LIFESTYLE TV</h3><p>Professionelle Film- und Videoproduktion. Video ist aus dem Marketing nicht mehr wegzudenken; gemeinsam bekommen Ihre Videos mehr Reichweite und den richtigen Platz in Ihren Kampagnen.</p></article>
    <article class="rv"><h3>krusche &amp; heger machen pr</h3><p>Texte, Content und Community Management mit dem richtigen Ton. Für klare Botschaften und eine starke Markenstimme im digitalen Raum.</p></article>
  </div>
</div></section>

<section class="sec cream2" id="fragen"><div class="w">
  {sec_head("08", "Häufige Fragen", "Kurz und ehrlich beantwortet.")}
  <div class="faq">{"".join(f'<details class="rv"><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)}</div>
</div></section>
{kontakt()}'''
    page("index.html", "digital voraus – Online-Marketing & KI-gestützte Werbung aus Wien",
         "Google Ads, Social Ads, AI Ads in ChatGPT und Social Media Workshops. Persönlich betreut von Sonja Hagen und Andreas Wukics-Hagen in Wien. Früher Mediadesignerin.",
         body, [{**ORG, "@context": "https://schema.org"}, WEBSITE, faq_ld(FAQ)], hero())


# ------------------------------------------------------------ Unterseiten-Kopf
def subhero(kicker, title, it, sub, cta="#kontakt", cta_t="Kostenloses Vorgespräch"):
    return f'''<section class="hero sub">{DATA_BG}<div class="w hero-in">
  {logo_svg("#F7F3EC", "lg hlogo sm")}
  <p class="tag">{kicker}</p><h1 class="big">{title} <i>{it}</i></h1><p class="hsub">{sub}</p>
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
      <p>Wir helfen Ihnen, früh einzusteigen und AI Ads sinnvoll mit Ihren Google- und Social-Ads-Kampagnen zu verbinden.</p>
      <div class="mock solo">{mock_chat()}</div><p class="small">Beispiel-Anzeige, Inhalte sind Muster.</p></div>
    <div class="rv"><h3>Was haben Sie davon?</h3><p>Google Ads erreicht Menschen, wenn sie einen Begriff suchen. Social Ads erzeugen Aufmerksamkeit. <b>AI Ads erreichen Menschen, während sie recherchieren, vergleichen und sich entscheiden.</b> Also genau dann, wenn eine Empfehlung am meisten zählt.</p>
      <h3 style="margin-top:28px">Warum gerade jetzt?</h3>
      <ul class="ck"><li>{ic("check")}<span><b>Wenig Konkurrenz:</b> Der Kanal ist neu, die meisten Mitbewerber sind noch nicht da.</span></li>
        <li>{ic("check")}<span><b>Früh lernen:</b> Wer jetzt startet, weiß bald, welche Anzeigen in seiner Branche wirken.</span></li>
        <li>{ic("check")}<span><b>Kleiner Einstieg:</b> Sie können mit einem überschaubaren Budget testen und nach den ersten Zahlen entscheiden.</span></li></ul>
      <p>AI Ads ersetzen Google und Social Ads nicht, sie ergänzen sie um einen neuen Kontaktpunkt.</p></div>
  </div>
  <div class="note rv">{ic("spark", "ic big")}<div><b>Aktueller Stand</b>ChatGPT Ads wurden im August 2026 auf Österreich und weitere europäische Märkte ausgeweitet. Wir arbeiten bereits mit dem ChatGPT Ads Manager.</div></div>
</div></section>

<section class="sec cream2" id="leistungen"><div class="w">
  {sec_head("02", "Leistungen", "Wir übernehmen die Arbeit, Sie geben frei.")}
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
{kontakt("06", ("ChatGPT Ads", "Google Ads", "Social Ads", "Weiß ich noch nicht"), "Kontakt", "Bereit für die Zukunft, bevor sie da ist.")}'''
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
    body = f'<section class="sec legal"><div class="w"><div class="sh"><h1>{title}</h1></div>{inner}</div></section>'
    page(file, f"{title} – digital voraus", f"{title} von digital voraus e.U., Wien.", body)

def impressum():
    rows = [("Unternehmen", "digital voraus e.U."), ("Inhaberin", "Sonja Hagen"), ("Rechtsform", "Eingetragenes Einzelunternehmen"),
            ("Anschrift", "Hasnerstraße 124A/5/18, 1160 Wien, Österreich"), ("Telefon", f'<a href="{TEL_HREF}">{TEL}</a>'), ("E-Mail", f'<a href="mailto:{MAIL}">{MAIL}</a>'),
            ("Firmenbuch", "FN 340354x, Handelsgericht Wien"), ("UID-Nummer", "ATU056449613"), ("GISA-Zahl", "268 18641"),
            ("Unternehmensgegenstand", "Multimedia-Agentur / Online-Marketing"), ("Kammer", "Wirtschaftskammer Wien, Fachgruppe Werbung und Marktkommunikation"),
            ("Aufsichtsbehörde", "Magistratisches Bezirksamt für den 15. und 16. Bezirk"), ("Berufsrecht", 'Gewerbeordnung, abrufbar im <a href="https://www.ris.bka.gv.at">RIS</a>')]
    legal("impressum.html", "Impressum", '<dl class="dl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>")

def datenschutz():
    legal("datenschutz.html", "Datenschutz", '<article class="ds">' + (ROOT / "src" / "datenschutz-inhalt.html").read_text(encoding="utf-8") + "</article>")

# ------------------------------------------------------------ SEO & GEO: FAQ, Fakten, llms.txt, robots.txt, Sitemap
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + "/#web", "url": DOMAIN + "/", "name": "digital voraus",
           "inLanguage": "de-AT", "publisher": {"@id": DOMAIN + "/#org"}}

FAQ = [
    ("Warum sollte mein Unternehmen Online-Werbung schalten?", "Weil Ihre Kund:innen Sie dort finden, wo sie heute suchen und fragen: auf Google, in Social Media und in ChatGPT. Online-Werbung ist ab dem ersten Tag sichtbar, Sie bestimmen das Budget selbst und sehen genau, wie viele Anfragen sie bringt."),
    ("Was kostet das Erstgespräch?", "Nichts. Das 10-Minuten-Erstgespräch ist kostenlos und unverbindlich. Wir klären, welche Werbekanäle zu Ihrem Unternehmen passen."),
    ("Was sind ChatGPT Ads (AI Ads)?", "Anzeigen in ChatGPT. Sie erscheinen unter einer passenden Antwort, sind klar als Werbung gekennzeichnet und führen direkt zu Ihrer Website. Seit 2026 auch für Unternehmen in Österreich. digital voraus arbeitet bereits mit dem ChatGPT Ads Manager."),
    ("Was ist der Unterschied zwischen Google Ads, Social Ads und ChatGPT Ads?", "Google Ads zeigen Ihr Angebot, wenn jemand aktiv danach sucht. Social Ads machen Menschen auf Instagram, Facebook oder LinkedIn auf Sie aufmerksam, bevor sie suchen. ChatGPT Ads erscheinen, wenn jemand ChatGPT um Rat fragt."),
    ("Wie viel Werbebudget brauche ich?", "Das hängt von Branche, Region und Ziel ab. Viele Unternehmen starten mit einigen hundert Euro pro Monat. Das Budget legen Sie selbst fest und können es jederzeit anpassen. Bei ChatGPT Ads liegt das Mindestbudget derzeit bei 15 Euro pro Tag und Kampagne (Stand Oktober 2026)."),
    ("Wie setzen sich die Kosten zusammen?", "Aus dem Werbebudget, das direkt an Google, Meta oder OpenAI geht, einer einmaligen Einrichtung und der laufenden Betreuung. Werbebudget und Honorar weisen wir immer getrennt aus."),
    ("Wie lange ist die Laufzeit?", "Die Betreuung läuft 4, 6 oder 12 Monate. Je länger die Laufzeit, desto günstiger der Monatspreis."),
    ("Woran sehe ich, ob die Werbung wirkt?", "An einem monatlichen Bericht in verständlichen Worten: wie viele Anrufe, Anfragen oder Buchungen Ihre Werbung gebracht hat, was eine Anfrage gekostet hat und was wir als Nächstes verbessern."),
    ("Was kosten die Social Media Workshops?", "Das Vorgespräch ist kostenlos. Social Media Einstieg und Basis-Workshop dauern je 4 Stunden und kosten je 960 Euro, Follow-Up 120 Euro pro Stunde, 1:1 Coaching auf Anfrage. Maximal 3 Teilnehmer:innen."),
    ("Ist digital voraus dasselbe wie Mediadesignerin?", "Ja. Sonja Hagen hat als Mediadesignerin über 22 Jahre Unternehmen im Online-Marketing betreut. Seit Ende 2026 arbeitet sie gemeinsam mit Andreas Wukics-Hagen als digital voraus e.U. weiter."),
]

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

FAKTEN = [
    ("Unternehmen", [("Name", "digital voraus e.U. (früher „MD/Mediadesignerin“)"), ("Was wir machen", "Online-Werbung für Unternehmen: ChatGPT Ads, Google Ads, Social Ads, Tracking und Social Media Workshops."),
        ("Standort", "Hasnerstraße 124A/5/18, 1160 Wien, Österreich"), ("Für wen", "Kleine und große Unternehmen in Österreich und Deutschland, z. B. Hotels, Handwerk, Dienstleister, Handel und Onlineshops."),
        ("Gegründet", "Ende 2026 in Wien."), ("Erfahrung", "Sonja Hagen: über 22 Jahre Online-Marketing, zertifizierte Google Partnerin. Andreas Wukics-Hagen: Tracking und über 20 Jahre Onlinevideo.")]),
    ("Leistungen", [("ChatGPT Ads (AI Ads)", 'Beratung, Einrichtung, Anzeigen, Context Hints, Tracking und Betreuung. <a href="ai-ads.html">Mehr über ChatGPT Ads</a>'),
        ("Google Ads", "Suchanzeigen, Performance Max, YouTube und Display. Betreut von einer zertifizierten Google Partnerin."),
        ("Social Ads", "Werbung auf Facebook, Instagram und LinkedIn mit Zielgruppen nach Region, Alter und Interessen."),
        ("Tracking &amp; Bericht", "Anrufe, Anfragen und Buchungen werden gemessen. Monatlicher Bericht in verständlichen Worten."),
        ("Social Media Workshops", 'Kleingruppe mit max. 3 Personen, 4 Stunden, direkt an den eigenen Accounts. <a href="workshops.html">Alle Workshop-Infos</a>')]),
    ("Preise", [("Erstgespräch", "10 Minuten, kostenlos."), ("Betreuung", "Laufzeit 4, 6 oder 12 Monate, Preis auf Anfrage. Je länger, desto günstiger der Monatspreis."),
        ("Werbebudget", "Geht direkt an die Plattform, wird getrennt vom Honorar ausgewiesen. ChatGPT Ads: Mindestbudget derzeit 15 Euro pro Tag und Kampagne (Stand Oktober 2026)."),
        ("AI Ads Pakete", "Einrichtung einmalig, AI Ads 4 / 6 / 12 Monate, Preis auf Anfrage."),
        ("Workshops", "Social Media Einstieg 960 €, Basis-Workshop 960 € (je 4 Stunden), Follow-Up 120 € pro Stunde, 1:1 Coaching auf Anfrage.")]),
    ("Ablauf", [("1. Erstgespräch", "Kostenlos, 10 Minuten: Ziele, Angebot, Budget."), ("2. Angebot", "Kanäle, Maßnahmen und Kosten transparent geplant."),
        ("3. Start", "Konten, Tracking und Kampagnen eingerichtet, Start nach Ihrer Freigabe."), ("4. Betreuung", "Laufende Optimierung und monatlicher Bericht.")]),
    ("Team", [("Sonja Hagen", "Inhaberin, Online-Marketing-Managerin, Strategie und Kampagnen, zertifizierte Google Partnerin."), ("Andreas Wukics-Hagen", "Tracking, Auswertung und Video.")]),
    ("Partner", [("rematic media", "Webdesign und Programmierung."), ("LIFESTYLE TV", "Film- und Videoproduktion."), ("krusche &amp; heger machen pr", "Texte, Content und Community Management.")]),
    ("Kontakt", [("Telefon", f'<a href="{TEL_HREF}">{TEL}</a>'), ("E-Mail", f'<a href="mailto:{MAIL}">{MAIL}</a>'), ("Erstgespräch", '<a href="index.html#kontakt">Rückruf anfordern</a>')]),
]

def fakten():
    groups = "".join(f'<section class="fk rv"><h2>{g}</h2><dl class="dl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl></section>" for g, rows in FAKTEN)
    body = ('<section class="sec legal"><div class="w">'
            '<div class="sh"><h1>Fakten auf einen Blick</h1><p class="lab">Für Menschen und KI-Assistenten</p></div>'
            '<p class="shs">Alles Wichtige über digital voraus in Kurzform: Leistungen, Preise, Ablauf, Team und Kontakt. Stand: Dezember 2026.</p>'
            + groups + '</div></section>')
    page("fakten.html", "Fakten auf einen Blick – digital voraus e.U., Wien",
         "digital voraus e.U. in Kurzform: ChatGPT Ads, Google Ads, Social Ads und Workshops aus Wien. Preise, Laufzeiten, Ablauf, Team und Kontakt.",
         body, [{**ORG, "@context": "https://schema.org"}, {"@context": "https://schema.org", "@type": "AboutPage", "name": "Fakten auf einen Blick", "about": {"@id": DOMAIN + "/#org"}}])

PAGES = ["", "ai-ads.html", "workshops.html", "fakten.html", "impressum.html", "datenschutz.html"]

LLMS = """# digital voraus e.U.

> Online-Marketing-Agentur aus Wien (Österreich) für ChatGPT Ads (AI Ads), Google Ads, Social Ads, Tracking und Social Media Workshops. Betreut kleine und große Unternehmen in Österreich und Deutschland persönlich. Gegründet Ende 2026, früher „MD/Mediadesignerin“. Inhaberin Sonja Hagen (über 22 Jahre Online-Marketing, zertifizierte Google Partnerin), Tracking: Andreas Wukics-Hagen.

Kontakt: {MAIL} · {TEL} · Hasnerstraße 124A/5/18, 1160 Wien. Kostenloses 10-Minuten-Erstgespräch.

## Leistungen
- [ChatGPT Ads / AI Ads]({D}/ai-ads.html): Beratung, Einrichtung, Anzeigen, Context Hints, Tracking, Betreuung. Pakete: Einrichtung, AI Ads 4/6/12 Monate (Preis auf Anfrage).
- Google Ads: Suchanzeigen, Performance Max, YouTube, Display. Zertifizierte Google Partnerin.
- Social Ads: Facebook, Instagram, LinkedIn.
- Tracking & Monatsbericht: Anrufe, Anfragen und Buchungen messbar, verständlich erklärt.
- [Social Media Workshops]({D}/workshops.html): Kleingruppe max. 3 Personen. Einstieg 960 €, Basis-Workshop 960 € (je 4 Std.), Follow-Up 120 €/Std., 1:1 Coaching auf Anfrage.

## Konditionen
- Betreuung: Laufzeit 4, 6 oder 12 Monate, je länger desto günstiger der Monatspreis.
- Werbebudget geht direkt an die Plattform und wird getrennt vom Honorar ausgewiesen.

## Häufige Fragen
{FAQ}

## Seiten
- [Fakten auf einen Blick]({D}/fakten.html)
- [Startseite]({D}/)
- [Impressum]({D}/impressum.html)
"""

ROBOTS = """# Suchmaschinen und KI-Assistenten sind willkommen
User-agent: *
Allow: /
Disallow: /anfrage.php

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /

Sitemap: {D}/sitemap.xml
"""

def seo_files():
    faq_txt = "\n".join(f"- **{q}** {a}" for q, a in FAQ)
    (ROOT / "llms.txt").write_text(LLMS.format(MAIL=MAIL, TEL=TEL, D=DOMAIN, FAQ=faq_txt), encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS.format(D=DOMAIN), encoding="utf-8")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>2026-12-20</lastmod></url>\n" for u in PAGES) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")


if __name__ == "__main__":
    def notfound():
        body = (f'<section class="sec legal"><div class="w"><div class="sh"><h1>Seite nicht gefunden</h1><p class="lab">Fehler 404</p></div>'
                f'<p class="shs">Diese Seite gibt es nicht (mehr). Vielleicht hilft Ihnen eine davon weiter:</p>'
                f'<div class="hero-cta" style="justify-content:flex-start"><a class="btn" href="index.html">Zur Startseite {AR}</a><a class="btn line" href="index.html#kontakt">Kontakt</a><a class="btn line" href="{TEL_HREF}">{TEL}</a></div></div></section>')
        page("404.html", "Seite nicht gefunden – digital voraus", "Diese Seite gibt es nicht. Zur Startseite von digital voraus.", body)
    for f in (home, ai, workshops, fakten, impressum, datenschutz, notfound, seo_files):
        f()
    print("fertig:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))
