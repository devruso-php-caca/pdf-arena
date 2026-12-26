import os
from fontTools import agl
from fontTools.encodings.StandardEncoding import StandardEncoding as SE
from fontTools.encodings.MacRoman import MacRoman as MR
from fontTools.cffLib import cffStandardStrings as CS, cffIExpertStrings as EX, cffExpertSubsetStrings as ES
from fontTools.ttLib.standardGlyphOrder import standardGlyphOrder as MG
from reportlab.pdfbase import _fontdata as F
def q(s): return "'"+(s or '').replace("'", "\\'")+"'"
def enc(l): 
    l=[('' if (x is None or x=='.notdef') else x) for x in l]; return ' '.join(x or '-' for x in l)
out="<?php\n// Tablas de datos públicas (nombres de glifo de Adobe, codificaciones del Anexo D de ISO 32000). Las escribe pruebas/tablas.py.\nreturn [\n"
win=F.encodings['WinAnsiEncoding']; win=list(win)
for i in range(32,256):
    if not win[i] or win[i]=='.notdef': win[i]='bullet'
win[160]='space';win[173]='hyphen'
out+="'win'=>"+q(enc(win))+",\n'std'=>"+q(enc(SE))+",\n'mac'=>"+q(enc(MR))+",\n'sym'=>"+q(enc(F.encodings['SymbolEncoding']))+",\n'zapf'=>"+q(enc(F.encodings['ZapfDingbatsEncoding']))+",\n"
out+="'cff'=>"+q(' '.join(CS))+",\n'expert'=>"+q(' '.join(EX))+",\n'expertsub'=>"+q(' '.join(ES))+",\n'macglifos'=>"+q(' '.join(MG))+",\n"
d={**agl.LEGACY_AGL2UV, **agl.AGL2UV}
dz={}
for n in F.encodings['ZapfDingbatsEncoding']:
    if n and n!='.notdef' and n!='space':
        t=agl.toUnicode(n, True)
        if t: dz[n]=ord(t[0])
out+="'agl'=>"+q(' '.join('%s:%x'%(k,v if isinstance(v,int) else v[0]) for k,v in {**d,**dz}.items()))+",\n"
for n in ('Symbol','ZapfDingbats'):
    out+="'ancho%s'=>%s,\n"%(n,q(' '.join('%s:%d'%(k,v) for k,v in F.widthsByFontGlyph[n].items())))
out+="];\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'php', 'Tablas.php'), 'w').write(out)
print(len(out), len(dz), CS[:3],EX[:3],len(MG), len(CS))
