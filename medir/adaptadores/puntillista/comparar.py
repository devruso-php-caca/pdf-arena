"""Compara dos ejecutables sobre el mismo corpus sin tocar los registros de la arena."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import arena  # noqa: E402


def dibujar(exe, archivo, pagina, prefijo):
    destino = Path(f'{prefijo}_p{pagina}.ppm')
    destino.unlink(missing_ok=True)
    res = subprocess.run([exe, archivo, str(arena.LADO), prefijo, str(pagina)],
                         timeout=arena.LIMITE, capture_output=True, text=True, check=True)
    motor, abrir, paso = [json.loads(l) for l in res.stdout.splitlines()]
    if 'error' in abrir or 'error' in paso or paso['n'] != pagina:
        raise ValueError(res.stdout)
    return destino, motor, abrir['s'] + paso['s']


def comparar(archivo, pdf, sesion, pagina, motores, carpeta):
    semilla = arena.semilla_de_ruta(archivo)
    if semilla is None:
        raise ValueError(f'No se conoce la semilla de {archivo}. Usa los PDF generados localmente.')
    arena.LADO = arena._generar().lado_ronda(semilla)
    registro = dict(pdf=pdf, sesion=sesion, pagina=pagina, semilla=semilla, lado=arena.LADO)
    imagenes = []
    for nombre, exe in motores.items():
        destino, motor, t = dibujar(exe, archivo, pagina, carpeta / nombre)
        img = arena.leer_ppm(destino)
        imagenes.append(img)
        dif = arena.diferencia(str(destino), pdf, pagina, semilla)
        medidas = arena.otras_medidas(str(destino), pdf, pagina, semilla)
        clase, motivo = arena.con_referencia('ok', None, pdf, dif, medidas)
        registro[nombre] = dict(motor=motor['nombre'], version=motor['version'], segundos=round(t, 6),
                                error_medio=dif, medidas=list(img.shape[1::-1]))
        if clase != 'ok':
            registro[nombre]['fallo'] = motivo
        if nombre == 'puntillista':
            registro[nombre].update(arena.juzgar(str(destino), pdf, semilla, pagina))
    a, b = imagenes
    registro['identicas'] = np.array_equal(a, b)
    if a.shape == b.shape:
        registro['diferencia_mutua'] = round(float(np.abs(a.astype(np.int16) - b).mean()), 6)
    return registro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdfs', nargs='+', choices=arena.PDFS, default=arena.PDFS)
    parser.add_argument('--directorio', type=Path, default=Path(arena.PDFS_DIR))
    parser.add_argument('--base', type=Path, default=Path(arena.BIN) / 'kriptapdf')
    parser.add_argument('--lector', type=Path, default=Path(arena.BIN) / 'puntillista')
    args = parser.parse_args()
    motores = {'base': args.base.resolve(), 'puntillista': args.lector.resolve()}
    fallos = 0
    with tempfile.TemporaryDirectory() as carpeta:
        for pdf, sesion, paginas in arena.SESIONES:
            if pdf not in args.pdfs:
                continue
            archivo = args.directorio / f'singularidad_{pdf}.pdf'
            for pagina in paginas:
                fila = comparar(archivo, pdf, sesion, pagina, motores, Path(carpeta))
                print(json.dumps(fila, ensure_ascii=False), flush=True)
                fallos += any(k in fila['puntillista'] for k in ('fallo', 'testigo', 'uniforme'))
    return int(bool(fallos))


if __name__ == '__main__':
    sys.exit(main())
