#!/usr/bin/env python3
"""Genera la guía gratuita en PDF. Uso: python3 _plantilla/guia_pdf.py <salida.pdf>"""
import html, json, pathlib, re, subprocess, sys, tempfile
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
TMP = pathlib.Path(tempfile.mkdtemp())
def img(n):
    Image.open(RAIZ / "img" / f"{n}.webp").convert("RGB").save(TMP / f"{n}.jpg", quality=84)
    return (TMP / f"{n}.jpg").as_uri()
MARCA = (RAIZ / "marca").as_uri()

# título, imagen, prompt
P = [
("Descripciones de platos que venden", "burger", 'Escribe descripciones de máximo 25 palabras para estos platos: [lista]. Destaca ingredientes, técnica, textura u origen. Evita palabras vacías como "delicioso", "exquisito" o "el mejor". Dame dos versiones por plato: una para la carta física y otra para domicilios.'),
("Costeo de un plato", "costos", 'Actúa como jefe de costos de un restaurante. Calcula el costo por porción de este plato. Ingredientes con cantidad usada por porción, presentación de compra y precio de compra: [lista]. Muestra el cálculo en una tabla, suma el total, calcula el porcentaje de costo si el precio de venta sin impuestos es [precio] y dime si está por encima de [porcentaje objetivo] %.'),
("Platos especiales con lo que sobra", "cocina", 'Hoy me sobraron estos ingredientes en buen estado: [lista con cantidades]. Propón 3 platos especiales del día que los aprovechen, con su costo aproximado, un precio sugerido y un texto de 2 líneas para anunciarlos en WhatsApp.'),
("Calendario de 30 días", "treinta", 'Crea un calendario de publicaciones de 30 días para Instagram y Facebook de mi restaurante, usando los 5 pilares: antojo, proceso, personas, oferta y comunidad. Entrégalo en una tabla con fecha, día de la semana, pilar, formato (reel, carrusel, historia o foto), idea, texto completo con llamado a la acción y 5 hashtags locales de [ciudad]. Ten en cuenta que mis días flojos son [días].'),
("Promoción de día flojo", "enero", 'Mis días con menos ventas son [días]. Propón 5 promociones para esos días que no regalen margen (por ejemplo, adiciones, combos o experiencias en lugar de descuentos directos). Para cada una indica el costo estimado para el negocio y escribe el texto para anunciarla.'),
("Mensaje de bienvenida", "mitad", 'Escribe 3 opciones de mensaje de bienvenida para WhatsApp Business de máximo 300 caracteres que saluden, compartan el enlace de la carta [enlace] y expliquen cómo pedir en 3 pasos. Tono: [tono de mi ficha].'),
("Venta adicional al cerrar el pedido", "cafe", 'Escribe 8 frases cortas para sugerir una bebida, un postre o una adición al confirmar un pedido por WhatsApp, sin sonar insistente. Que suenen como las diría una persona amable de mi equipo.'),
("Responder reseñas negativas", "resenas", 'Responde esta reseña negativa con el protocolo de 4 pasos: agradecer, reconocer sin culpar, explicar la acción tomada e invitar a un canal privado ([correo o WhatsApp]). Reseña: [texto]. Acción que tomamos: [acción]. Máximo 90 palabras.'),
("Pedir reseñas de forma natural", "equipo", 'Escribe 4 mensajes cortos para pedir una reseña honesta en Google: uno para decir en la mesa, uno para WhatsApp, uno para el empaque del domicilio y uno para la factura. Sin ofrecer nada a cambio.'),
("Reactivar clientes perdidos", "local", 'Tengo [número] clientes que no compran hace más de 60 días. Escribe una secuencia de 3 mensajes de reactivación (día 1, día 5 y día 12) con una razón real para volver, sin regalar el margen.'),
]
def texto(t):
    return re.sub(r"(\[[^\]]+\])", r"<b>\1</b>", html.escape(t, quote=False))
tarjetas = [f'<div class="t"><img src="{img(i)}" alt=""><div><h2>{n}. {t}</h2><p>{texto(p)}</p></div></div>'
            for n, (t, i, p) in enumerate(P, 1)]
pags = "".join(f'<section class="pg">{"".join(tarjetas[a:b])}</section>' for a, b in [(0, 4), (4, 7), (7, 10)])
COMPRA, SITIO = "https://pay.hotmart.com/R108737787C", "https://alejomelocalderon-debug.github.io/kits-ia/"
doc = f'''<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>10 prompts de IA gratuitos para su restaurante</title><style>
@font-face{{font-family:Dela;src:url({(RAIZ/"fonts/dela-gothic.woff2").as_uri()})}}
@font-face{{font-family:Figtree;font-weight:300 900;src:url({(RAIZ/"fonts/figtree.woff2").as_uri()})}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0}}
body{{font:11pt/1.5 Figtree;color:#2B1036;-webkit-print-color-adjust:exact}}
h1,h2{{font-family:Dela;font-weight:400;line-height:1.08}}
section{{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}
.cover{{background:#FFC21A;padding:17mm}}
.cover h1{{font-size:39pt;margin-top:13mm}}.cover .s{{font-size:13pt;font-weight:600;margin-top:5mm}}
.cover .f{{position:absolute;left:0;bottom:0;width:210mm;height:172mm;object-fit:cover;object-position:78% 50%;-webkit-mask-image:linear-gradient(#0000,#000 12%)}}
.como{{position:absolute;left:17mm;right:17mm;bottom:15mm;background:#2B1036;color:#fff;border-radius:5mm;padding:6mm 8mm;font-size:11.5pt}}
.pg{{padding:13mm 15mm;display:flex;flex-direction:column;gap:6mm}}
.t{{flex:1;display:grid;grid-template-columns:62mm 1fr;border-radius:5mm;overflow:hidden;background:#F8F3FB;min-height:0}}
.t img{{width:100%;height:100%;object-fit:cover;min-height:0}}
.t div{{padding:5mm 7mm;align-self:center}}.t h2{{font-size:14.5pt;margin-bottom:3mm}}.t b{{color:#C4104D}}
.fin{{background:#E5195F;color:#fff;padding:17mm}}
.fin h1{{font-size:36pt;margin:12mm 0 6mm}}.fin p{{font-size:13.5pt;max-width:165mm}}
.fin .k{{display:block;width:176mm;height:112mm;object-fit:cover;border-radius:5mm;margin:9mm 0}}
.fin a{{color:inherit}}.fin .b{{display:inline-block;background:#FFC21A;color:#2B1036;font:15pt Dela;padding:4.5mm 8mm;border-radius:4mm;text-decoration:none}}
.fin .u{{font-size:11pt;margin-top:4mm}}.k2{{position:absolute;left:17mm;bottom:13mm;display:flex;align-items:center;gap:4mm;font-size:10pt}}.k2 img{{height:13mm}}
</style><section class="cover"><img src="{MARCA}/atajo-ia-logo-sobre-amarillo.svg" style="height:14mm" alt="Atajo IA">
<h1>10 prompts de IA gratuitos para su restaurante</h1><p class="s">Guía de muestra del Kit de IA para Restaurantes, Volumen 1</p>
<img class="f" src="{img("hero")}" alt=""><p class="como"><strong>Cómo usarla:</strong> abra ChatGPT o Gemini (ambos tienen versión gratuita), copie el prompt, reemplace lo que está entre [corchetes] con los datos de su negocio y envíelo. Revise siempre las cifras y los textos antes de publicarlos.</p></section>
{pags}<section class="fin"><img src="{MARCA}/atajo-ia-logo-sobre-rosa.svg" style="height:14mm" alt="Atajo IA"><h1>¿Quiere el kit completo?</h1>
<p>El Volumen 1 trae 109 prompts en 17 módulos, 5 automatizaciones gratuitas paso a paso, una hoja de costeo y rentabilidad, un plan de 30 días y 15 listas de verificación. Cuesta USD 27 (unos COP 100.000), con la garantía de reembolso de Hotmart.</p>
<img class="k" src="{img("menu")}" alt=""><a class="b" href="{COMPRA}">Comprar el kit</a>
<p class="u"><a href="{COMPRA}">{COMPRA}</a><br>Más guías gratuitas: <a href="{SITIO}">{SITIO}</a></p>
<div class="k2"><img src="{MARCA}/kuna-medios.png" alt="KUNA Medios"><span>Producto creado por KUNA Medios</span></div></section></html>'''
(TMP / "g.html").write_text(doc, encoding="utf-8")
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto(%s);
console.log('Textos recortados:',await p.evaluate(()=>[...document.querySelectorAll('.t')].filter(e=>e.scrollHeight>e.clientHeight+1).length));
await p.pdf({path:%s,preferCSSPageSize:true,printBackground:true});await b.close()})()""" % (json.dumps((TMP / "g.html").as_uri()), json.dumps(sys.argv[1]))
subprocess.run(["node", "-e", js], check=True)
