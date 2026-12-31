<?php
/** Prüft Startseite, robots.txt, Sitemap und bis zu 4 Unterseiten. */
class DVGC_Scanner {

	private $fetch;
	private $checks = array();

	const ALL = 'google chatgpt andere';

	/**
	 * $who:    wen der Punkt betrifft (google, chatgpt, andere)
	 * $status: ok | warn | fail | info (info zählt nicht für die Punkte)
	 * $blocks: diese Suche kann die Website dadurch gar nicht nutzen
	 * $pages:  betroffene Seiten oder Links, nur für die interne To-do-Liste
	 * $intern: Punkt erscheint nur in der internen Liste und zählt nicht
	 */
	private function add( $who, $weight, $status, $title, $finding, $fix = '', $blocks = false, $pages = array(), $intern = false ) {
		// Kleine Punkte sind nie dringend.
		$status         = 'fail' === $status && $weight < 2 ? 'warn' : $status;
		$who            = explode( ' ', $who );
		$this->checks[] = compact( 'who', 'weight', 'status', 'title', 'finding', 'fix', 'blocks', 'pages', 'intern' );
	}

	/** Text fremder Websites kürzen und Links entfernen, bevor er in E-Mails landet. */
	private static function quote( $text ) {
		$text = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( (string) $text ) ) );
		$text = preg_replace( '#(https?://|www\.)\S+#i', '…', $text );
		return '„' . ( mb_strlen( $text ) > 80 ? mb_substr( $text, 0, 79 ) . '…' : $text ) . '“';
	}

	public function run( $url ) {
		$this->fetch  = new DVGC_Fetcher();
		$this->checks = array();

		$home = $this->fetch->get( $url, 10 );
		if ( is_wp_error( $home ) && 'dvgc_dns' !== $home->get_error_code() && 0 === strpos( $url, 'https://' ) ) {
			$home = $this->fetch->get( 'http://' . substr( $url, 8 ), 10 );
		}
		if ( is_wp_error( $home ) ) {
			return new WP_Error( 'dvgc', 'dvgc_dns' === $home->get_error_code()
				? 'Diese Domain wurde nicht gefunden. Bitte prüfen Sie die Schreibweise.'
				: 'Die Website hat nicht geantwortet. Bitte prüfen Sie die Adresse oder versuchen Sie es später wieder.' );
		}
		if ( in_array( $home['status'], array( 401, 403, 429, 503 ), true ) ) {
			return new WP_Error( 'dvgc', 'Die Website blockiert automatische Prüfungen (Fehler ' . $home['status'] . '). Schreiben Sie uns, dann prüfen wir sie persönlich.' );
		}
		if ( $home['status'] >= 400 ) {
			return new WP_Error( 'dvgc', 'Diese Seite liefert den Fehler ' . $home['status'] . '. Bitte prüfen Sie die Adresse.' );
		}
		$page = self::parse( $home );
		if ( ! $page ) {
			return new WP_Error( 'dvgc', 'Unter dieser Adresse liegt keine Webseite, die wir prüfen können.' );
		}

		$host   = wp_parse_url( $home['url'], PHP_URL_HOST );
		$origin = wp_parse_url( $home['url'], PHP_URL_SCHEME ) . '://' . $host;
		$robots = $this->fetch->get( $origin . '/robots.txt', 5 );

		$pages = $this->subpages( $page, $host );
		$this->technik( $home, $page, $robots, $origin, $host );
		$this->inhalt( $page, $pages );
		$this->ki( $home, $page, $pages, $robots, $origin );
		$this->intern( $page, $pages, $host );

		$result          = $this->result( $host, 1 + count( $pages ) );
		$result['draft'] = array(
			'pages'  => array_map( array( 'DVGC_Drafts', 'slim' ), array_merge( array( $page ), $pages ) ),
			'home'   => array( 'url' => $page['url'], 'links' => array_slice( $page['links'], 0, 250 ) ),
			'org'    => $page['org'],
			'site'   => $page['site'],
			'robots' => self::robots_txt( $robots ),
		);
		return $result;
	}

	/* ---------- Seite lesen ---------- */

	public static function parse( $res ) {
		if ( '' === trim( $res['body'] ) || false === stripos( $res['body'], '<html' ) ) {
			return null;
		}
		$html = $res['body'];
		$type = isset( $res['headers']['content-type'] ) ? $res['headers']['content-type'] : '';
		$type = is_array( $type ) ? end( $type ) : $type;
		if ( preg_match( '/charset=["\']?([\w-]+)/i', $type . ' ' . substr( $html, 0, 4096 ), $m ) && 0 !== strcasecmp( $m[1], 'utf-8' ) ) {
			$conv = @iconv( $m[1], 'UTF-8//IGNORE', $html );
			$html = $conv ? $conv : $html;
		}
		$old = libxml_use_internal_errors( true );
		$doc = new DOMDocument();
		$ok  = $doc->loadHTML( '<?xml encoding="UTF-8">' . $html, LIBXML_NONET | LIBXML_COMPACT );
		libxml_clear_errors();
		libxml_use_internal_errors( $old );
		if ( ! $ok ) {
			return null;
		}
		$x    = new DOMXPath( $doc );
		$text = function ( $q ) use ( $x ) {
			$n = $x->query( $q )->item( 0 );
			return $n ? trim( preg_replace( '/\s+/u', ' ', $n->nodeValue ) ) : '';
		};
		$lower = 'translate(@name,"ABCDEFGHIJKLMNOPQRSTUVWXYZ","abcdefghijklmnopqrstuvwxyz")';
		$p     = array(
			'url'       => $res['url'],
			'title'     => $text( '//head/title' ),
			'desc'      => $text( "//meta[$lower='description']/@content" ),
			'robots'    => strtolower( $text( "//meta[$lower='robots']/@content" ) ),
			'viewport'  => $text( "//meta[$lower='viewport']/@content" ),
			'lang'      => $text( '//html/@lang' ),
			'canonical' => $text( '//link[@rel="canonical"]/@href' ),
			'og'        => $text( '//meta[@property="og:title"]/@content' ) && $text( '//meta[@property="og:image"]/@content' ),
			'heads'     => array(),
			'links'     => array(),
			'schema'    => array(),
			'sameas'    => false,
			'site'      => $text( '//meta[@property="og:site_name"]/@content' ),
			'org'       => array(),
			'paras'     => array(),
			'imgs'      => $x->query( '//img' )->length,
			'noalt'     => $x->query( '//img[not(@alt)]' )->length,
		);
		$xr = isset( $res['headers']['x-robots-tag'] ) ? $res['headers']['x-robots-tag'] : '';
		$p['robots'] .= ' ' . strtolower( is_array( $xr ) ? implode( ',', $xr ) : $xr );

		foreach ( $x->query( '//script[contains(@type,"ld+json")]' ) as $s ) {
			$j = json_decode( trim( $s->nodeValue ), true );
			if ( is_array( $j ) ) {
				self::walk_schema( $j, $p );
			}
		}
		foreach ( $x->query( '//a[@href]' ) as $a ) {
			$p['links'][] = array( trim( $a->getAttribute( 'href' ) ), trim( preg_replace( '/\s+/u', ' ', $a->nodeValue ) ) );
		}
		// Erst jetzt entfernen: Rest ist der Text, den Suchmaschinen ohne JavaScript sehen.
		foreach ( iterator_to_array( $x->query( '//script|//style|//noscript|//template|//svg' ) ) as $n ) {
			$n->parentNode && $n->parentNode->removeChild( $n );
		}
		foreach ( $x->query( '//h1|//h2|//h3|//h4|//summary' ) as $h ) {
			$p['heads'][] = array( $h->nodeName, trim( preg_replace( '/\s+/u', ' ', $h->nodeValue ) ) );
		}
		foreach ( $x->query( '//p[not(ancestor::footer or ancestor::nav or ancestor::header or ancestor::form or ancestor::aside)]' ) as $n ) {
			$t = trim( preg_replace( '/\s+/u', ' ', $n->nodeValue ) );
			if ( mb_strlen( $t ) >= 50 && count( $p['paras'] ) < 12 ) {
				$p['paras'][] = mb_substr( $t, 0, 500 );
			}
		}
		$parts = array();
		foreach ( $x->query( '//body//text()' ) as $t ) {
			$parts[] = $t->nodeValue;
		}
		$p['text']  = trim( preg_replace( '/\s+/u', ' ', implode( ' ', $parts ) ) );
		$p['words'] = '' === $p['text'] ? 0 : count( explode( ' ', $p['text'] ) );
		return $p;
	}

	private static function walk_schema( $node, &$p, $depth = 0 ) {
		if ( $depth > 12 ) {
			return;
		}
		if ( isset( $node['@type'] ) ) {
			foreach ( (array) $node['@type'] as $t ) {
				if ( is_string( $t ) ) {
					$p['schema'][ $t ] = true;
				}
			}
			// Firmendaten merken, der Eintrag mit den meisten Angaben gewinnt.
			$types = implode( ' ', array_filter( (array) $node['@type'], 'is_string' ) );
			if ( preg_match( '/Organization|Business|Corporation|Store|Service|Restaurant|Hotel/', $types ) && ! empty( $node['name'] ) && is_string( $node['name'] ) && 'Service' !== $types ) {
				$org = array( 'name' => $node['name'] );
				foreach ( array( 'telephone', 'email' ) as $k ) {
					if ( ! empty( $node[ $k ] ) && is_string( $node[ $k ] ) ) {
						$org[ $k ] = $node[ $k ];
					}
				}
				$logo = isset( $node['logo'] ) ? $node['logo'] : '';
				$logo = is_array( $logo ) && isset( $logo['url'] ) ? $logo['url'] : $logo;
				if ( is_string( $logo ) && preg_match( '#^https?://#', $logo ) ) {
					$org['logo'] = $logo;
				}
				if ( count( $org ) > count( $p['org'] ) ) {
					$p['org'] = $org;
				}
			}
			// Nur Angaben zum Unternehmen selbst zählen, nicht zu Autoren.
			if ( ! empty( $node['sameAs'] ) && ! in_array( 'Person', (array) $node['@type'], true ) ) {
				$p['sameas'] = true;
			}
			if ( ! empty( $node['address'] ) || ! empty( $node['telephone'] ) ) {
				$p['nap'] = true;
			}
		}
		foreach ( $node as $v ) {
			if ( is_array( $v ) ) {
				self::walk_schema( $v, $p, $depth + 1 );
			}
		}
	}

	public static function same_host( $a, $b ) {
		return preg_replace( '/^www\./', '', strtolower( (string) $a ) ) === preg_replace( '/^www\./', '', strtolower( (string) $b ) );
	}

	/** Interne Links einer Seite, ohne Rechtliches, Dateien und Shop-Funktionen. */
	public static function candidates( $page, $host ) {
		$urls = array();
		foreach ( $page['links'] as $l ) {
			if ( '' === $l[0] || preg_match( '/^(#|mailto:|tel:|javascript:|data:)/i', $l[0] ) ) {
				continue;
			}
			$u    = strtok( WP_Http::make_absolute_url( $l[0], $page['url'] ), '#' );
			$path = (string) wp_parse_url( $u, PHP_URL_PATH );
			if ( ! self::same_host( wp_parse_url( $u, PHP_URL_HOST ), $host ) || false !== strpos( $u, '?' )
				|| '' === trim( $path, '/' ) || untrailingslashit( $u ) === untrailingslashit( $page['url'] )
				|| preg_match( '#\.(?!html?$|php$)[a-z0-9]{2,5}$|impressum|imprint|datenschutz|privacy|agb|cookie|login|logout|account|konto|cart|warenkorb|checkout|kasse|wp-#i', $path ) ) {
				continue;
			}
			$urls[ untrailingslashit( $u ) ] = $u;
		}
		return $urls;
	}

	private function subpages( $page, $host ) {
		$urls  = self::candidates( $page, $host );
		$pages = array();
		$tries = 0;
		foreach ( $urls as $u ) {
			if ( count( $pages ) >= 4 || ++$tries > 6 || $this->fetch->time_left() < 9 ) {
				break;
			}
			$r = $this->fetch->get( $u, 5 );
			if ( is_wp_error( $r ) || 200 !== $r['status'] || ! self::same_host( wp_parse_url( $r['url'], PHP_URL_HOST ), $host ) ) {
				continue;
			}
			$p = self::parse( $r );
			if ( $p && $p['url'] !== $page['url'] ) {
				$pages[ $p['url'] ] = $p;
			}
		}
		return array_values( $pages );
	}

	/* ---------- robots.txt ---------- */

	/** Darf dieser Bot den Pfad lesen? Regeln wie bei Google: genaueste Gruppe, längste Regel gewinnt. */
	public static function robots_allows( $txt, $bot, $path = '/' ) {
		$groups  = array();
		$agents  = array();
		$in_rule = false;
		foreach ( preg_split( '/\r\n|\r|\n/', (string) $txt ) as $line ) {
			$line = trim( preg_replace( '/#.*$/', '', $line ) );
			if ( ! preg_match( '/^([a-z-]+)\s*:\s*(.*)$/i', $line, $m ) ) {
				continue;
			}
			$k = strtolower( $m[1] );
			if ( 'user-agent' === $k ) {
				if ( $in_rule ) {
					$agents  = array();
					$in_rule = false;
				}
				$agents[] = strtolower( $m[2] );
				$groups  += array( strtolower( $m[2] ) => array() );
			} elseif ( 'allow' === $k || 'disallow' === $k ) {
				$in_rule = true;
				foreach ( $agents as $a ) {
					$groups[ $a ][] = array( 'allow' === $k, $m[2] );
				}
			}
		}
		$bot   = strtolower( $bot );
		$rules = isset( $groups[ $bot ] ) ? $groups[ $bot ] : ( isset( $groups['*'] ) ? $groups['*'] : array() );
		$allow = true;
		$best  = -1;
		foreach ( $rules as $r ) {
			if ( '' === $r[1] ) {
				continue;
			}
			$re = '#^' . str_replace( array( '\*', '\$' ), array( '.*', '$' ), preg_quote( $r[1], '#' ) ) . '#';
			if ( preg_match( $re, $path ) && ( strlen( $r[1] ) > $best || ( strlen( $r[1] ) === $best && $r[0] ) ) ) {
				$best  = strlen( $r[1] );
				$allow = $r[0];
			}
		}
		return $allow;
	}

	/** Text der robots.txt. Leer, wenn es keine gibt. */
	private static function robots_txt( $robots ) {
		return ! is_wp_error( $robots ) && 200 === $robots['status'] && false === stripos( $robots['body'], '<html' ) ? $robots['body'] : '';
	}

	/* ---------- Prüfungen ---------- */

	private function technik( $home, $page, $robots, $origin, $host ) {
		$txt = self::robots_txt( $robots );

		if ( 0 === strpos( $home['url'], 'https://' ) ) {
			$plain = $this->fetch->get( 'http://' . $host . '/', 5 );
			if ( ! is_wp_error( $plain ) && 0 === strpos( $plain['url'], 'http://' ) && $plain['status'] < 400 ) {
				$this->add( self::ALL, 2, 'warn', 'Unverschlüsselte Version erreichbar', 'Die Website läuft auch ohne https. Suchmaschinen sehen sie dadurch doppelt.', 'Beim Hoster oder in der .htaccess eine dauerhafte Weiterleitung (301) von http auf https einrichten.' );
			} else {
				$this->add( self::ALL, 2, 'ok', 'Verschlüsselte Verbindung', 'Die Website läuft über https.' );
			}
		} else {
			$this->add( self::ALL, 3, 'fail', 'Keine verschlüsselte Verbindung', 'Die Website läuft ohne https. Browser warnen Besucher davor.', 'Beim Hoster ein SSL-Zertifikat aktivieren (oft kostenlos) und alle Seiten per 301 auf https weiterleiten.' );
		}

		if ( preg_match( '/\b(noindex|none)\b/', $page['robots'] ) ) {
			$this->add( self::ALL, 3, 'fail', 'Startseite für Suchen gesperrt', 'Die Startseite trägt den Hinweis „noindex“. Google, ChatGPT und andere Suchen sollen sie dann nicht anzeigen.', 'Den Eintrag „noindex“ entfernen. In WordPress: Einstellungen > Lesen > „Suchmaschinen davon abhalten“ ausschalten, danach das SEO-Plugin prüfen.', true );
		} else {
			$this->add( self::ALL, 3, 'ok', 'Startseite darf in Suchergebnisse', 'Kein „noindex“ gefunden.' );
		}

		if ( ! is_wp_error( $robots ) && $robots['status'] >= 500 ) {
			$this->add( 'google', 3, 'fail', 'robots.txt liefert einen Fehler', 'Der Server antwortet mit Fehler ' . $robots['status'] . '. Google kann dann aufhören, die Website zu lesen.', 'Den Serverfehler für /robots.txt beheben. Die Datei muss mit Status 200 oder 404 antworten.', true );
		} elseif ( ! self::robots_allows( $txt, 'Googlebot' ) ) {
			$this->add( 'google', 3, 'fail', 'Google ist ausgesperrt', 'Die robots.txt verbietet Google, die Startseite zu lesen.', 'In der robots.txt die Zeile „Disallow: /“ für Googlebot oder für alle Bots entfernen.', true );
		} else {
			$this->add( 'google', 3, 'ok', 'Google darf die Website lesen', 'Die robots.txt sperrt Google nicht aus.' );
		}

		$maps = array();
		if ( preg_match_all( '/^\s*sitemap\s*:\s*(\S+)/im', $txt, $m ) ) {
			$maps = array_slice( $m[1], 0, 1 );
		}
		$maps  = array_unique( array_merge( $maps, array( $origin . '/sitemap.xml', $origin . '/wp-sitemap.xml' ) ) );
		$found = false;
		foreach ( $maps as $u ) {
			$r = $this->fetch->get( $u, 5 );
			if ( ! is_wp_error( $r ) && 200 === $r['status'] && ( preg_match( '/<(urlset|sitemapindex)\b/i', $r['body'] ) || preg_match( '/\.gz$/', $u ) ) ) {
				$found = true;
				break;
			}
		}
		if ( $found ) {
			$this->add( 'google andere', 2, 'ok', 'Sitemap vorhanden', 'Suchmaschinen finden eine Liste Ihrer Seiten.' );
		} elseif ( $this->fetch->time_left() > 1 ) {
			$this->add( 'google andere', 2, 'warn', 'Keine Sitemap gefunden', 'Suchmaschinen bekommen keine Liste Ihrer Seiten.', 'Sitemap erzeugen (in WordPress zum Beispiel mit Yoast SEO), in der robots.txt eintragen und in der Google Search Console einreichen.' );
		}

		$canon = $page['canonical'] ? WP_Http::make_absolute_url( $page['canonical'], $page['url'] ) : '';
		if ( ! $canon ) {
			$this->add( 'google', 1, 'warn', 'Hauptadresse nicht festgelegt', 'Auf der Startseite fehlt die Canonical-Angabe.', 'Im SEO-Plugin Canonical-Angaben aktivieren. Jede Seite soll auf ihre eigene Hauptadresse zeigen.' );
		} elseif ( ! self::same_host( wp_parse_url( $canon, PHP_URL_HOST ), $host ) ) {
			$this->add( 'google', 3, 'fail', 'Hauptadresse zeigt auf eine andere Domain', 'Die Canonical-Angabe nennt eine fremde Domain. Google kann dann die andere Website bevorzugen.', 'Die Canonical-Angabe der Startseite auf die eigene Adresse ändern.' );
		} else {
			$this->add( 'google', 1, 'ok', 'Hauptadresse festgelegt', 'Die Canonical-Angabe zeigt auf Ihre Domain.' );
		}

		$this->add(
			'google', 2, false !== strpos( $page['viewport'], 'width' ) ? 'ok' : 'fail',
			false !== strpos( $page['viewport'], 'width' ) ? 'Für Handys vorbereitet' : 'Nicht für Handys vorbereitet',
			false !== strpos( $page['viewport'], 'width' ) ? 'Die Seite passt sich der Bildschirmbreite an.' : 'Es fehlt die Angabe, dass sich die Seite an kleine Bildschirme anpasst.',
			'Im Seitenkopf <meta name="viewport" content="width=device-width, initial-scale=1"> ergänzen und die Darstellung am Handy prüfen.'
		);

		$sec = number_format( $home['ms'] / 1000, 1, ',', '' );
		if ( $home['ms'] > 3000 ) {
			$this->add( self::ALL, 2, 'fail', 'Server antwortet langsam', "Das HTML der Startseite brauchte $sec Sekunden (eine Messung).", 'Seiten-Cache aktivieren, PHP-Version aktualisieren, unnötige Plugins entfernen. Hilft das nicht, Hosting wechseln.' );
		} elseif ( $home['ms'] > 1500 ) {
			$this->add( self::ALL, 2, 'warn', 'Server könnte schneller antworten', "Das HTML der Startseite brauchte $sec Sekunden (eine Messung).", 'Seiten-Cache aktivieren und unnötige Plugins entfernen. Ziel: unter 1 Sekunde.' );
		} else {
			$this->add( self::ALL, 2, 'ok', 'Server antwortet zügig', "Das HTML der Startseite kam in $sec Sekunden (eine Messung)." );
		}
	}

	private function inhalt( $page, $pages ) {
		$len = mb_strlen( $page['title'] );
		if ( ! $len ) {
			$this->add( self::ALL, 3, 'fail', 'Seitentitel fehlt', 'Die Startseite hat keinen Titel für die Suchergebnisse.', 'Titel ergänzen nach dem Muster: Leistung + Ort | Firmenname, etwa 50 bis 60 Zeichen.' );
		} elseif ( preg_match( '/^(home|start|startseite|willkommen|homepage|index)\b/iu', $page['title'] ) || $len < 20 ) {
			$this->add( self::ALL, 3, 'fail', 'Seitentitel sagt nicht, was Sie anbieten', 'Titel jetzt: ' . self::quote( $page['title'] ), 'Titel ändern nach dem Muster: Leistung + Ort | Firmenname, etwa 50 bis 60 Zeichen.' );
		} elseif ( $len > 65 ) {
			$this->add( self::ALL, 2, 'warn', 'Seitentitel ist zu lang', "Der Titel hat $len Zeichen. Google kürzt ihn wahrscheinlich.", 'Auf etwa 60 Zeichen kürzen. Das Wichtigste an den Anfang.' );
		} else {
			$this->add( self::ALL, 3, 'ok', 'Seitentitel vorhanden', 'Titel: ' . self::quote( $page['title'] ) );
		}

		$len = mb_strlen( $page['desc'] );
		if ( ! $len ) {
			$this->add( 'google', 2, 'fail', 'Beschreibung für Google fehlt', 'Die Startseite hat keine Meta-Description.', 'Im SEO-Plugin eine Beschreibung mit 120 bis 155 Zeichen schreiben: Angebot, Region, Vorteil, Aufforderung.' );
		} elseif ( $len < 70 || $len > 170 ) {
			$this->add( 'google', 1, 'warn', 'Beschreibung für Google hat keine gute Länge', "Die Meta-Description hat $len Zeichen.", 'Auf 120 bis 155 Zeichen bringen: Angebot, Region, Vorteil, Aufforderung.' );
		} else {
			$this->add( 'google', 2, 'ok', 'Beschreibung für Google vorhanden', "Die Meta-Description hat $len Zeichen." );
		}

		if ( $pages ) {
			$all  = array_merge( array( $page ), $pages );
			$n    = count( $all );
			$dup  = array();
			$same = array();
			$miss = array();
			foreach ( array( 'title', 'desc' ) as $f ) {
				$vals      = array_filter( array_column( $all, $f ) );
				$dup[ $f ] = count( $vals ) - count( array_unique( $vals ) );
				$often     = array_count_values( $vals );
				foreach ( $all as $p ) {
					if ( '' !== $p[ $f ] && $often[ $p[ $f ] ] > 1 ) {
						$same[] = self::path( $p['url'] );
					}
				}
			}
			foreach ( $pages as $p ) {
				if ( '' === $p['desc'] ) {
					$miss[] = self::path( $p['url'] );
				}
			}
			if ( $dup['title'] || $dup['desc'] ) {
				$what = $dup['title'] && $dup['desc'] ? 'Titel und Beschreibungen' : ( $dup['title'] ? 'Titel' : 'Beschreibungen' );
				$this->add( 'google', 2, 'fail', 'Mehrere Seiten haben gleiche ' . $what, "Unter $n geprüften Seiten kommen gleiche $what mehrfach vor.", 'Jeder Seite einen eigenen Titel und eine eigene Beschreibung geben, passend zu ihrem Thema.', false, array_unique( $same ) );
			} elseif ( $miss ) {
				$this->add( 'google', 2, 'warn', 'Unterseiten ohne Beschreibung', count( $miss ) . ' von ' . count( $pages ) . ' geprüften Unterseiten haben keine Meta-Description.', 'Für jede wichtige Unterseite eine eigene Beschreibung mit 120 bis 155 Zeichen schreiben.', false, $miss );
			} else {
				$this->add( 'google', 2, 'ok', 'Seiten haben eigene Titel und Beschreibungen', "$n Seiten geprüft." );
			}
		}

		$h1 = array_values( array_filter( $page['heads'], function ( $h ) {
			return 'h1' === $h[0] && '' !== $h[1];
		} ) );
		if ( ! $h1 ) {
			$this->add( self::ALL, 2, 'fail', 'Hauptüberschrift fehlt', 'Die Startseite hat keine Überschrift der Ebene H1.', 'Genau eine H1 setzen. Sie nennt Ihr Angebot und, falls wichtig, Ihre Region.' );
		} elseif ( count( $h1 ) > 1 ) {
			$this->add( self::ALL, 1, 'warn', 'Mehrere Hauptüberschriften', 'Die Startseite hat ' . count( $h1 ) . ' H1-Überschriften. Das Hauptthema ist so weniger klar.', 'Eine H1 behalten, die übrigen auf H2 oder normalen Text ändern.' );
		} else {
			$this->add( self::ALL, 2, 'ok', 'Eine klare Hauptüberschrift', 'H1: ' . self::quote( $h1[0][1] ) );
		}

		if ( $page['words'] < 150 ) {
			$this->add( self::ALL, 3, 'fail', 'Kaum lesbarer Text', 'Ohne JavaScript stehen nur ' . $page['words'] . ' Wörter auf der Startseite. Viele KI-Systeme sehen nur diesen Text.', 'Angebot, Zielgruppe, Region und Ablauf als normalen Text ergänzen. Inhalte direkt im HTML ausliefern, nicht erst per JavaScript oder als Bild.' );
		} elseif ( $page['words'] < 300 ) {
			$this->add( self::ALL, 2, 'warn', 'Wenig Text auf der Startseite', $page['words'] . ' Wörter gefunden, inklusive Menü.', 'Angebot, Zielgruppe, Region und Ablauf genauer beschreiben.' );
		} else {
			$this->add( self::ALL, 3, 'ok', 'Text ist direkt lesbar', $page['words'] . ' Wörter stehen direkt im HTML.' );
		}

		if ( $page['imgs'] ) {
			$q = $page['noalt'] / $page['imgs'];
			if ( $page['noalt'] ) {
				$this->add( 'google', 1, $q > 0.5 ? 'fail' : 'warn', 'Bilder ohne Alternativtext', 'Ohne Alt-Attribut auf der Startseite: ' . $page['noalt'] . ' von ' . $page['imgs'] . ' Bildern.', 'In der Mediathek kurz beschreiben, was das Bild zeigt. Reine Zierbilder bekommen ein leeres Alt-Attribut.' );
			} else {
				$this->add( 'google', 1, 'ok', 'Bilder haben Alt-Angaben', $page['imgs'] . ' Bilder geprüft.' );
			}
		}

		$vague = 0;
		$empty = 0;
		foreach ( $page['links'] as $l ) {
			$vague += preg_match( '/^(hier|hier klicken|klick hier|mehr|weiterlesen|mehr erfahren|click here|read more|more)$/iu', $l[1] ) ? 1 : 0;
		}
		$where = array();
		foreach ( array_merge( array( $page ), $pages ) as $p ) {
			foreach ( $p['links'] as $l ) {
				if ( '' === $l[0] ) {
					$empty++;
					$where[] = self::path( $p['url'] ) . ( '' !== $l[1] ? ' ' . self::quote( $l[1] ) : '' );
				}
			}
		}
		if ( $empty ) {
			$this->add( self::ALL, 1, 'fail', 'Links ohne Ziel', 'Links ohne Ziel auf den geprüften Seiten: ' . $empty . '.', 'Diese Links suchen und das richtige Ziel eintragen.', false, array_slice( array_unique( $where ), 0, 8 ) );
		}
		if ( $vague ) {
			$this->add( 'google', 1, 'warn', 'Unklare Linktexte', 'Linktexte wie „Hier klicken“ oder „Mehr“ auf der Startseite: ' . $vague . '.', 'Das Ziel benennen, zum Beispiel „Leistungen für Hotels ansehen“.' );
		} else {
			$this->add( 'google', 1, 'ok', 'Klare Linktexte', 'Keine Linktexte wie „Hier klicken“ gefunden.' );
		}
	}

	private function ki( $home, $page, $pages, $robots, $origin ) {
		$txt  = self::robots_txt( $robots );
		$chat = self::robots_allows( $txt, 'OAI-SearchBot' );
		$user = self::robots_allows( $txt, 'ChatGPT-User' );
		if ( ! $chat ) {
			$this->add( 'chatgpt', 3, 'fail', 'ChatGPT-Suche ist ausgesperrt', 'Die robots.txt sperrt den Suchbot von ChatGPT (OAI-SearchBot).', 'In der robots.txt ergänzen: „User-agent: OAI-SearchBot“ und darunter „Allow: /“.', true );
		} elseif ( ! $user ) {
			$this->add( 'chatgpt', 2, 'warn', 'ChatGPT darf Seiten nicht auf Wunsch öffnen', 'Die robots.txt sperrt ChatGPT-User. Dieser Bot öffnet Seiten, wenn Nutzer danach fragen.', 'In der robots.txt ergänzen: „User-agent: ChatGPT-User“ und darunter „Allow: /“.' );
		} else {
			$this->add( 'chatgpt', 3, 'ok', 'ChatGPT-Suche hat Zugang', 'Die robots.txt sperrt ChatGPT nicht aus.' );
		}

		$bots    = array(
			'PerplexityBot'    => 'Perplexity',
			'Claude-SearchBot' => 'Claude',
			'Bingbot'          => 'Bing und Copilot',
		);
		$blocked = array();
		foreach ( $bots as $bot => $name ) {
			if ( ! self::robots_allows( $txt, $bot ) ) {
				$blocked[ $bot ] = $name;
			}
		}
		if ( $blocked ) {
			$every = count( $blocked ) === count( $bots );
			$this->add( 'andere', 3, 'fail', $every ? 'Andere KI-Suchen sind ausgesperrt' : 'Einige KI-Suchen sind ausgesperrt', 'Die robots.txt sperrt: ' . implode( ', ', $blocked ) . '.', 'In der robots.txt erlauben: ' . implode( ', ', array_keys( $blocked ) ) . '. Jeweils „User-agent: Name“ und darunter „Allow: /“.', $every );
		} else {
			$this->add( 'andere', 3, 'ok', 'Andere KI-Suchen haben Zugang', 'Die robots.txt sperrt Perplexity, Claude und Bing nicht aus.' );
		}

		$train = array_filter( array( 'GPTBot', 'ClaudeBot', 'Google-Extended', 'CCBot' ), function ( $b ) use ( $txt ) {
			return ! DVGC_Scanner::robots_allows( $txt, $b );
		} );
		$this->add( 'chatgpt andere', 0, 'info', 'KI-Training', $train ? 'Für das Training gesperrt: ' . implode( ', ', $train ) . '. Das ist Ihre Entscheidung und kein Fehler.' : 'KI-Anbieter dürfen Ihre Inhalte für das Training nutzen. Das ist Ihre Entscheidung.', 'Kein Muss. Wer das nicht möchte, sperrt GPTBot, ClaudeBot, Google-Extended und CCBot in der robots.txt.' );

		if ( preg_match( '/\bnosnippet\b|max-snippet\s*:\s*0\b/', $page['robots'] ) ) {
			$this->add( 'google', 3, 'fail', 'Textauszüge sind verboten', 'Google darf keinen Text aus der Startseite zeigen. Das gilt auch für KI-Antworten von Google.', '„nosnippet“ oder „max-snippet:0“ in den SEO-Einstellungen entfernen.' );
		} else {
			$this->add( 'google', 2, 'ok', 'Textauszüge sind erlaubt', 'Google darf Text aus der Startseite in Antworten zeigen.' );
		}

		$all    = array_merge( array( $page ), $pages );
		$schema = array();
		$sameas = false;
		$nap    = false;
		$quest  = 0;
		$links  = '';
		foreach ( $all as $p ) {
			$schema += $p['schema'];
			$sameas  = $sameas || $p['sameas'];
			$nap     = $nap || ! empty( $p['nap'] );
			foreach ( $p['heads'] as $h ) {
				$quest += '?' === substr( $h[1], -1 ) ? 1 : 0;
			}
			foreach ( $p['links'] as $l ) {
				$links .= ' ' . $l[0] . ' ' . $l[1];
			}
		}

		$types = implode( ' ', array_keys( $schema ) );
		$org   = preg_match( '/Organization|LocalBusiness|Corporation|ProfessionalService|Store|Restaurant|Hotel|LodgingBusiness|Dentist|Physician|Attorney|LegalService|Contractor|HomeAndConstructionBusiness|MedicalBusiness|Agency|Salon/', $types );
		if ( ! $org ) {
			$this->add( self::ALL, 3, 'fail', 'Firmendaten nicht maschinenlesbar', 'Es fehlen strukturierte Daten zu Ihrem Unternehmen.', 'Schema „Organization“ oder „LocalBusiness“ einbauen: Name, Adresse, Telefon, Logo, Region. Danach auf validator.schema.org prüfen.' );
		} elseif ( ! $nap ) {
			$this->add( self::ALL, 2, 'warn', 'Firmendaten sind unvollständig', 'Strukturierte Daten sind da, aber ohne Adresse und Telefon.', 'Im Schema Adresse und Telefon ergänzen, genau wie im Impressum.' );
		} else {
			$this->add( self::ALL, 3, 'ok', 'Firmendaten maschinenlesbar', 'Strukturierte Daten mit Kontaktangaben gefunden.' );
		}

		if ( $org ) {
			if ( $sameas ) {
				$this->add( self::ALL, 1, 'ok', 'Profile sind verknüpft', 'Die Firmendaten verweisen auf weitere Profile.' );
			} else {
				$this->add( self::ALL, 1, 'warn', 'Profile sind nicht verknüpft', 'Die Firmendaten nennen keine weiteren Profile Ihres Unternehmens.', 'Im Schema unter „sameAs“ LinkedIn, Facebook, Instagram und Branchenverzeichnisse eintragen.' );
			}
		}

		if ( $quest >= 3 || isset( $schema['FAQPage'] ) || isset( $schema['QAPage'] ) ) {
			$this->add( 'chatgpt andere', 2, 'ok', 'Fragen werden direkt beantwortet', 'Auf den geprüften Seiten stehen Fragen mit Antworten.' );
		} else {
			$this->add( 'chatgpt andere', 2, 'warn', 'Keine Fragen und Antworten gefunden', 'Auf den geprüften Seiten beantworten Sie kaum typische Kundenfragen.', 'Pro Leistung 4 bis 6 echte Kundenfragen beantworten, auch zu Kosten und Ablauf. Die Antwort in den ersten Satz.' );
		}

		$who = (bool) preg_match( '/über[- ]?uns|ueber[- ]?uns|about|team|wer[- ]wir[- ]sind|unternehmen/iu', $links );
		$imp = (bool) preg_match( '/impressum|imprint|legal[- ]notice/i', $links );
		if ( $who && $imp ) {
			$this->add( self::ALL, 2, 'ok', 'Klar, wer dahintersteht', 'Impressum und Infos zum Unternehmen sind verlinkt.' );
		} else {
			$miss = array_filter( array( $who ? '' : 'eine Seite über Ihr Unternehmen', $imp ? '' : 'das Impressum' ) );
			$this->add( self::ALL, 2, $imp ? 'warn' : 'fail', 'Unklar, wer dahintersteht', 'Nicht verlinkt gefunden: ' . implode( ' und ', $miss ) . '.', 'Beide Seiten im Menü oder in der Fußzeile verlinken. Personen mit Namen, Aufgabe und Erfahrung nennen.' );
		}

		$proof = preg_match( '/referenz|kundenstimm|bewertung|fallstudie|case[- ]?stud|projekte|testimonial|portfolio|erfolgsgeschicht/iu', $links . ' ' . implode( ' ', array_column( $page['heads'], 1 ) ) );
		if ( $proof ) {
			$this->add( self::ALL, 2, 'ok', 'Referenzen vorhanden', 'Die Website verweist auf Projekte, Referenzen oder Bewertungen.' );
		} else {
			$this->add( self::ALL, 2, 'warn', 'Keine Referenzen gefunden', 'Wir haben keinen Hinweis auf Projekte, Kundenstimmen oder Bewertungen gefunden.', 'Drei bis fünf Projekte mit Kunde, Aufgabe und Ergebnis in Zahlen beschreiben. Freigabe der Kunden einholen.' );
		}

		if ( $page['lang'] ) {
			$this->add( self::ALL, 1, 'ok', 'Sprache ist angegeben', 'Sprache der Seite: ' . self::quote( mb_substr( $page['lang'], 0, 12 ) ) );
		} else {
			$this->add( self::ALL, 1, 'warn', 'Sprache ist nicht angegeben', 'Die Seite nennt ihre Sprache nicht.', 'Im HTML-Element das Attribut lang setzen, zum Beispiel lang="de".' );
		}
	}

	/* ---------- Nur für die interne To-do-Liste ---------- */

	public static function path( $url ) {
		return (string) wp_parse_url( $url, PHP_URL_PATH );
	}

	/** Alle Folgen von 5 Wörtern. Damit lassen sich fast gleiche Seiten erkennen. */
	private static function shingles( $text ) {
		$w   = array_slice( explode( ' ', mb_strtolower( $text ) ), 0, 3000 );
		$out = array();
		for ( $i = 0, $n = count( $w ) - 4; $i < $n; $i++ ) {
			$out[ implode( ' ', array_slice( $w, $i, 5 ) ) ] = true;
		}
		return $out;
	}

	private function intern( $page, $pages, $host ) {
		$all = array_values( array_merge( array( $page ), $pages ) );
		$set = array_map( function ( $p ) {
			return self::shingles( $p['text'] );
		}, $all );
		foreach ( $all as $i => $a ) {
			for ( $j = $i + 1; $j < count( $all ); $j++ ) {
				$both = count( array_intersect_key( $set[ $i ], $set[ $j ] ) );
				$sum  = count( $set[ $i ] ) + count( $set[ $j ] ) - $both;
				if ( $all[ $j ]['words'] > 150 && $sum && $both / $sum > 0.6 ) {
					$this->add( 'google', 2, 'warn', 'Zwei Seiten sind fast gleich', round( 100 * $both / $sum ) . ' % gleicher Text.', 'Seiten zusammenlegen oder eine Hauptseite per Canonical festlegen.', false, array( self::path( $a['url'] ), self::path( $all[ $j ]['url'] ) ), true );
				}
			}
			if ( $i && preg_match( '/\b(noindex|none)\b/', $a['robots'] ) ) {
				$this->add( self::ALL, 2, 'warn', 'Unterseite ist auf „noindex“', 'Diese verlinkte Seite soll nicht in Suchergebnissen erscheinen.', 'Klären, ob das Absicht ist.', false, array( self::path( $a['url'] ) ), true );
			}
		}

		// Impressum: österreichische UID hat nach ATU genau 8 Ziffern.
		foreach ( $page['links'] as $l ) {
			if ( ! preg_match( '/impressum/i', $l[0] . ' ' . $l[1] ) || preg_match( '/^(#|mailto:|tel:|javascript:)/i', $l[0] ) ) {
				continue;
			}
			$u = WP_Http::make_absolute_url( $l[0], $page['url'] );
			if ( ! self::same_host( wp_parse_url( $u, PHP_URL_HOST ), $host ) || $this->fetch->time_left() < 2 ) {
				break;
			}
			$r = $this->fetch->get( $u, 5 );
			$p = ! is_wp_error( $r ) && 200 === $r['status'] ? self::parse( $r ) : null;
			if ( $p && preg_match( '/\bATU\s?(\d[\d ]{4,14}\d)/', $p['text'], $m ) ) {
				$n = strlen( str_replace( ' ', '', $m[1] ) );
				if ( 8 !== $n ) {
					$this->add( 'google', 2, 'warn', 'UID im Impressum prüfen', 'Gefunden: ' . $n . ' Ziffern nach ATU. Richtig sind 8.', 'Mit dem UID-Bescheid vergleichen und korrigieren.', false, array( self::path( $p['url'] ) ), true );
				}
			} elseif ( ! is_wp_error( $r ) && $r['status'] >= 400 ) {
				$this->add( 'google', 3, 'fail', 'Impressum nicht erreichbar', 'Der Link zum Impressum liefert Fehler ' . $r['status'] . '.', 'Link oder Seite reparieren.', false, array( self::path( $u ) ), true );
			}
			break;
		}
	}

	/* ---------- Punkte ---------- */

	private function result( $host, $pages ) {
		$val   = array( 'ok' => 1, 'warn' => 0.5, 'fail' => 0 );
		$got   = 0;
		$max   = 0;
		$order = array( 'fail' => 0, 'warn' => 1, 'info' => 2, 'ok' => 3 );
		usort( $this->checks, function ( $a, $b ) use ( $order ) {
			return array( $order[ $a['status'] ], -(int) $a['blocks'], -$a['weight'] ) <=> array( $order[ $b['status'] ], -(int) $b['blocks'], -$b['weight'] );
		} );
		foreach ( $this->checks as $c ) {
			if ( 'info' !== $c['status'] && ! $c['intern'] ) {
				$got += $val[ $c['status'] ] * $c['weight'];
				$max += $c['weight'];
			}
		}
		$score   = $max ? (int) round( 100 * $got / $max ) : 0;
		$answers = array();
		foreach ( explode( ' ', self::ALL ) as $who ) {
			$answers[ $who ] = $this->answer( $who );
		}
		// Wer Google aussperrt, kann insgesamt nicht gut abschneiden.
		if ( 'nein' === $answers['google']['is'] ) {
			$score = min( 25, $score );
		}
		return array(
			'host'    => $host,
			'pages'   => $pages,
			'date'    => wp_date( 'd.m.Y' ),
			'score'   => $score,
			'answers' => $answers,
			'checks'  => $this->checks,
		);
	}

	/** Kann diese Suche die Website gut lesen? ja | teils | nein, mit Begründung. */
	private function answer( $who ) {
		$big   = array();
		$small = 0;
		foreach ( $this->checks as $c ) {
			if ( $c['intern'] || ! in_array( $who, $c['who'], true ) ) {
				continue;
			}
			if ( $c['blocks'] ) {
				return array( 'is' => 'nein', 'why' => $c['title'] . '.' );
			}
			if ( 'fail' === $c['status'] && $c['weight'] >= 2 ) {
				// Gesperrte Suchen zuerst nennen.
				0 === strpos( $c['title'], 'Einige KI-Suchen' ) ? array_unshift( $big, $c['title'] ) : $big[] = $c['title'];
			} elseif ( in_array( $c['status'], array( 'fail', 'warn' ), true ) ) {
				$small++;
			}
		}
		if ( $big ) {
			$more = count( $big ) - 1;
			return array( 'is' => 'teils', 'why' => ( 0 === strpos( $big[0], 'Einige KI-Suchen' ) ? '' : 'Zugang ist offen. ' ) . 'Größte Hürde: ' . $big[0] . '.' . ( $more ? ' Dazu ' . $more . ( 1 === $more ? ' weitere Hürde.' : ' weitere Hürden.' ) : '' ) );
		}
		return array( 'is' => 'ja', 'why' => 'Zugang ist offen, keine große Hürde gefunden.' . ( $small ? ' ' . $small . ( 1 === $small ? ' kleine Verbesserung' : ' kleine Verbesserungen' ) . ' möglich.' : '' ) );
	}
}
