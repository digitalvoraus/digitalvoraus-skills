<?php
/** Macht aus dem Ergebnis die Online-Vorschau, die E-Mail und das PDF. */
class DVGC_Report {

	const NAMES  = array( 'google' => 'Google', 'chatgpt' => 'ChatGPT', 'andere' => 'Andere KI-Suchen' );
	const WORDS  = array( 'ja' => 'Ja', 'teils' => 'Teilweise', 'nein' => 'Nein' );
	const HINT   = 'Andere KI-Suchen: Perplexity, Claude, Bing und Copilot. Der Check prüft Zugang und Verständlichkeit. Er misst keine Google-Plätze und keine tatsächlichen Nennungen in KI-Antworten. Eine Firewall kann einzelne Suchen zusätzlich blockieren, das sehen wir von außen nicht.';

	/** Wen ein Punkt betrifft, als Text. */
	private static function who( $check ) {
		return 3 === count( $check['who'] ) ? 'Google, ChatGPT und andere' : implode( ' und ', array_map( function ( $w ) {
			return 'andere' === $w ? 'andere KI-Suchen' : self::NAMES[ $w ];
		}, $check['who'] ) );
	}

	/** Offene Punkte für Kunden. Mit $intern auch die nur internen. */
	private static function todo( $report, $intern = false ) {
		return array_values( array_filter( $report['checks'], function ( $c ) use ( $intern ) {
			return ( $intern || ! $c['intern'] ) && in_array( $c['status'], array( 'fail', 'warn' ), true );
		} ) );
	}

	private static function done( $report ) {
		return array_values( array_filter( $report['checks'], function ( $c ) {
			return 'ok' === $c['status'];
		} ) );
	}

	/** Sofort sichtbarer Teil: Antwort je Suche, Punkte und 3 Probleme, ohne Lösungen. */
	public static function teaser( $report ) {
		$todo    = self::todo( $report );
		$answers = array();
		foreach ( $report['answers'] as $k => $a ) {
			$answers[] = array( 'name' => self::NAMES[ $k ], 'is' => $a['is'], 'word' => self::WORDS[ $a['is'] ], 'why' => $a['why'] );
		}
		return array(
			'host'    => $report['host'],
			'pages'   => $report['pages'],
			'score'   => $report['score'],
			'answers' => $answers,
			'top'     => array_map( function ( $c ) {
				return array( 'status' => $c['status'], 'title' => $c['title'], 'finding' => $c['finding'], 'who' => self::who( $c ) );
			}, array_slice( $todo, 0, 3 ) ),
			'todo'    => count( $todo ),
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
			$list = self::pdf_file( $report, true );
			$todo = array();
			foreach ( self::todo( $report, true ) as $i => $c ) {
				$todo[] = ( $i + 1 ) . '. [' . self::prio( $c )[0] . '] ' . $c['title'];
			}
			$read = array();
			foreach ( $report['answers'] as $k => $a ) {
				$read[] = self::NAMES[ $k ] . ': ' . self::WORDS[ $a['is'] ];
			}
			wp_mail(
				DVGC_EMPFAENGER,
				'Neuer GEO-Check: ' . $host . ' (' . $report['score'] . '/100)',
				"Website: $host\nE-Mail: $email\nKontakt erlaubt: " . ( $may_contact ? 'JA' : 'NEIN – nicht für Werbung anschreiben' )
					. "\n\n" . implode( "\n", $read ) . "\nPunkte: {$report['score']} von 100\n\nTo-do nach Priorität (Details im Anhang):\n" . implode( "\n", $todo ),
				array( $from, 'Reply-To: ' . $email ),
				array_values( array_filter( array( $list, $file ) ) )
			);
		}
		foreach ( array_filter( array( $file, isset( $list ) ? $list : '' ) ) as $tmp ) {
			wp_delete_file( $tmp );
			@rmdir( dirname( $tmp ) );
		}
		return $sent;
	}

	/* ---------- E-Mail ---------- */

	public static function html( $report ) {
		$f    = 'font-family:Arial,Helvetica,sans-serif;';
		$todo = self::todo( $report );
		$rows = '';
		foreach ( $todo as $i => $c ) {
			$rows .= '<tr><td style="' . $f . 'padding:20px 0;border-top:1px solid #DDD5C7;color:#18243C;font-size:15px;line-height:22px">'
				. '<div style="font-size:13px;color:#7A5B26;font-weight:bold">' . ( 'fail' === $c['status'] ? 'Zuerst ändern' : 'Verbessern' ) . ' · Betrifft ' . self::who( $c ) . '</div>'
				. '<div style="font-size:18px;line-height:25px;font-weight:bold;padding:2px 0 6px">' . ( $i + 1 ) . '. ' . esc_html( $c['title'] ) . '</div>'
				. esc_html( $c['finding'] ) . '<div style="padding-top:8px"><strong>Was tun:</strong> ' . esc_html( $c['fix'] ) . '</div></td></tr>';
		}
		$read = '';
		foreach ( $report['answers'] as $k => $a ) {
			$read .= '<tr><td style="' . $f . 'color:#F7F3EC;font-size:15px;line-height:22px;padding:14px 0;border-top:1px solid #46516A">'
				. '<span style="font-size:17px">' . self::NAMES[ $k ] . ': </span><span style="font-family:Georgia,serif;font-style:italic;font-size:26px;line-height:32px;color:#C3A16A">' . self::WORDS[ $a['is'] ] . '</span><br>' . esc_html( $a['why'] ) . '</td></tr>';
		}
		$ok = implode( ' · ', array_map( function ( $c ) {
			return esc_html( $c['title'] );
		}, self::done( $report ) ) );
		return '<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#F7F3EC">'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 12px">'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:620px">'
			. '<tr><td style="background:#18243C;padding:32px 28px;' . $f . 'color:#F7F3EC"><div style="font-size:15px">Ihr Check für ' . esc_html( $report['host'] ) . '</div>'
			. '<div style="font-size:28px;line-height:36px;padding:6px 0 18px">Kann man Ihre Website gut lesen?</div>'
			. '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">' . $read . '</table>'
			. '<div style="font-size:15px;border-top:1px solid #46516A;padding-top:14px">Gesamt: <strong>' . $report['score'] . ' von 100 Punkten</strong></div></td></tr>'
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

	private static function pdf_file( $report, $intern = false ) {
		$dir = trailingslashit( get_temp_dir() ) . 'dvgc-' . wp_generate_password( 20, false );
		if ( ! wp_mkdir_p( $dir ) ) {
			return '';
		}
		$file = $dir . ( $intern ? '/Todo-intern-' : '/GEO-Check-' ) . preg_replace( '/[^a-z0-9.-]/', '', $report['host'] ) . '.pdf';
		try {
			( $intern ? self::todo_pdf( $report ) : self::pdf( $report ) )->Output( 'F', $file );
			return $file;
		} catch ( Throwable $e ) {
			error_log( 'DV GEO-Check, PDF: ' . $e->getMessage() );
			return ''; // Die E-Mail enthält die ganze Liste auch ohne PDF.
		}
	}

	private static function t( $text ) {
		// Emojis und Symbole kennt die PDF-Schrift nicht.
		$text = trim( preg_replace( '/[\x{2190}-\x{21FF}\x{2300}-\x{2BFF}\x{FE00}-\x{FE0F}\x{200D}\x{1F000}-\x{1FAFF}]+ ?/u', '', $text ) );
		$out = @iconv( 'UTF-8', 'windows-1252//TRANSLIT//IGNORE', $text );
		return false === $out ? mb_convert_encoding( $text, 'Windows-1252', 'UTF-8' ) : $out;
	}

	/** Stufe für die interne Liste: Wort und Farbe. */
	private static function prio( $c ) {
		if ( 'fail' === $c['status'] && $c['weight'] >= 2 ) {
			return array( 'Hoch', array( 200, 40, 40 ) );
		}
		return $c['weight'] >= 2 ? array( 'Mittel', array( 232, 135, 30 ) ) : array( 'Niedrig', array( 226, 190, 50 ) );
	}

	private static function new_pdf( $title ) {
		if ( ! class_exists( 'FPDF' ) ) {
			require_once dirname( __DIR__ ) . '/lib/fpdf.php';
		}
		require_once __DIR__ . '/class-dvgc-pdf.php';
		$p = new DVGC_PDF();
		$p->SetTitle( self::t( $title ) );
		return $p;
	}

	/** Interne Gesprächsliste: Priorität, Problem, Lösung. Geht nur an digital voraus. */
	public static function todo_pdf( $report ) {
		$p = self::new_pdf( 'To-do ' . $report['host'] );
		$p->AliasNbPages();
		$p->SetMargins( 20, 18, 20 );
		$p->SetAutoPageBreak( true, 24 );
		$p->AddPage();
		$p->SetTextColor( 24, 36, 60 );
		$p->SetFont( 'Helvetica', 'B', 18 );
		$p->Cell( 0, 9, self::t( 'To-do: ' . $report['host'] ), 0, 1 );
		$p->SetFont( 'Helvetica', '', 10.5 );
		$read = array();
		foreach ( $report['answers'] as $k => $a ) {
			$read[] = self::NAMES[ $k ] . ': ' . self::WORDS[ $a['is'] ];
		}
		$p->MultiCell( 0, 5.5, self::t( 'Intern, für das Gespräch. ' . $report['date'] . ' · ' . $report['score'] . ' von 100 Punkten' . "\n" . implode( '  ·  ', $read ) ), 0, 'L' );
		$p->Ln( 4 );
		$p->row( null, 'Prio', '', 'Problem', '', self::t( 'Was tun' ) );
		foreach ( self::todo( $report, true ) as $i => $c ) {
			$prio = self::prio( $c );
			$p->row( $prio[1], ( $i + 1 ) . '', $prio[0], self::t( $c['title'] ), self::t( $c['finding'] . ( $c['pages'] ? "\n" . implode( "\n", $c['pages'] ) : '' ) ), self::t( $c['fix'] ) );
		}
		if ( ! self::todo( $report, true ) ) {
			$p->row( null, '', '', 'Keine offenen Punkte gefunden', '', '' );
		}
		$p->Ln( 8 );
		$p->manual( self::t( 'Vor dem Gespräch von Hand prüfen' ), array_map( array( __CLASS__, 't' ), array(
			'Firmenname googeln: Erscheint die Website? Gibt es ein Google-Unternehmensprofil?',
			'ChatGPT nach der Leistung und Region fragen: Wird die Firma genannt?',
			'Einträge in Branchenverzeichnissen (Herold, Clutch, OMR): vorhanden und aktuell?',
			'Alte Domain oder zweite Website mit gleichen Inhalten?',
			'Referenzen mit Zahlen: vorhanden und auf der richtigen Website?',
			'Zugang zur Google Search Console anfragen.',
		) ) );
		if ( ! empty( $report['drafts'] ) ) {
			self::drafts( $p, $report['drafts'] );
		}
		return $p;
	}

	public static function pdf( $report ) {
		$p = self::new_pdf( 'GEO- und SEO-Check ' . $report['host'] );
		$p->AliasNbPages();
		$p->SetMargins( 20, 20, 20 );
		$p->SetAutoPageBreak( true, 24 );
		$p->AddPage();

		$p->SetFillColor( 24, 36, 60 );
		$p->Rect( 0, 0, 210, 112, 'F' );
		$p->SetTextColor( 247, 243, 236 );
		$p->SetFont( 'Helvetica', '', 12 );
		$p->SetXY( 20, 18 );
		$p->Cell( 0, 7, self::t( 'GEO- und SEO-Check für ' . $report['host'] ), 0, 1 );
		$p->SetFont( 'Helvetica', '', 23 );
		$p->Cell( 0, 13, self::t( 'Kann man Ihre Website gut lesen?' ), 0, 1 );
		$y = 43;
		foreach ( $report['answers'] as $k => $a ) {
			$p->SetDrawColor( 70, 81, 106 );
			$p->Line( 20, $y, 190, $y );
			$p->SetTextColor( 247, 243, 236 );
			$p->SetFont( 'Helvetica', 'B', 11 );
			$p->SetXY( 20, $y + 3 );
			$p->Cell( 42, 10, self::t( self::NAMES[ $k ] ) );
			$p->SetTextColor( 195, 161, 106 );
			$p->SetFont( 'Times', 'I', 21 );
			$p->Cell( 36, 10, self::WORDS[ $a['is'] ] );
			$p->SetTextColor( 247, 243, 236 );
			$p->SetFont( 'Helvetica', '', 10 );
			$p->SetXY( 98, $y + 4 );
			$p->MultiCell( 92, 4.6, self::t( $a['why'] ), 0, 'L' );
			$y += 18;
		}
		$p->Line( 20, $y, 190, $y );
		$p->SetXY( 20, $y + 3 );
		$p->SetFont( 'Helvetica', 'B', 11 );
		$p->Cell( 0, 7, 'Gesamt: ' . $report['score'] . ' von 100 Punkten' );
		$p->SetXY( 20, 120 );
		$p->SetTextColor( 24, 36, 60 );
		$todo = self::todo( $report );
		$p->SetFont( 'Helvetica', 'B', 17 );
		$p->Cell( 0, 10, self::t( $todo ? 'Was Sie ändern können' : 'Keine offenen Punkte gefunden' ), 0, 1 );
		$p->Ln( 2 );
		foreach ( $todo as $i => $c ) {
			$p->item(
				self::t( ( 'fail' === $c['status'] ? 'Zuerst ändern' : 'Verbessern' ) . ' · Betrifft ' . self::who( $c ) ),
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

	/** Texte und Code zum Kopieren. Nur in der internen Liste. */
	private static function drafts( $p, $d ) {
		$p->AddPage();
		$p->headline( self::t( 'Titel und Beschreibungen je Seite' ), self::t( 'Automatische Entwürfe aus den Texten der Kundenwebsite. Vor der Weitergabe lesen und anpassen. Was wir nicht wissen, steht in [eckigen Klammern]. In WordPress mit Yoast: Seite bearbeiten, Yoast SEO, Suchergebnis-Vorschau.' ) );
		foreach ( $d['pages'] as $x ) {
			$p->page_texts( self::t( $x['path'] ), array(
				array( 'Titel', self::t( $x['title'] ), mb_strlen( $x['title'] ), self::t( $x['tprob'] ), self::t( $x['tnew'] ), mb_strlen( $x['tnew'] ) ),
				array( 'Beschreibung', self::t( $x['desc'] ), mb_strlen( $x['desc'] ), self::t( $x['dprob'] ), self::t( $x['dnew'] ), mb_strlen( $x['dnew'] ) ),
			) );
		}
		$p->AddPage();
		$p->headline( self::t( 'Firmendaten als Schema' ), self::t( 'Auf der Startseite einfügen, in Elementor mit dem Widget „HTML“. Die Angaben stammen von der Website und aus dem Impressum. Bitte jede Zeile prüfen und die Klammern ersetzen. „LocalBusiness“ passt für Betriebe mit Standort, sonst „Organization“ verwenden. Gibt ein SEO-Plugin schon Firmendaten aus, dort ergänzen statt doppelt einbauen.' ) );
		$p->code( self::t( $d['schema'] ) );
		if ( $d['robots'] ) {
			$p->headline( self::t( 'Zugang in der robots.txt öffnen' ), self::t( 'Diese Suchen sind gesperrt. Block in die robots.txt einfügen und vorhandene Sperren für dieselben Namen löschen.' ) );
			$p->code( self::t( $d['robots'] ) );
		}
		$p->headline( self::t( 'Nach dem Einbau prüfen' ), self::t( "Schema: https://validator.schema.org/\nGoogle-Darstellung: https://search.google.com/test/rich-results\nDanach die geänderten Seiten in der Google Search Console neu prüfen lassen." ) );
	}
}
