<?php
/** Macht aus dem Ergebnis die Online-Vorschau, die E-Mail und das PDF. */
class DVGC_Report {

	const GROUPS = array( 'technik' => 'Technik', 'inhalt' => 'Inhalt', 'ki' => 'KI-Lesbarkeit' );
	const HINT   = 'Der Check prüft technische und inhaltliche Voraussetzungen. Er misst keine Google-Plätze und keine tatsächlichen Nennungen in KI-Antworten.';

	public static function level( $score ) {
		return $score >= 80 ? 'Gute Basis' : ( $score >= 55 ? 'Ausbaufähig' : 'Viel Potenzial' );
	}

	private static function todo( $report ) {
		return array_values( array_filter( $report['checks'], function ( $c ) {
			return in_array( $c['status'], array( 'fail', 'warn' ), true );
		} ) );
	}

	private static function done( $report ) {
		return array_values( array_filter( $report['checks'], function ( $c ) {
			return 'ok' === $c['status'];
		} ) );
	}

	/** Sofort sichtbarer Teil: Punkte und 3 Probleme, ohne Lösungen. */
	public static function teaser( $report ) {
		$todo   = self::todo( $report );
		$groups = array();
		foreach ( self::GROUPS as $k => $name ) {
			$groups[] = array( 'name' => $name, 'score' => $report['score'][ $k ] );
		}
		return array(
			'host'   => $report['host'],
			'pages'  => $report['pages'],
			'score'  => $report['score']['alle'],
			'level'  => self::level( $report['score']['alle'] ),
			'groups' => $groups,
			'top'    => array_map( function ( $c ) {
				return array( 'status' => $c['status'], 'title' => $c['title'], 'finding' => $c['finding'] );
			}, array_slice( $todo, 0, 3 ) ),
			'todo'   => count( $todo ),
			'ok'     => count( self::done( $report ) ),
		);
	}

	public static function send( $report, $email, $may_contact ) {
		$host = $report['host'];
		$file = self::pdf_file( $report );
		$from = 'From: digital voraus <' . DVGC_EMPFAENGER . '>';
		$sent = wp_mail(
			$email,
			'Ihr GEO- und SEO-Check für ' . $host,
			self::html( $report ),
			array( 'Content-Type: text/html; charset=UTF-8', $from ),
			$file ? array( $file ) : array()
		);
		if ( $sent ) {
			$todo = array_map( function ( $c ) {
				return '- ' . $c['title'];
			}, self::todo( $report ) );
			wp_mail(
				DVGC_EMPFAENGER,
				'Neuer GEO-Check: ' . $host . ' (' . $report['score']['alle'] . '/100)',
				"Website: $host\nE-Mail: $email\nKontakt erlaubt: " . ( $may_contact ? 'JA' : 'NEIN – nicht für Werbung anschreiben' )
					. "\nPunkte: {$report['score']['alle']} von 100\n\nOffene Punkte:\n" . implode( "\n", $todo ),
				array( $from, 'Reply-To: ' . $email ),
				$file ? array( $file ) : array()
			);
		}
		if ( $file ) {
			wp_delete_file( $file );
			@rmdir( dirname( $file ) );
		}
		return $sent;
	}

	/* ---------- E-Mail ---------- */

	public static function html( $report ) {
		$f    = 'font-family:Arial,Helvetica,sans-serif;';
		$todo = self::todo( $report );
		$s    = $report['score'];
		$rows = '';
		foreach ( $todo as $i => $c ) {
			$rows .= '<tr><td style="' . $f . 'padding:20px 0;border-top:1px solid #DDD5C7;color:#18243C;font-size:15px;line-height:22px">'
				. '<div style="font-size:13px;color:#7A5B26;font-weight:bold">' . ( 'fail' === $c['status'] ? 'Zuerst ändern' : 'Verbessern' ) . ' · ' . self::GROUPS[ $c['group'] ] . '</div>'
				. '<div style="font-size:18px;line-height:25px;font-weight:bold;padding:2px 0 6px">' . ( $i + 1 ) . '. ' . esc_html( $c['title'] ) . '</div>'
				. esc_html( $c['finding'] ) . '<div style="padding-top:8px"><strong>Was tun:</strong> ' . esc_html( $c['fix'] ) . '</div></td></tr>';
		}
		$groups = '';
		foreach ( self::GROUPS as $k => $name ) {
			$groups .= '<td style="' . $f . 'color:#F7F3EC;font-size:14px;padding-right:22px">' . $name . '<br><strong style="font-size:20px">' . $s[ $k ] . '</strong></td>';
		}
		$ok = implode( ' · ', array_map( function ( $c ) {
			return esc_html( $c['title'] );
		}, self::done( $report ) ) );
		return '<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#F7F3EC">'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 12px">'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:620px">'
			. '<tr><td style="background:#18243C;padding:32px 28px;' . $f . 'color:#F7F3EC"><div style="font-size:15px">Ihr Check für ' . esc_html( $report['host'] ) . '</div>'
			. '<div style="font-size:46px;line-height:56px;font-weight:bold">' . $s['alle'] . ' <span style="font-size:20px;font-weight:normal">von 100 Punkten</span></div>'
			. '<div style="font-family:Georgia,serif;font-style:italic;font-size:24px;color:#C3A16A;padding-bottom:18px">' . self::level( $s['alle'] ) . '</div>'
			. '<table role="presentation" cellpadding="0" cellspacing="0"><tr>' . $groups . '</tr></table></td></tr>'
			. '<tr><td style="background:#FFFFFF;padding:28px"><div style="' . $f . 'font-size:22px;line-height:30px;font-weight:bold;color:#18243C;padding-bottom:18px">'
			. ( $todo ? 'Ihre Liste: ' . count( $todo ) . ( 1 === count( $todo ) ? ' Punkt' : ' Punkte' ) . ' zum Verbessern' : 'Keine offenen Punkte gefunden' ) . '</div>'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">' . $rows . '</table>'
			. '<div style="' . $f . 'font-size:15px;line-height:22px;color:#18243C;border-top:1px solid #DDD5C7;padding:20px 0"><strong>Das passt schon:</strong> ' . $ok . '</div>'
			. '<div style="' . $f . 'font-size:15px;line-height:22px;color:#18243C;padding-bottom:20px">Sie möchten die Liste mit uns durchgehen? Das 10-Minuten-Erstgespräch ist kostenlos.</div>'
			. '<a href="' . esc_url( DVGC_KONTAKT_URL ) . '" style="' . $f . 'display:inline-block;background:#C3A16A;color:#18243C;font-weight:bold;font-size:15px;text-decoration:none;padding:14px 22px">Erstgespräch anfragen</a></td></tr>'
			. '<tr><td style="' . $f . 'font-size:13px;line-height:19px;color:#4A5468;padding:20px 28px">' . self::HINT . ' Geprüft am ' . esc_html( $report['date'] ) . ', ' . (int) $report['pages'] . ( 1 === $report['pages'] ? ' Seite' : ' Seiten' ) . '.<br><br>'
			. 'Sie erhalten diese E-Mail, weil die Auswertung mit Ihrer Adresse angefordert wurde. Waren Sie das nicht, können Sie sie löschen.<br><br>'
			. 'digital voraus e.U. · Hasnerstraße 124A/5/18, 1160 Wien · ' . esc_html( DVGC_EMPFAENGER ) . '</td></tr></table></td></tr></table></body></html>';
	}

	/* ---------- PDF ---------- */

	private static function pdf_file( $report ) {
		$dir = trailingslashit( get_temp_dir() ) . 'dvgc-' . wp_generate_password( 20, false );
		if ( ! wp_mkdir_p( $dir ) ) {
			return '';
		}
		$file = $dir . '/GEO-Check-' . preg_replace( '/[^a-z0-9.-]/', '', $report['host'] ) . '.pdf';
		try {
			self::pdf( $report )->Output( 'F', $file );
			return $file;
		} catch ( Throwable $e ) {
			error_log( 'DV GEO-Check, PDF: ' . $e->getMessage() );
			return ''; // Die E-Mail enthält die ganze Liste auch ohne PDF.
		}
	}

	private static function t( $text ) {
		$out = @iconv( 'UTF-8', 'windows-1252//TRANSLIT//IGNORE', $text );
		return false === $out ? mb_convert_encoding( $text, 'Windows-1252', 'UTF-8' ) : $out;
	}

	public static function pdf( $report ) {
		if ( ! class_exists( 'FPDF' ) ) {
			require_once dirname( __DIR__ ) . '/lib/fpdf.php';
		}
		require_once __DIR__ . '/class-dvgc-pdf.php';
		$p = new DVGC_PDF();
		$p->SetTitle( self::t( 'GEO- und SEO-Check ' . $report['host'] ) );
		$p->AliasNbPages();
		$p->SetMargins( 20, 20, 20 );
		$p->SetAutoPageBreak( true, 24 );
		$p->AddPage();
		$s = $report['score'];

		$p->SetFillColor( 24, 36, 60 );
		$p->Rect( 0, 0, 210, 84, 'F' );
		$p->SetTextColor( 247, 243, 236 );
		$p->SetFont( 'Helvetica', '', 12 );
		$p->SetXY( 20, 18 );
		$p->Cell( 0, 7, self::t( 'GEO- und SEO-Check für ' . $report['host'] ), 0, 1 );
		$p->SetFont( 'Helvetica', 'B', 40 );
		$p->Cell( 0, 19, $s['alle'] . ' / 100', 0, 1 );
		$p->SetFont( 'Times', 'I', 20 );
		$p->SetTextColor( 195, 161, 106 );
		$p->Cell( 0, 10, self::t( self::level( $s['alle'] ) ), 0, 1 );
		$p->SetTextColor( 247, 243, 236 );
		$x = 20;
		foreach ( self::GROUPS as $k => $name ) {
			$p->SetXY( $x, 62 );
			$p->SetFont( 'Helvetica', '', 10 );
			$p->Cell( 50, 5, self::t( $name ), 0, 2 );
			$p->SetFont( 'Helvetica', 'B', 15 );
			$p->Cell( 50, 8, (string) $s[ $k ] );
			$x += 50;
		}
		$p->SetXY( 20, 94 );
		$p->SetTextColor( 24, 36, 60 );
		$todo = self::todo( $report );
		$p->SetFont( 'Helvetica', 'B', 17 );
		$p->Cell( 0, 10, self::t( $todo ? 'Was Sie ändern können' : 'Keine offenen Punkte gefunden' ), 0, 1 );
		$p->Ln( 2 );
		foreach ( $todo as $i => $c ) {
			$p->item(
				self::t( ( 'fail' === $c['status'] ? 'Zuerst ändern' : 'Verbessern' ) . ' · ' . self::GROUPS[ $c['group'] ] ),
				self::t( ( $i + 1 ) . '. ' . $c['title'] ),
				self::t( $c['finding'] ),
				self::t( 'Was tun: ' . $c['fix'] )
			);
		}
		$ok = implode( ' · ', array_column( self::done( $report ), 'title' ) );
		$p->item( '', self::t( 'Das passt schon' ), self::t( $ok ), '' );
		foreach ( $report['checks'] as $c ) {
			if ( 'info' === $c['status'] ) {
				$p->item( self::t( 'Zur Info' ), self::t( $c['title'] ), self::t( $c['finding'] ), self::t( $c['fix'] ) );
			}
		}
		$p->item( '', self::t( 'So geht es weiter' ), self::t( 'Wir gehen die Liste gern mit Ihnen durch. Das 10-Minuten-Erstgespräch ist kostenlos: ' . DVGC_KONTAKT_URL ), self::t( self::HINT . ' Geprüft am ' . $report['date'] . '.' ) );
		return $p;
	}
}
