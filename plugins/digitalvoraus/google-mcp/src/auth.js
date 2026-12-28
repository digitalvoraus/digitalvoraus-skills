import { createHash, randomBytes } from "node:crypto";
import { spawn } from "node:child_process";
import { chmodSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { homedir } from "node:os";
import { dirname, join } from "node:path";

const G = "https://www.googleapis.com/auth/";
export const READ_SCOPES = [`${G}analytics.readonly`, `${G}adwords`, `${G}tagmanager.readonly`];
export const WRITE_SCOPES = [
  ...READ_SCOPES,
  `${G}analytics.edit`,
  `${G}tagmanager.edit.containers`,
  `${G}tagmanager.edit.containerversions`,
  `${G}tagmanager.publish`,
];

const credentialsPath = () =>
  process.env.DV_GOOGLE_CREDENTIALS_FILE || join(homedir(), ".config", "digitalvoraus-google", "credentials.json");

export function loadCredentials() {
  try {
    return JSON.parse(readFileSync(credentialsPath(), "utf8"));
  } catch (e) {
    if (e.code === "ENOENT") return null;
    throw new Error(`Zugangsdaten nicht lesbar (${credentialsPath()}): ${e.message}`);
  }
}

async function tokenRequest(params) {
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    body: new URLSearchParams(params),
    signal: AbortSignal.timeout(30_000),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (data.error === "invalid_grant") {
      throw new Error("Google-Login abgelaufen oder widerrufen. Login-Befehl (auth) erneut ausführen, siehe README.");
    }
    throw new Error(`Google-Login fehlgeschlagen: ${data.error_description || data.error || res.status}`);
  }
  return data;
}

let cached;
export async function accessToken() {
  if (cached && cached.expires > Date.now() + 60_000) return cached.token;
  const c = loadCredentials();
  if (!c) throw new Error("Noch nicht mit Google verbunden. Login-Befehl (auth) einmal ausführen, siehe README.");
  const t = await tokenRequest({
    grant_type: "refresh_token",
    client_id: c.client_id,
    client_secret: c.client_secret,
    refresh_token: c.refresh_token,
  });
  cached = { token: t.access_token, expires: Date.now() + t.expires_in * 1000 };
  return cached.token;
}

function openBrowser(url) {
  const [cmd, args] =
    process.platform === "darwin" ? ["open", [url]]
    : process.platform === "win32" ? ["rundll32", ["url.dll,FileProtocolHandler", url]]
    : ["xdg-open", [url]];
  spawn(cmd, args, { stdio: "ignore", detached: true }).on("error", () => {}).unref();
}

export async function login(clientFile, write) {
  const client = JSON.parse(readFileSync(clientFile, "utf8")).installed;
  if (!client) throw new Error('Falscher Client-Typ. In Google Cloud "Desktop-App" wählen.');

  const state = randomBytes(24).toString("base64url");
  const verifier = randomBytes(48).toString("base64url");
  const scopes = write ? WRITE_SCOPES : READ_SCOPES;

  const server = createServer();
  await new Promise((ok, fail) => server.once("error", fail).listen(0, "127.0.0.1", ok));
  const redirect = `http://127.0.0.1:${server.address().port}`;
  const url = `https://accounts.google.com/o/oauth2/v2/auth?${new URLSearchParams({
    client_id: client.client_id,
    redirect_uri: redirect,
    response_type: "code",
    scope: scopes.join(" "),
    access_type: "offline",
    prompt: "consent",
    state,
    code_challenge: createHash("sha256").update(verifier).digest("base64url"),
    code_challenge_method: "S256",
  })}`;
  console.log(`Browser öffnet sich. Falls nicht, Link öffnen:\n\n${url}\n`);
  openBrowser(url);

  let code;
  try {
    code = await new Promise((ok, fail) => {
      server.on("request", (req, res) => {
        const q = new URL(req.url, redirect).searchParams;
        res.setHeader("Content-Type", "text/plain; charset=utf-8");
        if (q.get("state") !== state) return res.writeHead(400).end("Ungültige Anfrage");
        res.end("Fertig. Fenster schließen, zurück zum Terminal.");
        q.get("code") ? ok(q.get("code")) : fail(new Error(`Login abgebrochen: ${q.get("error")}`));
      });
    });
  } finally {
    server.close();
    server.closeIdleConnections();
  }

  const t = await tokenRequest({
    grant_type: "authorization_code",
    code,
    code_verifier: verifier,
    client_id: client.client_id,
    client_secret: client.client_secret,
    redirect_uri: redirect,
  });
  const granted = (t.scope || "").split(" ");
  const missing = scopes.filter((s) => !granted.includes(s));
  if (missing.length) throw new Error(`Nicht alle Häkchen gesetzt. Es fehlt:\n${missing.join("\n")}\nNochmal starten.`);

  const file = credentialsPath();
  mkdirSync(dirname(file), { recursive: true, mode: 0o700 });
  writeFileSync(
    file,
    JSON.stringify({ client_id: client.client_id, client_secret: client.client_secret, refresh_token: t.refresh_token, write }, null, 2),
    { mode: 0o600 },
  );
  chmodSync(file, 0o600);
  console.log(`Verbunden (${write ? "Lesen + Schreiben" : "nur Lesen"}). Gespeichert: ${file}\nClaude neu starten.`);
}
