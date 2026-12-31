<?php
/** Lädt fremde Seiten sicher: nur öffentliche Adressen, Weiterleitungen einzeln geprüft, feste Zeit- und Größenlimits. */
class DVGC_Fetcher {

	const AGENT     = 'Mozilla/5.0 (compatible; DV-GEO-Check/1.0; +https://www.digitalvoraus.com/)';
	const MAX_BYTES = 3145728;

	private $deadline;
	private $pin = '';

	public function __construct( $seconds = 24 ) {
		$this->deadline = microtime( true ) + $seconds;
	}

	public function time_left() {
		return $this->deadline - microtime( true );
	}

	/** Macht aus einer Eingabe eine saubere URL oder gibt '' zurück. */
	public static function normalize( $input ) {
		$input = trim( $input );
		if ( '' === $input || strlen( $input ) > 300 || preg_match( '/[\s<>"\'\\\\]/', $input ) ) {
			return '';
		}
		if ( ! preg_match( '#^[a-z][a-z0-9+.-]*://#i', $input ) ) {
			$input = 'https://' . $input;
		}
		$p = wp_parse_url( $input );
		if ( ! $p || empty( $p['host'] ) || ! in_array( strtolower( $p['scheme'] ), array( 'http', 'https' ), true ) || isset( $p['user'] ) || isset( $p['port'] ) ) {
			return '';
		}
		$host = function_exists( 'mb_strtolower' ) ? mb_strtolower( $p['host'], 'UTF-8' ) : strtolower( $p['host'] );
		if ( preg_match( '/[^a-z0-9.-]/', $host ) ) {
			$host = function_exists( 'idn_to_ascii' ) ? idn_to_ascii( $host, 0, INTL_IDNA_VARIANT_UTS46 ) : '';
		}
		// Nur echte Domains, keine IP-Adressen und keine internen Namen.
		if ( ! $host || ! preg_match( '/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})$/', $host ) ) {
			return '';
		}
		$path = isset( $p['path'] ) && '' !== $p['path'] ? $p['path'] : '/';
		return strtolower( $p['scheme'] ) . '://' . $host . $path . ( isset( $p['query'] ) ? '?' . $p['query'] : '' );
	}

	/** Öffentliche IP-Adresse des Hosts. Leer, sobald eine Adresse intern ist. */
	private static function public_ip( $host ) {
		$ips = apply_filters( 'dvgc_host_ips', null, $host );
		if ( null === $ips ) {
			$ips = gethostbynamel( $host );
		}
		foreach ( (array) $ips as $ip ) {
			if ( ! filter_var( $ip, FILTER_VALIDATE_IP, FILTER_FLAG_IPV4 | FILTER_FLAG_NO_PRIV_RANGE | FILTER_FLAG_NO_RES_RANGE )
				|| preg_match( '/^(100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])|198\.1[89]|192\.0\.0|22[4-9]|23\d)\./', $ip ) ) {
				return '';
			}
		}
		return $ips ? (string) reset( $ips ) : '';
	}

	/** Bindet cURL an die geprüfte IP. So kann der DNS-Eintrag nicht nach der Prüfung wechseln. */
	public function pin_ip( $handle ) {
		if ( $this->pin ) {
			curl_setopt( $handle, CURLOPT_RESOLVE, array( $this->pin ) );
		}
	}

	/**
	 * @return array|WP_Error  url, status, headers, body, ms, hops
	 */
	public function get( $url, $timeout = 8 ) {
		$hops = array();
		for ( $i = 0; $i < 6; $i++ ) {
			$clean = self::normalize( $url );
			if ( ! $clean ) {
				return new WP_Error( 'dvgc_url', 'Adresse nicht erlaubt.' );
			}
			$left = $this->time_left();
			if ( $left < 0.5 ) {
				return new WP_Error( 'dvgc_time', 'Zeitlimit erreicht.' );
			}
			$host = wp_parse_url( $clean, PHP_URL_HOST );
			$ip   = self::public_ip( $host );
			if ( ! $ip ) {
				return new WP_Error( 'dvgc_dns', 'Domain nicht gefunden.' );
			}
			$this->pin = $host . ':' . ( 0 === strpos( $clean, 'https' ) ? 443 : 80 ) . ':' . $ip;
			$start     = microtime( true );
			add_action( 'http_api_curl', array( $this, 'pin_ip' ) );
			$r = wp_remote_get(
				$clean,
				array(
					'timeout'             => min( $timeout, $left ),
					'redirection'         => 0,
					'user-agent'          => self::AGENT,
					'limit_response_size' => self::MAX_BYTES,
					'headers'             => array( 'Accept-Language' => 'de-AT,de;q=0.9,en;q=0.5' ),
				)
			);
			remove_action( 'http_api_curl', array( $this, 'pin_ip' ) );
			if ( is_wp_error( $r ) ) {
				return $r;
			}
			$status   = (int) wp_remote_retrieve_response_code( $r );
			$location = wp_remote_retrieve_header( $r, 'location' );
			$location = is_array( $location ) ? end( $location ) : $location;
			if ( $status >= 300 && $status < 400 && $location ) {
				$hops[] = $clean;
				$url    = WP_Http::make_absolute_url( $location, $clean );
				continue;
			}
			return array(
				'url'     => $clean,
				'status'  => $status,
				'headers' => $r['headers'],
				'body'    => wp_remote_retrieve_body( $r ),
				'ms'      => (int) round( ( microtime( true ) - $start ) * 1000 ),
				'hops'    => $hops,
			);
		}
		return new WP_Error( 'dvgc_loop', 'Zu viele Weiterleitungen.' );
	}
}
