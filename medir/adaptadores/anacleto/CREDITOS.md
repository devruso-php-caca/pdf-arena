# Créditos

Lo que en Anacleto no es original, con su origen y su licencia. Copiar está
permitido; citarlo es obligatorio.

## BoquitaPDF

[BoquitaPDF](https://github.com/AlekJulM/BoquitaPDF), de AlekJulM, bajo licencia MIT.

De su `src/pgb_deflate.c` (v1.6.0) viene la búsqueda especulativa del bloque Huffman
dinámico en `src/inflar.c`:

- `fast_cl_kraft_ok`: su función del mismo nombre (portada, con el mismo nombre).
- `validar_dinamico_rapido`: su `verify_block_candidate`.
- El barrido de candidatos cada 48 bits y la comprobación de Kraft asociada.
- El patrón SWAR de `buscar_dinamico_swar`, que prueba 48 posiciones a la vez:
  `(~w) & (~(w >> 1)) & (w >> 2) & 0xFFFF…`.

De su `src/pgb_ps.c`, en el JIT de rondas modulares (`rondas_pm16_mixto72_neon` y
`rondas_pm16_mixto100_b12_neon` de `src/jit.c`), dos ideas:

- Las tablas L1D que mezclan carriles NEON con escalares.
- El esqueleto cruzado 2×.

Aviso de licencia de BoquitaPDF:

```
MIT License

Copyright (c) 2026 Alexander (AlekJulM)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## referencia.py

De `medir/referencia.py`, la implementación de referencia de la propia arena:

- `src/raster.c`: el modelo de cobertura de las agujas del ovillo,
  `1 - exp(-área / área de píxel)`, para paths de 1000 subpaths o más con grosor
  medio menor de 0,5 px.
- `src/patron.c`: el umbral de 0,6 celdas con el que se decide cuándo una celda de
  mosaico se sustituye por su color medio.

## Adobe cmap-resources

[cmap-resources](https://github.com/adobe-type-tools/cmap-resources), de Adobe,
bajo licencia BSD-3-Clause.

De sus ficheros CMap oficiales (`Adobe-GB1-6`, `Adobe-CNS1-7`, `Adobe-Japan1-7` y
`Adobe-Korea1-2`) se generan las tablas ordenadas por intervalos de
`src/cmap_datos.c` (`GB-EUC-H/V`, `GBpc-EUC-H/V`, `GBK-EUC-H/V`, `GBKp-EUC-H/V`,
`GBK2K-H/V`, `UniGB-UTF16-H/V`, `UniGB-UCS2-H/V`, `B5pc-H/V`, `ETen-B5-H/V`,
`ETenms-B5-H/V`, `HKscs-B5-H/V`, `CNS-EUC-H/V`, `UniCNS-UTF16-H/V`,
`UniCNS-UCS2-H/V`, `H`, `V`, `EUC-H/V`, `83pv-RKSJ-H`, `90ms-RKSJ-H/V`,
`90msp-RKSJ-H/V`, `90pv-RKSJ-H`, `Add-RKSJ-H/V`, `Ext-RKSJ-H/V`, `78-H/V`,
`78-EUC-H/V`, `78ms-RKSJ-H/V`, `78-RKSJ-H/V`, `UniJIS-UTF16-H/V`,
`UniJIS2004-UTF16-H/V`, `UniJIS-UCS2-H/V`, `UniJIS-UCS2-HW-H/V`, `KSC-EUC-H/V`,
`KSCms-UHC-H/V`, `KSCms-UHC-HW-H/V`, `KSCpc-EUC-H`, `UniKS-UTF16-H/V`,
`UniKS-UCS2-H/V`).

Aviso de licencia de Adobe `cmap-resources`:

```
Copyright 1990-2023 Adobe. All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

Redistributions of source code must retain the above copyright notice,
this list of conditions and the following disclaimer.

Redistributions in binary form must reproduce the above copyright
notice, this list of conditions and the following disclaimer in the
documentation and/or other materials provided with the distribution.

Neither the name of Adobe nor the names of its contributors may be
used to endorse or promote products derived from this software without
specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```
