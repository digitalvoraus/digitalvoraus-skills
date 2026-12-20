<?php
// Rückruf-Formular von digitalvoraus.com: schickt die Anfrage als E-Mail an kontakt@digitalvoraus.com.
// Läuft auf jedem Webhosting mit PHP und funktionierender mail()-Funktion (z. B. World4You).
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');

$EMPFAENGER = 'kontakt@digitalvoraus.com';
$ABSENDER   = 'website@digitalvoraus.com'; // Adresse der eigenen Domain, damit die Mail nicht im Spam landet

function feld($k, $max = 2000) {
    $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : '';
    $v = str_replace(["\r", "\0"], '', $v);
    return mb_substr($v, 0, $max);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }

// Spamschutz: verstecktes Feld muss leer sein, max. 5 Anfragen pro Stunde und IP
if (feld('website') !== '') { echo '{"ok":true}'; exit; }
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$lock = sys_get_temp_dir() . '/dv_anfrage_' . md5($ip);
$log = is_file($lock) ? array_filter(explode(',', (string)file_get_contents($lock)), fn($t) => $t > time() - 3600) : [];
if (count($log) >= 5) { http_response_code(429); echo '{"ok":false}'; exit; }

$name = feld('name', 120);
$kontakt = feld('kontakt', 160);
if ($name === '' || $kontakt === '') { http_response_code(422); echo '{"ok":false}'; exit; }

$firma = feld('firma', 160);
$interesse = feld('interesse', 200);
$nachricht = feld('nachricht', 3000);
$seite = feld('seite', 80);

$text = "Neue Rückruf-Anfrage über die Website\n\n"
      . "Name:       $name\n"
      . "Kontakt:    $kontakt\n"
      . "Firma:      $firma\n"
      . "Interesse:  $interesse\n"
      . "Seite:      $seite\n\n"
      . "Nachricht:\n$nachricht\n\n"
      . "---\nGesendet am " . date('d.m.Y H:i') . "\n";

$betreff = '=?UTF-8?B?' . base64_encode("Rückruf-Anfrage: $name") . '?=';
$header = "From: digital voraus Website <$ABSENDER>\r\n"
        . "Content-Type: text/plain; charset=UTF-8\r\n";
if (filter_var($kontakt, FILTER_VALIDATE_EMAIL)) { $header .= "Reply-To: $kontakt\r\n"; }

$ok = mail($EMPFAENGER, $betreff, $text, $header, '-f' . $ABSENDER);
if ($ok) { $log[] = time(); @file_put_contents($lock, implode(',', $log)); }
echo json_encode(['ok' => $ok]);
