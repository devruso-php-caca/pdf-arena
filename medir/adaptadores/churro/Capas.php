<?php
// Churro: contenido opcional (capas): qué grupos están apagados por defecto y qué dicen los OCMD.
declare(strict_types=1);

final class Capas {
    private ?array $off = null;       // número de objeto => apagado
    private array $ya = [];           // expresiones ya calculadas, por número de objeto; null mientras se calculan (un ciclo)
    private bool $base = false;       // /BaseState /OFF: apagado salvo que esté en /ON

    public function __construct(private Pdf $pdf) {}

    private function cargar(): void {
        $this->off = [];
        $oc = $this->pdf->get($this->pdf->raiz(), 'OCProperties');
        $d = $this->pdf->get($oc, 'D');
        if (!is_array($d)) return;
        $this->base = $this->pdf->get($d, 'BaseState') === 'OFF';
        foreach (['ON' => false, 'OFF' => true] as $k => $v) foreach ((array)$this->pdf->get($d, $k, []) as $r) if ($r instanceof Ref) $this->off[$r->n] = $v;
    }

    /** ¿Se ve lo que lleva este /OC (la referencia a un OCG o a un OCMD)? */
    public function visible(mixed $r, int $prof = 0): bool {
        if ($r === null || $prof > 20) return true;
        if ($this->off === null) $this->cargar();
        $d = $this->pdf->res($r);
        if (!is_array($d)) return true;
        if ($this->pdf->get($d, 'Type') !== 'OCMD') return $r instanceof Ref ? !($this->off[$r->n] ?? $this->base) : !$this->base;
        $ve = $this->pdf->get($d, 'VE');
        if (is_array($ve)) return $this->expresion($ve, $prof + 1);
        $g = $d['OCGs'] ?? null;
        if ($g instanceof Ref && is_array($x = $this->pdf->res($g)) && array_is_list($x)) $g = $x;
        $g = is_array($g) && array_is_list($g) ? $g : [$g];
        $v = [];
        foreach ($g as $x) if ($this->pdf->res($x) !== null) $v[] = $this->visible($x, $prof + 1);
        if (!$v) return true;
        return match ($this->pdf->get($d, 'P', 'AnyOn')) {
            'AllOn' => !in_array(false, $v, true),
            'AnyOff' => in_array(false, $v, true),
            'AllOff' => !in_array(true, $v, true),
            default => in_array(true, $v, true),
        };
    }

    private function expresion(array $e, int $prof): bool {
        if ($prof > 20) return true;
        $op = $this->pdf->res($e[0] ?? null);
        $v = [];
        foreach (array_slice($e, 1) as $x) {
            $n = $x instanceof Ref ? $x->n : null;
            if ($n !== null && array_key_exists($n, $this->ya)) { if ($this->ya[$n] !== null) $v[] = $this->ya[$n]; continue; }
            if ($n !== null) $this->ya[$n] = null;
            $y = $this->pdf->res($x);
            $q = is_array($y) && array_is_list($y) ? $this->expresion($y, $prof + 1) : $this->visible($x, $prof + 1);
            if ($n !== null) $this->ya[$n] = $q;
            $v[] = $q;
        }
        return match ($op) { 'And' => !in_array(false, $v, true), 'Or' => in_array(true, $v, true), 'Not' => !($v[0] ?? false), default => true };
    }
}
