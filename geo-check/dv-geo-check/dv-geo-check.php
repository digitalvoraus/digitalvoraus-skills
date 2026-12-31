<?php
/**
 * Plugin Name: digital voraus GEO-Check
 * Description: Prüft Websites auf Google- und KI-Lesbarkeit. Zeigt einen Teil sofort, schickt die ganze Liste per E-Mail mit PDF.
 * Version: 1.2.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * Author: digital voraus
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* Einstellungen. Können in wp-config.php überschrieben werden. */
defined( 'DVGC_EMPFAENGER' ) || define( 'DVGC_EMPFAENGER', 'kontakt@digitalvoraus.com' );
defined( 'DVGC_KONTAKT_URL' ) || define( 'DVGC_KONTAKT_URL', 'https://www.digitalvoraus.com/anfrage/' );
defined( 'DVGC_CHECKS_PRO_STUNDE' ) || define( 'DVGC_CHECKS_PRO_STUNDE', 6 );    // je Besucher
defined( 'DVGC_CHECKS_PRO_TAG' ) || define( 'DVGC_CHECKS_PRO_TAG', 300 );        // gesamt
defined( 'DVGC_MAILS_PRO_TAG' ) || define( 'DVGC_MAILS_PRO_TAG', 5 );            // je E-Mail-Adresse

require_once __DIR__ . '/inc/class-dvgc-fetcher.php';
require_once __DIR__ . '/inc/class-dvgc-scanner.php';
require_once __DIR__ . '/inc/class-dvgc-drafts.php';
require_once __DIR__ . '/inc/class-dvgc-report.php';

foreach ( array( 'scan', 'mail' ) as $dvgc_action ) {
	add_action( 'wp_ajax_dvgc_' . $dvgc_action, 'dvgc_ajax_' . $dvgc_action );
	add_action( 'wp_ajax_nopriv_dvgc_' . $dvgc_action, 'dvgc_ajax_' . $dvgc_action );
}

function dvgc_post( $key ) {
	// phpcs:ignore WordPress.Security.NonceVerification -- öffentliches Formular, Schutz über Limits und Honeypot.
	return isset( $_POST[ $key ] ) && is_string( $_POST[ $key ] ) ? trim( wp_unslash( $_POST[ $key ] ) ) : '';
}

function dvgc_fail( $message, $status = 400 ) {
	wp_send_json_error( array( 'message' => $message ), $status );
}

/** Zählt einen Zugriff. Gibt false zurück, wenn das Limit erreicht ist. Speichert nur einen Hash. */
function dvgc_limit( $name, $value, $max, $seconds ) {
	$slot = (int) floor( time() / $seconds );
	$key  = 'dvgc_l_' . substr( wp_hash( $name . '|' . $value . '|' . $slot ), 0, 24 );
	$used = (int) get_transient( $key );
	if ( $used >= $max ) {
		return false;
	}
	set_transient( $key, $used + 1, $seconds );
	return true;
}

function dvgc_ip() {
	return isset( $_SERVER['REMOTE_ADDR'] ) ? (string) $_SERVER['REMOTE_ADDR'] : '';
}

/** Schritt 1: Website prüfen, nur den sichtbaren Teil zurückgeben. */
function dvgc_ajax_scan() {
	nocache_headers();
	if ( '' !== dvgc_post( 'firma_web' ) ) {
		dvgc_fail( 'Die Prüfung konnte nicht gestartet werden.' );
	}
	$url = DVGC_Fetcher::normalize( dvgc_post( 'url' ) );
	if ( ! $url ) {
		dvgc_fail( 'Bitte geben Sie eine gültige Webadresse ein, zum Beispiel www.ihre-website.at.' );
	}
	if ( ! dvgc_limit( 'scan', dvgc_ip(), DVGC_CHECKS_PRO_STUNDE, HOUR_IN_SECONDS ) ) {
		dvgc_fail( 'Sie haben gerade mehrere Websites geprüft. Bitte versuchen Sie es in einer Stunde wieder.', 429 );
	}
	if ( ! dvgc_limit( 'scan', 'gesamt', DVGC_CHECKS_PRO_TAG, DAY_IN_SECONDS ) ) {
		dvgc_fail( 'Heute wurden schon sehr viele Websites geprüft. Bitte versuchen Sie es morgen wieder.', 429 );
	}

	$scanner = new DVGC_Scanner();
	$report  = $scanner->run( $url );
	if ( is_wp_error( $report ) ) {
		dvgc_fail( $report->get_error_message(), 422 );
	}
	$id = wp_generate_password( 32, false );
	set_transient( 'dvgc_r3_' . $id, $report, 2 * HOUR_IN_SECONDS );
	wp_send_json_success( DVGC_Report::teaser( $report ) + array( 'id' => $id ) );
}

/** Schritt 2: ganze Liste per E-Mail schicken. */
function dvgc_ajax_mail() {
	nocache_headers();
	$id     = dvgc_post( 'id' );
	$email  = sanitize_email( dvgc_post( 'email' ) );
	$report = preg_match( '/^[A-Za-z0-9]{32}$/', $id ) ? get_transient( 'dvgc_r3_' . $id ) : false;
	if ( '' !== dvgc_post( 'firma_web' ) ) {
		dvgc_fail( 'Die E-Mail konnte nicht gesendet werden.' );
	}
	if ( ! is_email( $email ) ) {
		dvgc_fail( 'Bitte geben Sie eine gültige E-Mail-Adresse ein.' );
	}
	if ( ! is_array( $report ) ) {
		dvgc_fail( 'Die Auswertung ist abgelaufen. Bitte prüfen Sie Ihre Website noch einmal.', 410 );
	}
	if ( ! dvgc_limit( 'report', $id, 2, DAY_IN_SECONDS )
		|| ! dvgc_limit( 'mail', strtolower( $email ), DVGC_MAILS_PRO_TAG, DAY_IN_SECONDS )
		|| ! dvgc_limit( 'mailip', dvgc_ip(), 10, DAY_IN_SECONDS ) ) {
		dvgc_fail( 'Die Auswertung wurde schon gesendet. Bitte sehen Sie auch im Spam-Ordner nach.', 429 );
	}
	$report['drafts'] = DVGC_Drafts::build( $report );
	if ( ! DVGC_Report::send( $report, $email, '1' === dvgc_post( 'kontakt' ) ) ) {
		dvgc_fail( 'Die E-Mail konnte nicht gesendet werden. Bitte schreiben Sie uns an ' . DVGC_EMPFAENGER . '.', 500 );
	}
	wp_send_json_success();
}
