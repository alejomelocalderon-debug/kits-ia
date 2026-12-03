#!/usr/bin/env python3
"""Genera el PDF diseñado del kit y las portadas a partir del Markdown del kit.

Uso: python3 _plantilla/kit_pdf.py <kit.md> <carpeta_salida>
Requiere pandoc y Playwright (Chromium). Solo usa gráficos propios (SVG), sin fotos externas.
"""
import pathlib, re, subprocess, sys, html

MD, SALIDA = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SALIDA.mkdir(parents=True, exist_ok=True)

C = dict(tinta="#1c1714", crema="#fbf6ef", crema2="#f3eadc", tomate="#d9472b", azafran="#f2b134", oliva="#2f6b4f", borde="#e8dccb")

# --- Ilustración propia: plato visto desde arriba + burbujas de chat + estrellas ---
def ilustracion(w=520):
    return f'''<svg viewBox="0 0 520 520" width="{w}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<circle cx="260" cy="270" r="200" fill="#2a211c"/>
<circle cx="260" cy="270" r="168" fill="#fbf6ef"/><circle cx="260" cy="270" r="138" fill="#fff" stroke="#efe4d4" stroke-width="3"/>
<circle cx="225" cy="245" r="58" fill="{C['azafran']}"/><circle cx="225" cy="245" r="40" fill="#f7c968"/>
<circle cx="300" cy="300" r="50" fill="{C['tomate']}"/><circle cx="300" cy="300" r="33" fill="#e9684c"/>
<path d="M232 318c18-14 40-14 52 6-20 10-40 10-52-6z" fill="{C['oliva']}"/><path d="M300 222c8-22 30-30 46-20-8 22-30 30-46 20z" fill="#3f8a66"/>
<circle cx="275" cy="330" r="8" fill="#fff" opacity=".8"/><circle cx="212" cy="232" r="9" fill="#fff" opacity=".6"/>
<rect x="40" y="250" width="14" height="150" rx="7" fill="#e8dccb"/><path d="M33 250v-50M47 250v-50M61 250v-50" stroke="#e8dccb" stroke-width="8" stroke-linecap="round"/>
<rect x="466" y="200" width="16" height="200" rx="8" fill="#e8dccb"/><path d="M474 200c-22-20-22-90 0-110z" fill="#e8dccb"/>
<g transform="translate(300 40)"><rect width="200" height="74" rx="22" fill="{C['oliva']}"/><path d="M28 74l-6 22 26-22z" fill="{C['oliva']}"/>
<rect x="22" y="22" width="110" height="10" rx="5" fill="#fff" opacity=".9"/><rect x="22" y="42" width="72" height="10" rx="5" fill="#fff" opacity=".6"/>
<path d="M156 37l10 10 18-20" fill="none" stroke="{C['azafran']}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>
<g transform="translate(10 50)"><rect width="170" height="62" rx="20" fill="{C['azafran']}"/><path d="M140 62l8 20-26-20z" fill="{C['azafran']}"/>
<g fill="{C['tinta']}">{''.join(f'<path transform="translate({20+i*28} 18)" d="M12 0l3.5 7.6 8.3.9-6.2 5.6 1.8 8.2L12 18.1 4.6 22.3l1.8-8.2L.2 8.5l8.3-.9z"/>' for i in range(5))}</g></g>
<path d="M455 455l6 14 14 6-14 6-6 14-6-14-14-6 14-6z" fill="{C['azafran']}"/><path d="M70 440l4 9 9 4-9 4-4 9-4-9-9-4 9-4z" fill="#fff" opacity=".7"/>
</svg>'''

ICONOS = {  # trazos simples para cada sección
 "1": '<path d="M5 4h14v16H5z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 "2": '<path d="M4 20h16"/><path d="M6 17a6 6 0 0 1 12 0"/><path d="M12 9V7"/>',
 "3": '<rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="12" cy="12" r="3.5"/><circle cx="17" cy="7" r=".8"/>',
 "4": '<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 20 12z"/>',
 "5": '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.3 6L12 16.5 6.6 19.4l1.3-6L3.4 9.3l6-.7z"/>',
 "6": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M4 9h16M4 15h16M10 3v18"/>',
 "7": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
 "8": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 15l2 2 4-4"/>',
 "0": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
}
def icono(n, size=34, color="#fff"):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONOS.get(n, ICONOS["0"])}</svg>'

# --- Markdown -> HTML con pandoc ---
md = MD.read_text(encoding="utf-8")
md = re.sub(r"^---\n.*?\n---\n", "", md, count=1, flags=re.S)  # quitar metadatos
cuerpo = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md, capture_output=True, text=True, check=True).stdout
cuerpo = re.sub(r"<hr\s*/?>", "", cuerpo)

# Prompts: <p><strong>2.1 Título</strong></p><pre><code>...</code></pre>  -> tarjeta
def tarjeta(m):
    num, tit, txt = m.group(1), m.group(2), m.group(3)
    return f'<div class="prompt"><div class="ph"><span class="num">{num}</span><span>{tit}</span></div><div class="pt">{txt.strip()}</div></div>'
cuerpo = re.sub(r'<p><strong>(\d+\.\d+)\s+(.*?)</strong></p>\s*<pre><code>(.*?)</code></pre>', tarjeta, cuerpo, flags=re.S)
# Ficha (bloque de código sin título)
cuerpo = re.sub(r'<pre><code>(.*?)</code></pre>', lambda m: f'<div class="prompt ficha"><div class="ph"><span class="num">★</span><span>Copie y pegue</span></div><div class="pt">{m.group(1).strip()}</div></div>', cuerpo, flags=re.S)

# Secciones H1 -> portadilla con banda de color
def seccion(m):
    attrs, titulo = m.group(1), m.group(2)
    n = re.match(r"(\d+)\.\s*(.*)", titulo)
    num, texto = (n.group(1), n.group(2)) if n else ("0", titulo)
    sub = ""
    mm = re.search(r"\((.*?)\)\s*$", texto)
    if mm:
        sub, texto = mm.group(1), texto[:mm.start()].strip()
    etiqueta = f"Sección {num}" if num != "0" else "Guía rápida"
    clase = 'sec nueva' if num in ('1','2','3','4','6','8') else 'sec'
    return (f'<section class="{clase}"><div class="banda"><div class="bico">{icono(num)}</div><div><small>{etiqueta}</small>'
            f'<h1>{texto}</h1>' + (f'<p class="sub">{sub[0].upper() + sub[1:]}</p>' if sub else '') + '</div></div>')
cuerpo = re.sub(r'<h1([^>]*)>(.*?)</h1>', seccion, cuerpo)
# cerrar secciones
partes = re.split(r'(?=<section class="sec)', cuerpo)
cuerpo = partes[0] + "".join(p + "</section>" for p in partes[1:])
# "Resultado:" destacado
cuerpo = re.sub(r'<p><strong>Resultado:</strong>(.*?)</p>', r'<div class="resultado"><strong>Resultado</strong>\1</div>', cuerpo, flags=re.S)
# Nota final de licencia
cuerpo = re.sub(r'(<p><strong>Atajo IA</strong> · Kit de IA.*?</p>)', r'<div class="licencia">\1</div>', cuerpo, flags=re.S)

indice = [("1", "Ficha de su negocio"), ("2", "Menú, precios y rentabilidad"), ("3", "Redes sociales y contenido"), ("4", "WhatsApp y reservas"),
          ("5", "Reseñas y reputación"), ("6", "Operación, costos y equipo"), ("7", "Tres automatizaciones gratuitas"), ("8", "Plan de 7 días")]
indice_html = "".join(f'<li><span class="ii">{icono(n, 20, C["tomate"])}</span><b>{n}</b>{t}</li>' for n, t in indice)

CSS = f'''
@page{{size:A4;margin:14mm 0 14mm}}
@page tapa{{margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Inter,system-ui,sans-serif;color:{C['tinta']};font-size:10.5pt;line-height:1.55;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
h1,h2,h3,.serif{{font-family:"Fraunces","DejaVu Serif",Georgia,serif}}
.pagina{{page:tapa;width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always}}
.portada{{background:{C['tinta']};color:#fff;padding:22mm 18mm}}
.portada .marca{{display:flex;align-items:center;gap:10px;font:700 15pt "DejaVu Serif",serif;letter-spacing:.02em}}
.portada .kicker{{margin-top:22mm;color:{C['azafran']};font-weight:700;letter-spacing:.2em;text-transform:uppercase;font-size:10pt}}
.portada h1{{font-size:46pt;line-height:1.02;margin:6mm 0 0;max-width:150mm}}
.portada h1 em{{color:{C['azafran']};font-style:italic}}
.portada .lema{{font-size:13pt;color:#d9cbbb;max-width:120mm;margin-top:6mm}}
.portada .ilu{{position:absolute;right:-18mm;bottom:22mm}}
.portada .pie{{position:absolute;left:18mm;bottom:16mm;display:flex;gap:8px;flex-wrap:wrap;max-width:110mm}}
.pill{{border:1px solid rgba(255,255,255,.3);border-radius:99px;padding:5px 12px;font-size:9pt;background:rgba(255,255,255,.08)}}
.circulo{{position:absolute;border-radius:50%}}
.indice{{background:{C['crema']};padding:24mm 20mm}}
.indice h2{{font-size:30pt;margin:0 0 4mm}}
.indice ol{{list-style:none;padding:0;margin:10mm 0 0}}
.indice li{{display:flex;align-items:center;gap:12px;padding:4.2mm 0;border-bottom:1px solid {C['borde']};font-size:13pt}}
.indice li b{{font:700 16pt "DejaVu Serif",serif;color:{C['tomate']};width:10mm}}
.ii{{width:36px;height:36px;border-radius:10px;background:#fde4dc;display:grid;place-items:center}}
.indice .caja{{margin-top:12mm;background:#fff;border:1px solid {C['borde']};border-radius:14px;padding:6mm 7mm;font-size:10.5pt}}
.contenido{{padding:0}}
.sec{{padding:0 18mm 4mm;margin-top:6mm}}
.banda{{break-inside:avoid;break-after:avoid}}
h2{{break-after:avoid}}
.sec.nueva{{break-before:page}}
.banda{{margin:0 0 7mm;border-radius:18px;padding:9mm 9mm;background:{C['tinta']};color:#fff;display:flex;gap:16px;align-items:center;position:relative;overflow:hidden}}
.banda:after{{content:"";position:absolute;right:-25mm;top:-25mm;width:70mm;height:70mm;border-radius:50%;background:{C['tomate']};opacity:.95}}
.banda:before{{content:"";position:absolute;right:6mm;bottom:5mm;width:11mm;height:11mm;border-radius:50%;background:{C['azafran']};z-index:1}}
.bico{{flex:none;width:58px;height:58px;border-radius:16px;background:{C['tomate']};display:grid;place-items:center;position:relative;z-index:2}}
.banda small{{color:{C['azafran']};font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:8.5pt}}
.banda h1{{font-size:24pt;line-height:1.1;margin:2px 0 0;position:relative;z-index:2;max-width:118mm}}
.banda .sub{{margin:4px 0 0;color:#d9cbbb;font-size:10pt}}
h2{{font-size:15pt;color:{C['oliva']};margin:7mm 0 3mm}}
.prompt{{border:1px solid {C['borde']};border-radius:12px;margin:0 0 3mm;break-inside:avoid;overflow:hidden;background:#fff}}
.ph{{display:flex;align-items:center;gap:9px;background:{C['crema2']};padding:1.8mm 4mm;font-weight:700;font-size:10pt}}
.num{{background:{C['tomate']};color:#fff;border-radius:99px;padding:1px 9px;font-size:8.5pt}}
.pt{{padding:2.4mm 4mm 2.6mm;white-space:pre-wrap;font-size:9.8pt;border-left:4px solid {C['tomate']}}}
.ficha .pt{{border-left-color:{C['azafran']}}}
ol li,ul li{{margin:1.2mm 0}}
.resultado{{background:#e7f2ec;border-radius:12px;padding:4mm 5mm;margin:3mm 0 6mm;break-inside:avoid}}
.resultado strong{{display:block;color:{C['oliva']};text-transform:uppercase;letter-spacing:.12em;font-size:8.5pt}}
table{{break-inside:avoid;width:100%;border-collapse:separate;border-spacing:0;border:1px solid {C['borde']};border-radius:12px;overflow:hidden;margin:4mm 0}}
th{{background:{C['tinta']};color:#fff;text-align:left;padding:3mm 4mm;font-size:10pt}}
td{{padding:3mm 4mm;border-top:1px solid {C['borde']}}}
tr:nth-child(even) td{{background:{C['crema']}}}
td:first-child{{font:700 13pt "DejaVu Serif",serif;color:{C['tomate']};width:14mm}}
.licencia{{margin-top:10mm;padding-top:5mm;border-top:2px solid {C['borde']};font-size:9pt;color:#6b5f56}}
.guia-rapida{{padding:0 18mm}}
'''

LOGO = f'<svg viewBox="0 0 40 40" width="34" height="34"><circle cx="20" cy="20" r="20" fill="{C["tomate"]}"/><path d="M9 26h22" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><path d="M11 24a9 9 0 0 1 18 0" fill="#fff"/><circle cx="20" cy="13.2" r="1.8" fill="#fff"/><path d="M29 9l1 2.4 2.4 1-2.4 1-1 2.4-1-2.4-2.4-1 2.4-1z" fill="{C["azafran"]}"/></svg>'

portada = f'''<div class="pagina portada">
<div class="circulo" style="width:150mm;height:150mm;right:-60mm;top:-50mm;background:{C['tomate']}"></div>
<div class="circulo" style="width:22mm;height:22mm;right:14mm;top:92mm;background:{C['azafran']}"></div>
<div class="marca" style="position:relative">{LOGO}Atajo IA</div>
<div style="position:relative"><div class="kicker">Kit de IA para Restaurantes</div>
<h1>Usted cocina.<br><em>La IA</em> atiende<br>lo demás.</h1>
<p class="lema">50 prompts, plantillas y 3 automatizaciones gratuitas para vender más y trabajar menos.</p></div>
<div class="ilu">{ilustracion(470)}</div>
<div class="pie"><span class="pill">50 prompts</span><span class="pill">3 automatizaciones</span><span class="pill">Hoja de costeo</span><span class="pill">Plan de 7 días</span></div>
</div>'''

pag_indice = f'''<div class="pagina indice"><span style="color:{C['tomate']};font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:9pt">Contenido</span>
<h2 class="serif">Lo que encontrará en este kit</h2>
<ol>{indice_html}</ol>
<div class="caja"><strong>Funciona con herramientas gratuitas:</strong> ChatGPT (chatgpt.com), Claude (claude.ai) o Gemini (gemini.google.com), WhatsApp Business y una cuenta de Google.</div>
</div>'''

doc = f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Kit de IA para Restaurantes</title><style>{CSS}</style></head>
<body>{portada}{pag_indice}<div class="contenido">{cuerpo}</div></body></html>'''
(SALIDA / "kit.html").write_text(doc, encoding="utf-8")

# Portadas para Hotmart / Gumroad
def portada_img(w, h):
    escala = min(w / 1280, h / 720) if w > h else w / 600
    if w > h:
        cont = f'''<div style="position:absolute;left:70px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;max-width:680px">
<div style="display:flex;align-items:center;gap:12px;font:700 26px 'DejaVu Serif',serif">{LOGO}Atajo IA</div>
<div style="margin-top:44px;color:{C['azafran']};font:700 18px Inter;letter-spacing:.2em;text-transform:uppercase">Kit de IA para Restaurantes</div>
<div style="font:700 74px/1.02 'Fraunces','DejaVu Serif',serif;margin-top:14px">Usted cocina.<br><i style="color:{C['azafran']}">La IA</i> atiende lo demás.</div>
<div style="display:flex;gap:10px;margin-top:34px;flex-wrap:wrap">{''.join(f'<span class="pill" style="font-size:18px;padding:8px 16px">{t}</span>' for t in ['50 prompts','3 automatizaciones','Plan de 7 días'])}</div></div>
<div style="position:absolute;right:-30px;top:50%;transform:translateY(-46%)">{ilustracion(560)}</div>'''
    else:
        cont = f'''<div style="position:absolute;left:44px;top:44px;right:44px">
<div style="display:flex;align-items:center;gap:10px;font:700 22px 'DejaVu Serif',serif">{LOGO}Atajo IA</div>
<div style="margin-top:28px;color:{C['azafran']};font:700 14px Inter;letter-spacing:.2em;text-transform:uppercase">Kit de IA para Restaurantes</div>
<div style="font:700 50px/1.02 'Fraunces','DejaVu Serif',serif;margin-top:10px">Usted cocina.<br><i style="color:{C['azafran']}">La IA</i> atiende<br>lo demás.</div></div>
<div style="position:absolute;right:-50px;bottom:-40px">{ilustracion(380)}</div>
<div style="position:absolute;left:44px;bottom:40px;display:flex;flex-direction:column;gap:8px;align-items:flex-start">{''.join(f'<span class="pill" style="font-size:15px">{t}</span>' for t in ['50 prompts','3 automatizaciones','Plan de 7 días'])}</div>'''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS} body{{width:{w}px;height:{h}px;overflow:hidden}}</style></head>
<body><div style="position:relative;width:{w}px;height:{h}px;background:{C['tinta']};color:#fff;overflow:hidden">
<div class="circulo" style="width:{int(w*.62)}px;height:{int(w*.62)}px;right:-{int(w*.22)}px;top:-{int(w*.25)}px;background:{C['tomate']}"></div>
{cont}</div></body></html>'''

(SALIDA / "portada-600.html").write_text(portada_img(600, 600), encoding="utf-8")
(SALIDA / "portada-1280.html").write_text(portada_img(1280, 720), encoding="utf-8")

JS = r'''
const {chromium}=require('playwright');const path=require('path');
(async()=>{const d=process.argv[2];const b=await chromium.launch();
const p=await b.newPage();await p.goto('file://'+path.join(d,'kit.html'));await p.waitForTimeout(400);
await p.pdf({path:path.join(d,'Kit-IA-Restaurantes.pdf'),format:'A4',printBackground:true,preferCSSPageSize:true});
for (const [f,w,h] of [['portada-600',600,600],['portada-1280',1280,720]]){const q=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});
await q.goto('file://'+path.join(d,f+'.html'));await q.waitForTimeout(300);await q.screenshot({path:path.join(d,f+'.png')});}
await b.close();})();'''
(SALIDA / "render.js").write_text(JS)
subprocess.run(["node", str(SALIDA / "render.js"), str(SALIDA.resolve())], check=True)
print("Listo:", SALIDA)
