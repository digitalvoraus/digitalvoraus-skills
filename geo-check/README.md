# GEO-Check für digitalvoraus.com

Besucher geben ihre Webadresse ein, sehen sofort je eine Antwort für Google, ChatGPT und andere KI-Suchen plus die 3 wichtigsten Probleme und bekommen die ganze Liste per E-Mail mit PDF.

## Einbau

1. WordPress: **Plugins → Installieren → Plugin hochladen**, `dv-geo-check.zip` wählen, aktivieren.
2. Neue Seite anlegen, zum Beispiel `/geo-check/`. Seitenlayout: **Elementor volle Breite**.
3. Container mit voller Breite und Innenabstand 0 einfügen, darin das Widget **HTML**.
4. Den ganzen Inhalt von `elementor-geo-check.html` einfügen und veröffentlichen.
5. Eigene Website prüfen und Liste an die eigene Adresse senden.

Kommt keine E-Mail an oder landet sie im Spam: SMTP-Plugin einrichten und über das Postfach `kontakt@digitalvoraus.com` senden.

## Update

1. Neue `dv-geo-check.zip` hochladen, „Aktuelle durch hochgeladene ersetzen“ wählen.
2. Im HTML-Widget den alten Inhalt ganz durch den neuen `elementor-geo-check.html` ersetzen.

Immer beides zusammen aktualisieren.

## Einstellungen

Optional in `wp-config.php`, vor „That's all“:

```php
define( 'DVGC_EMPFAENGER', 'kontakt@digitalvoraus.com' ); // Absender und Kopie der Anfrage
define( 'DVGC_KONTAKT_URL', 'https://www.digitalvoraus.com/anfrage/' );
define( 'DVGC_CHECKS_PRO_STUNDE', 6 );  // je Besucher
define( 'DVGC_CHECKS_PRO_TAG', 300 );   // gesamt
define( 'DVGC_MAILS_PRO_TAG', 5 );      // je E-Mail-Adresse
```

## Daten

- Auswertungen liegen 2 Stunden als Transient in WordPress, ohne E-Mail-Adresse.
- Für Limits werden nur Hashes von IP- und E-Mail-Adresse gespeichert, höchstens 1 Tag.
- Jede Anfrage geht als Kopie an `DVGC_EMPFAENGER`. Darin steht, ob Kontaktaufnahme erlaubt ist. Im Anhang: interne To-do-Liste nach Priorität und das Kunden-PDF. Die interne Liste enthält Entwürfe für Titel, Beschreibungen (bis zu 12 Seiten) und Schema. Der Kunde bekommt diese Entwürfe nicht.
- Nach dem Versand meldet die Seite `geo_check_lead` an den `dataLayer` (Google Tag Manager), ohne persönliche Daten.

## Textvorschlag für die Datenschutzerklärung

Entwurf, bitte rechtlich prüfen lassen:

> **GEO-Check.** Wenn Sie unseren GEO-Check nutzen, ruft unser Server die von Ihnen eingegebene Website auf und wertet öffentlich zugängliche Inhalte aus. Das Ergebnis speichern wir für 2 Stunden. Fordern Sie die Auswertung per E-Mail an, verarbeiten wir Ihre E-Mail-Adresse, um sie zu senden, und erhalten eine Kopie der Anfrage (Art. 6 Abs. 1 lit. b DSGVO). Zum Schutz vor Missbrauch speichern wir Ihre IP-Adresse und Ihre E-Mail-Adresse als Hashwert für höchstens einen Tag (Art. 6 Abs. 1 lit. f DSGVO). Zu Ihrem Ergebnis kontaktieren wir Sie nur, wenn Sie zugestimmt haben (Art. 6 Abs. 1 lit. a DSGVO). Sie können die Zustimmung jederzeit per E-Mail an kontakt@digitalvoraus.com widerrufen. Kopien der Anfragen löschen wir nach [Zeitraum eintragen].

## ZIP bauen

```bash
cd geo-check && zip -r dv-geo-check.zip dv-geo-check
```

Die PDF-Bibliothek in `dv-geo-check/lib` ist FPDF 1.9, Lizenz liegt bei.
