<?php
class DVGC_PDF extends FPDF {

	public function Footer() {
		$this->SetY( -16 );
		$this->SetFont( 'Helvetica', '', 9 );
		$this->SetTextColor( 74, 84, 104 );
		$this->Cell( 130, 6, iconv( 'UTF-8', 'windows-1252', 'digital voraus e.U. · ' . DVGC_EMPFAENGER ) );
		$this->Cell( 0, 6, 'Seite ' . $this->PageNo() . ' von {nb}', 0, 0, 'R' );
	}

	private function height( $text, $line, $style, $size, $max = 168 ) {
		if ( '' === $text ) {
			return 0;
		}
		$this->SetFont( 'Helvetica', $style, $size );
		$lines = 0;
		foreach ( explode( "\n", $text ) as $part ) {
			$lines++;
			$width = 0;
			foreach ( explode( ' ', $part ) as $word ) {
				$w = $this->GetStringWidth( $word . ' ' );
				if ( $width && $width + $w > $max ) {
					$lines++;
					$width = 0;
				}
				$lines += (int) floor( $w / $max ); // sehr lange Adressen
				$width += $w;
			}
		}
		return $lines * $line;
	}

	/** Ein Punkt der Liste. Bleibt zusammen auf einer Seite. */
	public function item( $label, $title, $text, $fix ) {
		$h = 10 + $this->height( $title, 6.5, 'B', 13 ) + $this->height( $text, 5.5, '', 10.5 ) + $this->height( $fix, 5.5, '', 10.5 );
		if ( $this->GetY() + $h > $this->PageBreakTrigger ) {
			$this->AddPage();
		}
		$this->SetDrawColor( 221, 213, 199 );
		$this->Line( 20, $this->GetY(), 190, $this->GetY() );
		$this->Ln( 3 );
		if ( '' !== $label ) {
			$this->SetFont( 'Helvetica', 'B', 9 );
			$this->SetTextColor( 122, 91, 38 );
			$this->Cell( 0, 5, $label, 0, 1 );
		}
		$this->SetTextColor( 24, 36, 60 );
		$this->SetFont( 'Helvetica', 'B', 13 );
		$this->MultiCell( 0, 6.5, $title, 0, 'L' );
		$this->SetFont( 'Helvetica', '', 10.5 );
		$this->MultiCell( 0, 5.5, $text, 0, 'L' );
		if ( '' !== $fix ) {
			$this->Ln( 1 );
			$this->MultiCell( 0, 5.5, $fix, 0, 'L' );
		}
		$this->Ln( 4 );
	}

	/** Tabellenzeile der internen Liste. $color null = Kopfzeile. */
	public function row( $color, $no, $prio, $title, $text, $fix ) {
		$h = 6 + max( 10, $this->height( $title, 5.2, 'B', 10.5, 72 ) + $this->height( $text, 4.8, '', 9.5, 72 ), $this->height( $fix, 4.8, '', 9.5, 66 ) );
		if ( $this->GetY() + $h > $this->PageBreakTrigger ) {
			$this->AddPage();
		}
		$y = $this->GetY();
		$this->SetDrawColor( 221, 213, 199 );
		$this->SetTextColor( 24, 36, 60 );
		$this->SetFont( 'Helvetica', 'B', 10.5 );
		if ( $color ) {
			$this->Line( 20, $y, 190, $y );
			$this->SetFillColor( $color[0], $color[1], $color[2] );
			$this->Rect( 20, $y + 3.6, 4, 4, 'F' );
		}
		$this->SetXY( $color ? 25 : 19, $y + 3 );
		$this->Cell( 12, 5.2, $no );
		$this->SetFont( 'Helvetica', '', 9 );
		$this->SetXY( 19, $y + 8.5 );
		$this->Cell( 20, 4.5, $prio );
		$this->SetFont( 'Helvetica', 'B', 10.5 );
		$this->SetXY( 40, $y + 3 );
		$this->SetLeftMargin( 40 );
		$this->MultiCell( 75, 5.2, $title, 0, 'L' );
		$this->SetFont( 'Helvetica', '', 9.5 );
		if ( '' !== $text ) {
			$this->MultiCell( 75, 4.8, $text, 0, 'L' );
		}
		$end = $this->GetY();
		$this->SetXY( 121, $y + 3 );
		$this->SetFont( 'Helvetica', $color ? '' : 'B', $color ? 9.5 : 10.5 );
		$this->MultiCell( 69, 4.8, $fix, 0, 'L' );
		$this->SetLeftMargin( 20 );
		$this->SetXY( 20, $color ? max( $end, $this->GetY(), $y + 13 ) + 3 : $y + 10 );
	}

	/** Liste zum Abhaken. */
	public function manual( $title, $items ) {
		if ( $this->GetY() + 14 + 7 * count( $items ) > $this->PageBreakTrigger ) {
			$this->AddPage();
		}
		$this->SetFont( 'Helvetica', 'B', 13 );
		$this->Cell( 0, 9, $title, 0, 1 );
		$this->SetFont( 'Helvetica', '', 10 );
		$this->SetDrawColor( 24, 36, 60 );
		foreach ( $items as $i ) {
			$this->Rect( 21, $this->GetY() + 1.6, 3.6, 3.6 );
			$this->SetX( 28 );
			$this->Cell( 0, 7, $i, 0, 1 );
		}
	}

	public function headline( $title, $text ) {
		if ( $this->GetY() + 40 > $this->PageBreakTrigger ) {
			$this->AddPage();
		}
		$this->SetTextColor( 24, 36, 60 );
		$this->SetFont( 'Helvetica', 'B', 17 );
		$this->MultiCell( 0, 8, $title, 0, 'L' );
		$this->Ln( 1 );
		$this->SetFont( 'Helvetica', '', 10 );
		$this->MultiCell( 0, 5, $text, 0, 'L' );
		$this->Ln( 5 );
	}

	/** Eine Seite: je Zeile array( Name, jetzt, Länge, Problem, neu, Länge ). */
	public function page_texts( $path, $rows ) {
		$h = 14;
		foreach ( $rows as $r ) {
			$h += 7 + $this->height( $r[1], 4.8, '', 9.5, 166 ) + ( '' !== $r[4] ? 12 + $this->height( $r[4], 5.2, '', 10.5, 160 ) : 0 );
		}
		if ( $this->GetY() + $h > $this->PageBreakTrigger ) {
			$this->AddPage();
		}
		$this->SetDrawColor( 221, 213, 199 );
		$this->Line( 20, $this->GetY(), 190, $this->GetY() );
		$this->Ln( 3 );
		$this->SetTextColor( 24, 36, 60 );
		$this->SetFont( 'Helvetica', 'B', 12 );
		$this->MultiCell( 0, 6, $path, 0, 'L' );
		foreach ( $rows as $r ) {
			$this->Ln( 1.5 );
			$this->SetFont( 'Helvetica', 'B', 9 );
			$this->SetTextColor( 122, 91, 38 );
			$this->Cell( 0, 5, $r[0] . ' jetzt' . ( $r[2] ? ', ' . $r[2] . ' Zeichen' : '' ) . ': ' . ( '' === $r[3] ? 'passt so' : $r[3] ), 0, 1 );
			$this->SetTextColor( 24, 36, 60 );
			if ( '' !== $r[1] ) {
				$this->SetFont( 'Helvetica', '', 9.5 );
				$this->MultiCell( 0, 4.8, $r[1], 0, 'L' );
			}
			if ( '' !== $r[4] ) {
				$this->Ln( 1 );
				$this->SetFillColor( 247, 243, 236 );
				$this->SetFont( 'Helvetica', 'B', 9 );
				$this->Cell( 0, 6, '  Entwurf, ' . $r[5] . ' Zeichen', 0, 1, 'L', true );
				$this->SetFont( 'Helvetica', '', 10.5 );
				$this->cMargin = 3;
				$this->MultiCell( 0, 5.2, $r[4], 0, 'L', true );
				$this->cMargin = 1;
				$this->Ln( 1 );
			}
		}
		$this->Ln( 4 );
	}

	/** Code ohne Umbruch in der Zeile, damit er nach dem Kopieren gültig bleibt. */
	public function code( $text ) {
		$lines = explode( "\n", $text );
		$size  = max( 5, min( 9, 164 / max( 1, max( array_map( 'strlen', $lines ) ) ) / 0.6 * 72 / 25.4 ) );
		$this->SetFont( 'Courier', '', $size );
		$this->SetTextColor( 24, 36, 60 );
		$this->SetFillColor( 247, 243, 236 );
		$this->Cell( 0, 3, '', 0, 1, 'L', true );
		$this->cMargin = 3;
		foreach ( $lines as $l ) {
			$this->Cell( 0, 4.6, $l, 0, 1, 'L', true );
		}
		$this->cMargin = 1;
		$this->Cell( 0, 3, '', 0, 1, 'L', true );
		$this->Ln( 8 );
	}
}
