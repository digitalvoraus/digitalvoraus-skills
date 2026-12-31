<?php
/**
 * Entwürfe für die interne To-do-Liste: Titel, Beschreibungen, Schema, robots.txt.
 * Nutzt nur Texte und Angaben von der Website des Kunden. Was fehlt, steht in [eckigen Klammern].
 */
class DVGC_Drafts {

	const MAX_PAGES = 12;
	const GENERIC   = '/^(home|start|startseite|willkommen|homepage|index|herzlich willkommen)\b/iu';

	/** Nur das Nötige einer Seite behalten. */
	public static function slim( $p ) {
		$h1 = '';
		foreach ( $p['heads'] as $h ) {
			if ( 'h1' === $h[0] && self::usable( $h[1] ) ) {
				$h1 = $h[1];
				break;
			}
		}
		return array( 'url' => $p['url'], 'title' => $p['title'], 'desc' => $p['desc'], 'h1' => $h1, 'paras' => array_slice( $p['paras'], 0, 8 ), 'robots' => $p['robots'] );
	}

	/** Taugt diese Überschrift als Titel? Slogans und Allgemeines nicht. */
	private static function usable( $t ) {
		$n = mb_strlen( $t );
		return $n >= 5 && $n <= 48 && ! preg_match( self::GENERIC, $t ) && ! preg_match( '/[.!?…]/u', $t ) && ! preg_match( '/^\d/', $t );
	}

	private static function clean( $t ) {
		$t = preg_replace( '#(https?://|www\.)\S+#i', '', wp_strip_all_tags( (string) $t ) );
		$t = str_replace( "\u{00AD}", '', $t ); // weiche Trennzeichen
		return trim( preg_replace( '/\s+/u', ' ', $t ) );
	}

	/** Lädt weitere Seiten und das Impressum und baut alle Entwürfe. */
	public static function build( $report ) {
		$d     = $report['draft'];
		$host  = $report['host'];
		$fetch = new DVGC_Fetcher( 20 );
		$pages = array();
		foreach ( $d['pages'] as $p ) {
			$pages[ untrailingslashit( $p['url'] ) ] = $p;
		}
		$legal  = self::legal( $d['home'], $host, $fetch );
		$failed = 0;
		foreach ( DVGC_Scanner::candidates( $d['home'], $host ) as $key => $u ) {
			if ( count( $pages ) >= self::MAX_PAGES || $failed > 3 || $fetch->time_left() < 2 ) {
				break;
			}
			if ( isset( $pages[ $key ] ) ) {
				continue;
			}
			$r = $fetch->get( $u, 5 );
			$p = ! is_wp_error( $r ) && 200 === $r['status'] && DVGC_Scanner::same_host( wp_parse_url( $r['url'], PHP_URL_HOST ), $host ) ? DVGC_Scanner::parse( $r ) : null;
			if ( $p ) {
				$pages += array( untrailingslashit( $p['url'] ) => self::slim( $p ) );
			} else {
				$failed++;
			}
		}
		$pages = array_values( $pages );
		$firm  = self::firm( $d, $pages, $host );
		return array(
			'firm'   => $firm,
			'city'   => $legal['city'],
			'pages'  => self::texts( $pages, $d['home']['links'], $firm, $legal['city'] ),
			'schema' => self::schema( $d, $firm, $legal, $host ),
			'legal'  => $legal,
			'robots' => self::robots( $d['robots'] ),
		);
	}

	private static function firm( $d, $pages, $host ) {
		// Name aus dem Schema nur nehmen, wenn er zu Domain oder Website-Name passt.
		$flat = function ( $t ) {
			return preg_replace( '/[^a-z0-9]/', '', strtr( mb_strtolower( $t ), array( 'ä' => 'ae', 'ö' => 'oe', 'ü' => 'ue', 'ß' => 'ss' ) ) );
		};
		$name = isset( $d['org']['name'] ) ? mb_substr( self::clean( $d['org']['name'] ), 0, 50 ) : '';
		$dom  = $flat( preg_replace( '/^www\.|\.[a-z]+$/', '', $host ) );
		foreach ( preg_split( '/[\s\/]+/', $name ) as $word ) {
			if ( ( strlen( $flat( $word ) ) >= 4 && false !== strpos( $dom, $flat( $word ) ) ) || ( '' !== $flat( $name ) && $flat( $name ) === $flat( $d['site'] ) ) ) {
				return $name;
			}
		}
		// Gleicher Schluss in mehreren Titeln ist fast immer der Firmenname.
		$ends = array();
		foreach ( $pages as $p ) {
			$parts = preg_split( '/\s+[|–—·•-]\s+/u', $p['title'] );
			if ( count( $parts ) > 1 ) {
				$ends[] = self::clean( end( $parts ) );
			}
		}
		$count = array_count_values( array_filter( $ends ) );
		arsort( $count );
		foreach ( $count as $end => $n ) {
			foreach ( preg_split( '/[\s\/]+/', (string) $end ) as $word ) {
				if ( $n > 1 && mb_strlen( $end ) <= 40 && strlen( $flat( $word ) ) >= 4 && false !== strpos( $dom, $flat( $word ) ) ) {
					return (string) $end;
				}
			}
		}
		return $d['site'] ? mb_substr( self::clean( $d['site'] ), 0, 50 ) : preg_replace( '/^www\./', '', $host );
	}

	/** Adresse, Telefon und E-Mail aus dem Impressum. */
	private static function legal( $home, $host, $fetch ) {
		$out = array( 'street' => '', 'zip' => '', 'city' => '', 'phone' => '', 'email' => '' );
		foreach ( $home['links'] as $l ) {
			if ( ! preg_match( '/impressum|imprint/i', $l[0] . ' ' . $l[1] ) || preg_match( '/^(#|mailto:|tel:|javascript:)/i', $l[0] ) ) {
				continue;
			}
			$u = WP_Http::make_absolute_url( $l[0], $home['url'] );
			if ( ! DVGC_Scanner::same_host( wp_parse_url( $u, PHP_URL_HOST ), $host ) ) {
				break;
			}
			$r = $fetch->get( $u, 6 );
			$p = ! is_wp_error( $r ) && 200 === $r['status'] ? DVGC_Scanner::parse( $r ) : null;
			if ( ! $p ) {
				break;
			}
			$t = $p['text'];
			$pre  = '(?:(?:Alte|Alter|Neue|Neuer|Obere|Oberer|Untere|Unterer|Äußere|Innere|Große|Großer|Kleine|Hintere|Vordere|Am|An der|Auf der|Im|In der|Zum|Zur)\s)?';
			$name = '(?:[A-ZÄÖÜ][\p{L}.\-]*(?:straße|strasse|str\.|gasse|weg|platz|allee|ring|kai|ufer|damm|markt|hof|graben|zeile|berg|promenade|chaussee)|[A-ZÄÖÜ][\p{L}.\-]+\s(?:Straße|Strasse|Str\.|Gasse|Weg|Platz|Allee|Ring|Ufer|Damm|Hauptstraße))';
			$city = '((?:(?:Bad|Sankt|St\.|Markt|Groß|Klein|Neu|Ober|Unter)\s)?[A-ZÄÖÜ][\p{L}\-]+(?:\s(?:am|an der|im|bei|ob der|in der)\s[A-ZÄÖÜ]\p{L}+)?)';
			if ( preg_match( '/(' . $pre . $name . ')\s*(\d+\s?[a-zA-Z]?(?:[\/\-]\d+[a-zA-Z]?)*)\b[\s,·|–-]+(?:(?:A|AT|D|DE|CH)[\s-]+)?(\d{4,5})\s+' . $city . '/u', $t, $m ) ) {
				$out['street'] = $m[1] . ' ' . $m[2];
				$out['zip']    = $m[3];
				$out['city']   = $m[4];
			}
			if ( preg_match( '/(?:tel(?:efon)?|phone|mobil|fon|t)\s*[.:]*\s*((?:\+|00|0)[\d\s()\/.\-]{6,22}\d)/iu', $t, $m ) ) {
				$out['phone'] = trim( preg_replace( '/\s+/', ' ', $m[1] ) );
			}
			if ( preg_match( '/[a-z0-9._+\-]{1,40}@[a-z0-9.\-]{2,60}\.[a-z]{2,12}/i', $t, $m ) ) {
				$out['email'] = $m[0];
			}
			break;
		}
		return $out;
	}

	/* ---------- Titel und Beschreibungen ---------- */

	private static function texts( $pages, $links, $firm, $city ) {
		$titles = array_count_values( array_filter( array_column( $pages, 'title' ) ) );
		$descs  = array_count_values( array_filter( array_column( $pages, 'desc' ) ) );
		$paras  = array();
		foreach ( $pages as $p ) {
			foreach ( array_unique( $p['paras'] ) as $t ) {
				$paras[ $t ] = isset( $paras[ $t ] ) ? $paras[ $t ] + 1 : 1;
			}
		}
		$label = array();
		foreach ( $links as $l ) {
			$path = trim( (string) wp_parse_url( $l[0], PHP_URL_PATH ), '/' );
			if ( '' !== $path && ! isset( $label[ $path ] ) && self::usable( $l[1] ) && ! preg_match( '/^(hier|mehr|weiter|jetzt|zu[mr]?\s|read|more)/iu', $l[1] ) ) {
				$label[ $path ] = $l[1];
			}
		}
		$out  = array();
		$used = array();
		foreach ( $pages as $i => $p ) {
			$n     = mb_strlen( $p['title'] );
			$tprob = ! $n ? 'fehlt' : ( $titles[ $p['title'] ] > 1 ? 'kommt mehrfach vor' : ( preg_match( self::GENERIC, $p['title'] ) || $n < 20 ? 'sagt zu wenig' : ( $n > 65 ? 'zu lang' : '' ) ) );
			$n     = mb_strlen( $p['desc'] );
			$dprob = ! $n ? 'fehlt' : ( $descs[ $p['desc'] ] > 1 ? 'kommt mehrfach vor' : ( $n < 70 ? 'zu kurz' : ( $n > 170 ? 'zu lang' : '' ) ) );
			$path  = trim( DVGC_Scanner::path( $p['url'] ), '/' );
			$topic = $p['h1'] ? $p['h1'] : ( isset( $label[ $path ] ) ? $label[ $path ] : '' );
			if ( $topic && isset( $used[ mb_strtolower( $topic ) ] ) ) {
				$topic = isset( $label[ $path ] ) && ! isset( $used[ mb_strtolower( $label[ $path ] ) ] ) ? $label[ $path ] : '';
			}
			if ( $topic ) {
				$used[ mb_strtolower( $topic ) ] = true;
			}
			$out[] = array(
				'path'  => DVGC_Scanner::path( $p['url'] ),
				'title' => self::clean( mb_substr( $p['title'], 0, 200 ) ),
				'tprob' => $tprob,
				'tnew'  => $tprob ? ( 'zu lang' === $tprob ? self::shorter( self::clean( $p['title'] ), $firm ) : self::title( self::clean( $topic ), $firm, $city, 0 === $i ) ) : '',
				'desc'  => self::clean( mb_substr( $p['desc'], 0, 300 ) ),
				'dprob' => $dprob,
				'dnew'  => $dprob ? self::desc( 'zu lang' === $dprob ? array( 'paras' => array( $p['desc'] ) ) : $p, 'zu lang' === $dprob ? array( $p['desc'] => 1 ) : $paras, count( $pages ), $firm, $city, self::clean( $topic ) ) : '',
			);
		}
		return $out;
	}

	private static function nice( $t ) {
		// Reine Großbuchstaben lesbar machen.
		return mb_strlen( $t ) > 5 && mb_strtoupper( $t ) === $t ? mb_convert_case( $t, MB_CASE_TITLE ) : $t;
	}

	/** Zu langen Titel kürzen: Schluss weg, Firmenname dazu, wenn Platz ist. */
	private static function shorter( $title, $firm ) {
		$parts = preg_split( '/\s+[|–—·•-]\s+/u', $title );
		if ( count( $parts ) > 1 ) {
			array_pop( $parts );
		}
		$main = trim( implode( ' – ', $parts ) );
		if ( mb_strlen( $main . ' | ' . $firm ) <= 65 && false === mb_stripos( $main, $firm ) ) {
			return $main . ' | ' . $firm;
		}
		if ( mb_strlen( $main ) > 65 ) {
			$main = rtrim( preg_replace( '/\s\S*$/u', '', mb_substr( $main, 0, 62 ) ), ' ,;:–|-&' );
		}
		return $main;
	}

	private static function title( $topic, $firm, $city, $home ) {
		if ( '' === $topic || 0 === strcasecmp( $topic, $firm ) ) {
			return ( $home ? '[Ihre Hauptleistung]' : '[Thema dieser Seite]' ) . ( $city ? ' in ' . $city : '' ) . ' | ' . $firm;
		}
		$topic = self::nice( $topic );
		$has   = $city && false !== mb_stripos( $topic . $firm, $city );
		$end   = false !== mb_stripos( $topic, $firm ) ? '' : ' | ' . $firm;
		foreach ( array( $topic . $end . ( $city && ! $has ? ', ' . $city : '' ), $topic . $end ) as $t ) {
			if ( mb_strlen( $t ) <= 62 ) {
				return $t;
			}
		}
		return $topic;
	}

	private static function desc( $p, $paras, $pages, $firm, $city, $topic ) {
		$text = '';
		foreach ( $p['paras'] as $t ) {
			// Texte, die auf vielen Seiten stehen, sind Hinweise oder Fußzeilen.
			if ( ( $pages > 2 && $paras[ $t ] > 2 ) || preg_match( '/cookie|copyright|©|javascript|datenschutz|@|alle rechte/iu', $t )
				|| preg_match( '/(\.\.\.|…)$/u', $t ) || preg_match_all( '#\s/\s#', $t ) > 1 ) {
				continue;
			}
			$text .= ( '' === $text ? '' : ' ' ) . self::clean( $t ) . ( preg_match( '/[.!?:…]$/u', $t ) ? '' : '.' );
			if ( mb_strlen( $text ) >= 110 ) {
				break;
			}
		}
		if ( mb_strlen( $text ) < 60 ) {
			return ( $topic ? self::nice( $topic ) : '[Ihr Angebot]' ) . ( $city && false === mb_stripos( $topic, $city ) ? ' in ' . $city : '' ) . ' von ' . $firm . ': [wichtigster Vorteil für Kunden]. Jetzt unverbindlich anfragen.';
		}
		if ( mb_strlen( $text ) > 155 ) {
			$cut = mb_substr( $text, 0, 155 );
			if ( preg_match( '/^(.{80,}[.!?])(?=\s|$)/us', $cut, $m ) ) {
				$text = $m[1];
			} else {
				$text = rtrim( preg_replace( '/\s\S*$/u', '', mb_substr( $text, 0, 153 ) ), ' ,;:–-' ) . ' …';
			}
		}
		return mb_strlen( $text ) <= 138 && ! preg_match( '/anfrag|kontakt|…$/iu', $text ) ? $text . ' Jetzt anfragen.' : $text;
	}

	/* ---------- Schema und robots.txt ---------- */

	private static function schema( $d, $firm, $legal, $host ) {
		$home    = wp_parse_url( $d['home']['url'], PHP_URL_SCHEME ) . '://' . $host . '/';
		$country = preg_match( '/\.ch$/', $host ) ? 'CH' : ( 5 === strlen( $legal['zip'] ) ? 'DE' : ( 4 === strlen( $legal['zip'] ) ? 'AT' : '[Land, z. B. AT]' ) );
		$or      = function ( $v, $else ) {
			return '' !== (string) $v ? $v : $else;
		};
		$s = array(
			'@context'   => 'https://schema.org',
			'@type'      => 'LocalBusiness',
			'@id'        => $home . '#organization',
			'name'       => $firm,
			'url'        => $home,
			'logo'       => $or( isset( $d['org']['logo'] ) ? $d['org']['logo'] : '', '[Adresse Ihres Logos]' ),
			'telephone'  => $or( isset( $d['org']['telephone'] ) ? $d['org']['telephone'] : '', $or( $legal['phone'], '[Telefon]' ) ),
			'email'      => $or( $legal['email'], isset( $d['org']['email'] ) ? $d['org']['email'] : '[E-Mail]' ),
			'address'    => array(
				'@type'           => 'PostalAddress',
				'streetAddress'   => $or( $legal['street'], '[Straße und Hausnummer]' ),
				'postalCode'      => $or( $legal['zip'], '[PLZ]' ),
				'addressLocality' => $or( $legal['city'], '[Ort]' ),
				'addressCountry'  => $country,
			),
			'sameAs'     => self::profiles( $d['home']['links'] ),
		);
		// < und > im JSON maskieren, damit nichts das script-Element beendet.
		$json = wp_json_encode( $s, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG );
		$json = preg_replace_callback( '/^ +/m', function ( $m ) {
			return str_repeat( ' ', (int) ( strlen( $m[0] ) / 2 ) );
		}, $json );
		return "<script type=\"application/ld+json\">\n" . $json . "\n</script>";
	}

	private static function profiles( $links ) {
		$out = array();
		foreach ( $links as $l ) {
			if ( preg_match( '#^https?://(?:[a-z-]+\.)?(facebook|instagram|linkedin|youtube|tiktok|xing|pinterest)\.com/(?!sharer|share|intent|legal|about|help|policies|privacy)[^?\#\s]{2,80}#i', $l[0], $m ) ) {
				$out += array( strtolower( $m[1] ) => $m[0] );
			}
		}
		return $out ? array_values( $out ) : array( '[Link zu Ihrem LinkedIn-, Facebook- oder Instagram-Profil]' );
	}

	private static function robots( $txt ) {
		$out = array();
		foreach ( array( 'Googlebot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'Claude-SearchBot', 'Bingbot' ) as $b ) {
			if ( ! DVGC_Scanner::robots_allows( $txt, $b ) ) {
				$out[] = "User-agent: $b\nAllow: /";
			}
		}
		return implode( "\n\n", $out );
	}
}
