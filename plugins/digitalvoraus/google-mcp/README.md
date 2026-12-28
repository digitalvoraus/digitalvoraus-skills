# Google MCP: Analytics, Ads, Tag Manager

Läuft lokal auf deinem Rechner. Braucht Node.js 20 oder neuer.

## Einrichten (einmal)

1. [Google Cloud Console](https://console.cloud.google.com): Projekt anlegen.
2. Diese APIs aktivieren: Google Analytics Data API, Google Analytics Admin API, Google Ads API, Tag Manager API.
3. Google Ads API: auf der Übersichtsseite der API im selben Projekt Zugriff beantragen. Ein Developer-Token ist seit September 2026 nicht mehr nötig.
4. OAuth-Zustimmungsbildschirm einrichten. Mit Google Workspace: „Intern“. Sonst „Extern“ und **veröffentlichen**, im Teststatus läuft der Login nach 7 Tagen ab.
5. OAuth-Client anlegen, Typ **Desktop-App**, JSON herunterladen.
6. Im Ordner `google-mcp` einloggen.

Nur lesen:

```bash
node dist/server.cjs auth /pfad/zu/client_secret.json
```

Lesen und schreiben:

```bash
node dist/server.cjs auth /pfad/zu/client_secret.json --write
```

7. Claude neu starten.

Andreas und Sonja loggen sich jeweils selbst ein. Das heruntergeladene JSON nie ins Repo legen.

## Claude Code

Kommt mit dem Plugin `digitalvoraus` automatisch mit.

## Claude Desktop

In `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "google-marketing": {
      "command": "node",
      "args": ["/voller/pfad/google-mcp/dist/server.cjs"]
    }
  }
}
```

## Tools

| Bereich | Lesen | Schreiben (nur mit `--write`) |
|---|---|---|
| Analytics | Properties, Berichte, Echtzeit, Felder, Einrichtung | Key Event, benutzerdefinierte Dimension |
| Ads | Konten inkl. MCC, GAQL-Abfragen, Felder | `ads_mutate` (Standard: Testlauf) |
| Tag Manager | Container, Arbeitsbereiche, Elemente, Status, Live-Version | Anlegen, Ändern, Version, Veröffentlichen |

## Gut zu wissen

- Zugangsdaten liegen in `~/.config/digitalvoraus-google/credentials.json`. Anderer Ort: `DV_GOOGLE_CREDENTIALS_FILE`.
- Zugriff entziehen: [Google-Konto, Drittanbieter-Zugriff](https://myaccount.google.com/connections).
- Google Ads API läuft auf v26. Google schaltet Versionen nach etwa einem Jahr ab. Neuere Version: `DV_GOOGLE_ADS_VERSION=v27`.

## Entwickeln

`dist/server.cjs` ist gebaut und muss mit eingecheckt werden.

```bash
npm install
```

```bash
npm test
```
