#!/usr/bin/env python3
"""Reconstruye index.html, afiliados.html y todos los artículos con el diseño actual.

Uso (desde la raíz del repo):  python3 _plantilla/construir.py

Para agregar un artículo nuevo: cree articulos/<slug>.html con <title>, <meta name="description">,
el JSON-LD de tipo Article (con datePublished) y el texto entre <!--CUERPO--> y <!--/CUERPO-->
(o en el formato antiguo, dentro de <article>). Luego ejecute este script: aplica el diseño,
la foto, el botón de copiar y la tarjeta del kit, y agrega la guía a la página principal.
"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from partes import F, foto, head, pie, LIBRO, HOTMART, GUMROAD, AFILIADOS, PRECIO, CONTACTO

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Foto y etiqueta por artículo (los nuevos sin entrada usan la foto por defecto)
ARTS = {
 "chatgpt-para-restaurantes": ("chef_sonrie", "Prompts"),
 "whatsapp-business-restaurante": ("mesero_pago", "WhatsApp"),
 "responder-resenas-google": ("atencion_mesa", "Reseñas"),
 "temporada-navidad-fin-de-ano-restaurante": ("linternas", "Temporada"),
 "costo-de-platos-con-ia": ("chef_decora", "Costos"),
 "instagram-restaurante-con-ia": ("plato_morado", "Redes"),
 "enero-temporada-baja-restaurante": ("salon_calido", "Temporada"),
 "capacitar-personal-restaurante-con-ia": ("cocina_equipo", "Equipo"),
 "carta-digital-qr-restaurante": ("mesero_pedido", "Carta digital"),
}
ROTACION = ["plato_vino", "cocina_equipo", "parrilla", "carne", "salon_calido", "mesa_compartir", "chef_humo", "arepa"]

ICON = {
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 10.5h7M8.5 13.5h4.5"/></svg>',
 "rayo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>',
 "hoja": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M4 9h16M4 15h16M10 3v18"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 15l2 2 4-4"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></svg>',
 "escudo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4 6v6c0 5 3.4 8.3 8 9 4.6-.7 8-4 8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
}


def leer_articulo(p):
    s = p.read_text(encoding="utf-8")
    titulo = re.search(r"<title>(.*?)</title>", s, re.S).group(1).replace(" · Atajo IA", "").strip()
    desc = re.search(r'<meta name="description" content="(.*?)"', s, re.S).group(1)
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    fecha = json.loads(ld.group(1)).get("datePublished", "") if ld else ""
    m = re.search(r"<!--CUERPO-->(.*?)<!--/CUERPO-->", s, re.S)
    if m:
        cuerpo = m.group(1)
    else:  # formato antiguo
        cuerpo = re.search(r"<article>(.*?)</article>", s, re.S).group(1)
        cuerpo = re.sub(r"<h1>.*?</h1>", "", cuerpo, count=1, flags=re.S)
        cuerpo = re.sub(r'<div class="card"[^>]*>.*?</div>\s*$', "", cuerpo.strip(), flags=re.S)
    return dict(slug=p.stem, titulo=titulo, desc=desc, fecha=fecha, cuerpo=cuerpo.strip(), ld=ld.group(1) if ld else "")


def articulos():
    arts = [leer_articulo(p) for p in sorted((RAIZ / "articulos").glob("*.html"))]
    arts.sort(key=lambda a: a["fecha"], reverse=True)
    libres = iter(ROTACION * 10)
    for a in arts:
        clave, etiqueta = ARTS.get(a["slug"], (None, "Guía"))
        a["foto"] = F[clave or next(libres)]
        a["etiqueta"] = etiqueta
    return arts


def tarjeta_guia(a, raiz):
    return (f'<a class="guia" href="{raiz}articulos/{a["slug"]}.html"><img src="{foto(a["foto"], 700)}" alt="" loading="lazy">'
            f'<div><small>{a["etiqueta"]}</small><h3>{a["titulo"]}</h3></div></a>')


COPIAR_JS = """<script>
document.querySelectorAll('article pre').forEach(function(pre){
  var b=document.createElement('button');b.className='copiar';b.type='button';b.textContent='Copiar';
  b.onclick=function(){var t=pre.innerText.replace(/Copiar$|¡Copiado!$/,'').trim();
    (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='¡Copiado!';setTimeout(function(){b.textContent='Copiar'},1800)}).catch(function(){})};
  pre.appendChild(b);});
</script>"""


def pagina_articulo(a, otros):
    extra = f'<script type="application/ld+json">{a["ld"]}</script>\n' if a["ld"] else ""
    rel = "".join(tarjeta_guia(o, "../") for o in otros[:3])
    return (head(f'{a["titulo"]} · Atajo IA', a["desc"], "../", extra) +
f'''<div class="art-hero"><img src="{foto(a["foto"], 1600)}" alt="">
<div class="wrap"><p class="migas"><a href="../index.html#guias">Guías gratuitas</a> · {a["etiqueta"]}</p><h1>{a["titulo"]}</h1></div></div>
<div class="wrap angosto"><article>
<!--CUERPO-->
{a["cuerpo"]}
<!--/CUERPO-->
<div class="cta-kit">{LIBRO}<div><h3>¿Quiere el sistema completo para su restaurante?</h3>
<p>El Kit de IA para Restaurantes · Volumen 1 reúne 109 prompts, 17 módulos, 5 automatizaciones gratuitas, casos prácticos y hoja de costeo y rentabilidad.</p>
<a class="btn btn-oro" href="{HOTMART}">Ver el kit · USD {PRECIO}</a></div></div>
</article></div>
<section class="crema2" style="padding:64px 0"><div class="wrap"><h2>Más guías gratuitas</h2><div class="guias">{rel}</div></div></section>
{COPIAR_JS}
''' + pie("../"))


def index(arts):
    ld = ('{"@context":"https://schema.org","@type":"Product","name":"Kit de IA para Restaurantes · Volumen 1","brand":"Atajo IA",'
          '"description":"109 prompts, 17 módulos, 5 automatizaciones gratuitas, casos prácticos y hoja de costeo para restaurantes.",'
          f'"image":"{foto(F["hero"], 1200)}",'
          '"offers":{"@type":"Offer","price":"' + PRECIO + '","priceCurrency":"USD","url":"' + HOTMART + '"}}')
    guias = "".join(tarjeta_guia(a, "") for a in arts)
    ch = ICON["check"]
    return (head("Kit de IA para Restaurantes · Atajo IA",
                 "Volumen 1: 109 prompts, 17 módulos y 5 automatizaciones gratuitas para que su restaurante venda más, atienda mejor y controle sus costos con inteligencia artificial.",
                 "", f'<script type="application/ld+json">{ld}</script>\n') +
f'''<div class="hero"><img src="{foto(F["hero"], 2000)}" alt="Chef cocinando con fuego en la cocina de un restaurante" fetchpriority="high">
<div class="wrap">
<span class="eyebrow" style="color:var(--azafran)">Kit de IA para Restaurantes · Volumen 1</span>
<h1>Usted cocina. <em>La inteligencia artificial</em> atiende lo demás.</h1>
<p>Un manual de trabajo de 17 módulos con 109 prompts listos, 5 automatizaciones paso a paso, casos prácticos y listas de verificación para vender más, responder WhatsApp al instante, cuidar su reputación y controlar sus costos. Sin saber de tecnología y sin pagar herramientas.</p>
<div class="botones"><a class="btn" href="{HOTMART}">Quiero el kit por USD {PRECIO}</a><a class="btn btn-sec" href="#incluye">Ver qué incluye</a></div>
<ul class="chips"><li>{ch}Funciona con ChatGPT, Claude o Gemini gratis</li><li>{ch}Acceso inmediato</li><li>{ch}Garantía de 7 días</li></ul>
</div></div>

<section><div class="wrap">
<div class="centro"><span class="eyebrow">Contenido del Volumen 1</span>
<h2>Los 17 módulos de la guía</h2>
<p class="lead">Cada módulo trae una explicación breve, prompts listos para copiar, plantillas y una lista de verificación. Es exactamente el índice del PDF que recibe al comprar.</p></div>
<ol class="modulos"><li><b>1</b><div><strong>El método</strong><span>Cómo pedirle las cosas a la IA: fórmula R-C-T-F</span></div></li><li><b>2</b><div><strong>Ficha maestra</strong><span>La base de todas las respuestas</span></div></li><li><b>3</b><div><strong>Menú, precios y rentabilidad</strong><span>Costeo, ingeniería de menú y combos</span></div></li><li><b>4</b><div><strong>Redes sociales y contenido</strong><span>Un mes de publicaciones en una tarde</span></div></li><li><b>5</b><div><strong>WhatsApp, pedidos y domicilios</strong><span>Responder rápido sin estar pegado al celular</span></div></li><li><b>6</b><div><strong>Reseñas y reputación en Google</strong><span>Que lo encuentren y lo elijan</span></div></li><li><b>7</b><div><strong>Servicio en salón</strong><span>Ventas en mesa y protocolos</span></div></li><li><b>8</b><div><strong>Cocina, compras e inventario</strong><span>Fichas técnicas y menos desperdicio</span></div></li><li><b>9</b><div><strong>Equipo y talento humano</strong><span>Contratar mejor y formar más rápido</span></div></li><li><b>10</b><div><strong>Números del negocio</strong><span>Punto de equilibrio y flujo de caja</span></div></li><li><b>11</b><div><strong>Marketing local y fidelización</strong><span>Llenar el restaurante con su zona</span></div></li><li><b>12</b><div><strong>Cinco automatizaciones gratuitas</strong><span>Paso a paso, sin programar</span></div></li><li><b>13</b><div><strong>Casos prácticos</strong><span>Cafetería, restaurante familiar y cocina oculta</span></div></li><li><b>14</b><div><strong>Plan de 30 días</strong><span>Una hora al día, cuatro semanas</span></div></li><li><b>15</b><div><strong>Listas de verificación</strong><span>Para imprimir y pegar en la cocina</span></div></li><li><b>16</b><div><strong>Glosario</strong><span>Los términos del volumen</span></div></li><li><b>17</b><div><strong>Lo que viene</strong><span>La colección y el servicio a la medida</span></div></li></ol>
</div></section>

<section id="incluye" class="crema2"><div class="wrap incluye">
<div><span class="eyebrow">Qué incluye</span><h2>Un sistema completo, listo para usar hoy</h2>
<div class="items">
<div class="item"><span class="icono">{ICON["chat"]}</span><div><strong>109 prompts en 17 módulos</strong><p>Carta y precios, redes, WhatsApp, reseñas, servicio, cocina, equipo, números y marketing local.</p></div></div>
<div class="item"><span class="icono v">{ICON["rayo"]}</span><div><strong>5 automatizaciones gratuitas</strong><p>WhatsApp que responde solo, reservas, reseñas con QR, carta digital y reporte semanal de ventas.</p></div></div>
<div class="item"><span class="icono a">{ICON["hoja"]}</span><div><strong>Hoja de costeo y rentabilidad</strong><p>Costeo de platos, ingeniería de menú, punto de equilibrio, inventario y ventas semanales.</p></div></div>
<div class="item"><span class="icono">{ICON["cal"]}</span><div><strong>Plan de 30 días, casos y checklists</strong><p>3 casos prácticos, 15 listas de verificación y un plan de una hora diaria.</p></div></div>
</div></div>
<div class="maqueta"><div class="foto"><img src="{foto(F["chef_decora"], 1000)}" alt="Chef decorando un plato" loading="lazy"></div>{LIBRO}<div class="sello"><span><b>USD {PRECIO}</b>pago único</span></div></div>
</div></section>

<section class="oscura"><div class="wrap">
<div class="centro"><span class="eyebrow" style="color:var(--azafran)">Cómo funciona</span><h2>De la compra al primer resultado, el mismo día</h2></div>
<div class="pasos">
<div class="paso"><h3>Reciba el kit</h3><p>Después del pago, la plataforma le da acceso inmediato a los archivos del kit.</p></div>
<div class="paso"><h3>Complete su ficha</h3><p>Llene una sola vez la ficha de su negocio con su menú, precios y tono. Así la IA responde como usted.</p></div>
<div class="paso"><h3>Copie, pegue y revise</h3><p>Pegue cada prompt en ChatGPT, Claude o Gemini gratis, revise el resultado y publíquelo.</p></div>
</div></div></section>

<section><div class="wrap">
<div class="centro"><span class="eyebrow">Un ejemplo del kit</span><h2>Así de simple es un prompt</h2><p class="lead" style="margin-bottom:36px">Usted reemplaza lo que está entre corchetes y la IA hace el resto.</p></div>
<div class="chat"><div class="chat-top"><i></i><i></i><i></i><span style="margin-left:8px">Su asistente de IA gratuito</span></div>
<div class="burbuja"><small>Prompt 3.3 · Costeo de un plato</small>Actúa como jefe de costos de un restaurante. Calcula el costo por porción de este plato. Ingredientes con cantidad usada por porción, presentación de compra y precio de compra: [lista]. Muestra el cálculo en una tabla, suma el total, calcula el porcentaje de costo si el precio de venta sin impuestos es [precio] y dime si está por encima de [porcentaje objetivo] %.</div>
</div><p class="nota">La IA puede equivocarse: revise siempre precios, alérgenos y datos antes de publicar.</p>
</div></section>

<section style="padding-top:0"><div class="wrap"><div class="mosaico">
<img class="g" src="{foto(F["plato_vino"], 900)}" alt="Plato servido con copa de vino" loading="lazy">
<img src="{foto(F["cocina_equipo"], 500)}" alt="Equipo cocinando" loading="lazy">
<img src="{foto(F["parrilla"], 500)}" alt="Carne a la parrilla con arroz" loading="lazy">
<img src="{foto(F["salon_calido"], 500)}" alt="Salón de restaurante" loading="lazy">
<img src="{foto(F["mesa_compartir"], 500)}" alt="Plato para compartir" loading="lazy">
</div>
<div class="centro" style="margin-top:56px"><span class="eyebrow">Para quién es</span><h2>Para negocios de comida que quieren vender más sin contratar más personal</h2>
<ul class="etiquetas"><li>Restaurantes</li><li>Cafeterías</li><li>Panaderías</li><li>Comidas rápidas</li><li>Cocinas ocultas</li></ul></div>
</div></section>

<section id="comprar" class="crema2"><div class="wrap"><div class="precio">
<div class="foto"><img src="{foto(F["carne"], 1000)}" alt="Plato de carne con vegetales" loading="lazy"></div>
<div class="info"><span class="eyebrow">Kit de IA para Restaurantes · Volumen 1</span>
<div class="monto">USD {PRECIO} <small>pago único</small></div>
<ul class="lista-check"><li>Manual de 17 módulos con 109 prompts listos para copiar</li><li>5 automatizaciones gratuitas paso a paso</li><li>3 casos prácticos y 15 listas de verificación</li><li>Hoja de costeo y rentabilidad (Excel)</li><li>Plan de implementación de 30 días</li><li>Funciona con las versiones gratuitas de ChatGPT, Claude o Gemini</li></ul>
<a class="btn" href="{HOTMART}">Comprar ahora</a>
<div class="garantia">{ICON["escudo"]}<span><strong>Garantía de 7 días.</strong> Si el kit no le sirve, le devolvemos el 100 % de su dinero.</span></div>
<p class="alt">¿Compra desde fuera de Latinoamérica? <a href="{GUMROAD}">Pague con tarjeta internacional en Gumroad</a>.</p>
</div></div></div></section>

<section id="coleccion" class="oscura"><div class="wrap">
<div class="centro"><span class="eyebrow" style="color:var(--azafran)">La colección</span><h2>Este es el Volumen 1. Vienen más.</h2>
<p class="lead">Cada volumen profundiza en una etapa del crecimiento de su restaurante. Quien compra el Volumen 1 recibe la noticia de cada lanzamiento en su correo.</p></div>
<div class="coleccion">
<div class="vol on"><small>Disponible</small><b>01</b><h3>Bases</h3><p>Método, carta y precios, atención, reputación, cocina, equipo y números.</p></div>
<div class="vol"><small>Próximamente</small><b>02</b><h3>Ventas y crecimiento digital</h3><p>Asistentes de IA para pedidos, publicidad con presupuestos pequeños y venta directa.</p></div>
<div class="vol"><small>Próximamente</small><b>03</b><h3>Operación inteligente y finanzas</h3><p>Costeo avanzado, inventario automatizado, tableros y proyecciones.</p></div>
<div class="vol"><small>Próximamente</small><b>04</b><h3>Escalar</h3><p>Nuevas sedes, marcas virtuales, estándares y preparación para franquiciar.</p></div>
</div>
<div class="medida"><div><span class="eyebrow" style="color:var(--azafran)">Servicio a la medida</span><h3>¿Prefiere que lo hagamos por usted?</h3>
<p>Diseñamos un kit exclusivo para su restaurante a partir de su carta, sus costos y sus metas: prompts adaptados, costeo de su carta, calendario de contenido con sus platos y plan de 90 días.</p></div>
<a class="btn btn-oro" href="mailto:{CONTACTO}?subject=Kit%20a%20la%20medida">Escribir a {CONTACTO}</a></div>
</div></section>

<section><div class="wrap"><div class="centro"><span class="eyebrow">Preguntas frecuentes</span><h2>Antes de comprar</h2></div>
<div class="faq">
<details><summary>¿Necesito saber de tecnología?</summary><p>No. Cada prompt se copia y se pega, y cada automatización viene explicada paso a paso.</p></details>
<details><summary>¿Tengo que pagar alguna herramienta?</summary><p>No. El kit usa las versiones gratuitas de ChatGPT, Claude o Gemini, WhatsApp Business y una cuenta de Google.</p></details>
<details><summary>¿Cómo recibo el kit?</summary><p>Al completar el pago, Hotmart (o Gumroad, si paga allí) le da acceso inmediato a los archivos.</p></details>
<details><summary>¿Habrá más volúmenes?</summary><p>Sí. Los volúmenes 2, 3 y 4 están en preparación y serán más extensos y especializados. Le avisaremos de cada lanzamiento al correo de su compra.</p></details>
<details><summary>¿Pueden hacer un kit solo para mi restaurante?</summary><p>Sí. Escríbanos a <a href="mailto:{CONTACTO}?subject=Kit%20a%20la%20medida">{CONTACTO}</a> con el nombre de su restaurante, su ciudad y lo que quiere mejorar, y le enviaremos una propuesta.</p></details>
<details><summary>¿Y si no me sirve?</summary><p>Tiene 7 días de garantía. Si el kit no le sirve, le devolvemos el 100 % de su dinero.</p></details>
</div></div></section>

<section style="padding-top:0"><div class="wrap"><div class="banda"><div><h2>¿Prefiere probar primero?</h2><p>Descargue gratis 10 prompts del Volumen 1 para su restaurante, sin registro.</p></div>
<a class="btn btn-oro" href="guia-gratis.html">Descargar la guía gratis</a></div></div></section>

<section id="guias" class="crema2"><div class="wrap">
<span class="eyebrow">Guías gratuitas</span><h2>Aprenda a usar la IA en su restaurante</h2>
<div class="guias">{guias}</div>
</div></section>

<section><div class="wrap"><div class="banda"><div><h2>¿Recomienda herramientas a restaurantes?</h2><p>Gane el 50 % de cada venta del kit con nuestro programa de afiliados en Hotmart.</p></div>
<a class="btn btn-oro" href="afiliados.html">Conocer el programa</a></div></div></section>
''' + pie(""))


def afiliados():
    return (head("Programa de afiliados · Atajo IA", "Gane el 50 % de cada venta recomendando el Kit de IA para Restaurantes.", "") +
f'''<div class="hero" style="min-height:560px"><img src="{foto(F["cocina_equipo"], 2000)}" alt="Equipo cocinando en un restaurante">
<div class="wrap"><span class="eyebrow" style="color:var(--azafran)">Programa de afiliados</span>
<h1>Gane el <em>50 %</em> de cada venta</h1>
<p>Recomiende el Kit de IA para Restaurantes a dueños de negocios de comida y reciba la mitad de cada venta. Hotmart registra sus ventas y le paga directamente.</p>
<div class="botones"><a class="btn btn-oro" href="{AFILIADOS}">Afiliarme gratis</a></div></div></div>

<section><div class="wrap">
<div class="centro"><span class="eyebrow">Cómo funciona</span><h2>Tres pasos y empieza a recomendar</h2></div>
<div class="trio">
<div class="foto-card"><img src="{foto(F["mesero_pedido"], 800)}" alt="" loading="lazy"><div><h3>1. Afíliese gratis</h3><p>Use el botón de esta página para afiliarse en Hotmart. La aprobación es automática.</p></div></div>
<div class="foto-card"><img src="{foto(F["chef_sonrie"], 800)}" alt="" loading="lazy"><div><h3>2. Reciba su enlace</h3><p>Obtiene su enlace único y los materiales de promoción listos para compartir.</p></div></div>
<div class="foto-card"><img src="{foto(F["plato_morado"], 800)}" alt="" loading="lazy"><div><h3>3. Gane el 50 %</h3><p>Por cada venta en los 180 días siguientes a un clic suyo, recibe el 50 %.</p></div></div>
</div></div></section>

<section class="crema2"><div class="wrap">
<span class="eyebrow">Ideal para</span><h2>Personas que ya hablan con dueños de restaurantes</h2>
<ul class="etiquetas" style="justify-content:flex-start"><li>Consultores de marketing</li><li>Proveedores de restaurantes</li><li>Creadores de contenido gastronómico</li><li>Contadores de pymes</li><li>Escuelas de cocina</li></ul>
<h2 style="margin-top:56px">Reglas del programa</h2>
<div class="reglas">
<div class="regla"><strong>Publicidad honesta</strong>No se permite publicidad engañosa ni prometer resultados de ventas.</div>
<div class="regla"><strong>Marca protegida</strong>No se permite pujar por la marca "Atajo IA" en anuncios de búsqueda.</div>
<div class="regla"><strong>Cero spam</strong>No se permite el envío de mensajes no solicitados.</div>
</div>
<div class="botones"><a class="btn" href="{AFILIADOS}">Afiliarme gratis en Hotmart</a></div>
</div></section>
''' + pie(""))


def guia_gratis():
    return (head("Guía gratis: 10 prompts de IA para restaurantes · Atajo IA",
                 "Descargue gratis 10 instrucciones listas para ChatGPT o Gemini: publicaciones del menú, respuestas a reseñas de Google y costo de un plato en minutos.", "") +
f'''<div class="hero" style="min-height:560px"><img src="{foto(F["chef_sonrie"], 2000)}" alt="Chef sonriendo en la cocina de un restaurante">
<div class="wrap"><span class="eyebrow" style="color:var(--azafran)">Guía gratuita · PDF</span>
<h1>10 prompts de IA <em>gratis</em> para su restaurante</h1>
<p>Instrucciones listas para copiar en ChatGPT o Gemini, en su versión gratuita: publicaciones del menú, respuestas a reseñas de Google, mensajes de WhatsApp y el costo de un plato en minutos. Sin registro y sin datos de pago.</p>
<div class="botones"><a class="btn btn-oro" href="guia-gratis-10-prompts-restaurantes.pdf" download>Descargar la guía gratis</a><a class="btn btn-sec" href="index.html">Ver el kit completo</a></div></div></div>

<section><div class="wrap"><div class="centro"><span class="eyebrow">Cómo usarla</span><h2>Tres pasos, cinco minutos</h2></div>
<div class="pasos">
<div class="paso"><h3>Descárguela</h3><p>Es un PDF corto que puede abrir en el celular o en el computador.</p></div>
<div class="paso"><h3>Copie un prompt</h3><p>Péguelo en ChatGPT o Gemini y cambie lo que está entre corchetes por los datos de su negocio.</p></div>
<div class="paso"><h3>Revise y use</h3><p>Revise siempre precios, alérgenos y datos antes de publicar o enviar.</p></div>
</div></div></section>

<section class="crema2"><div class="wrap"><div class="banda"><div><h2>¿Quiere los 109 prompts?</h2><p>Estos 10 salen del Kit de IA para Restaurantes · Volumen 1: 17 módulos, 5 automatizaciones gratuitas, hoja de costeo y plan de 30 días. USD {PRECIO}, con garantía de 7 días.</p></div>
<a class="btn" href="{HOTMART}">Quiero el kit completo</a></div></div></section>
''' + pie(""))


def main():
    arts = articulos()
    (RAIZ / "index.html").write_text(index(arts), encoding="utf-8")
    (RAIZ / "afiliados.html").write_text(afiliados(), encoding="utf-8")
    (RAIZ / "guia-gratis.html").write_text(guia_gratis(), encoding="utf-8")
    for a in arts:
        otros = [o for o in arts if o["slug"] != a["slug"]]
        (RAIZ / "articulos" / f'{a["slug"]}.html').write_text(pagina_articulo(a, otros), encoding="utf-8")
    print(f"Listo: index, afiliados y {len(arts)} artículos")


if __name__ == "__main__":
    main()
