<?php
class DVGC_PDF extends FPDF {

	public function Footer() {
		$this->SetY( -16 );
		$this->SetFont( 'Helvetica', '', 9 );
		$this->SetTextColor( 74, 84, 104 );
		$this->Cell( 130, 6, iconv( 'UTF-8', 'windows-1252', 'digital voraus e.U. · ' . DVGC_EMPFAENGER ) );
		$this->Cell( 0, 6, 'Seite ' . $this->PageNo() . ' von {nb}', 0, 0, 'R' );
	}

	private function height( $text, $line, $style, $size ) {
		if ( '' === $text ) {
			return 0;
		}
		$this->SetFont( 'Helvetica', $style, $size );
		$lines = 1;
		$width = 0;
		foreach ( explode( ' ', $text ) as $word ) {
			$w = $this->GetStringWidth( $word . ' ' );
			if ( $width + $w > 168 ) {
				$lines++;
				$width = 0;
			}
			$width += $w;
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
}
