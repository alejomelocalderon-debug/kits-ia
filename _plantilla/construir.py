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
from partes import ESCENAS, head, pie, HOTMART, GUMROAD, AFILIADOS, PRECIO, CONTACTO, SITIO

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Escena (ver ESCENAS en partes.py) y etiqueta por artículo; los nuevos sin entrada rotan
ARTS = {
 "chatgpt-para-restaurantes": ("prompts", "Prompts"),
 "whatsapp-business-restaurante": ("whatsapp", "WhatsApp"),
 "responder-resenas-google": ("resenas", "Reseñas"),
 "temporada-navidad-fin-de-ano-restaurante": ("navidad", "Temporada"),
 "costo-de-platos-con-ia": ("costos", "Costos"),
 "instagram-restaurante-con-ia": ("redes", "Redes"),
 "enero-temporada-baja-restaurante": ("enero", "Temporada"),
 "capacitar-personal-restaurante-con-ia": ("equipo", "Equipo"),
 "carta-digital-qr-restaurante": ("cafe", "Carta digital"),
 "ingenieria-de-menu-con-ia": ("menu", "Carta"),
 "punto-de-equilibrio-restaurante": ("equilibrio", "Números"),
 "ia-restaurantes-zipaquira-sabana-centro": ("sal", "Zipaquirá"),
}
ROTACION = ["cocina", "local", "mitad", "automatiza", "gratis", "medida", "treinta"]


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
        escena, etiqueta = ARTS.get(a["slug"], (None, "Guía"))
        a["escena"] = escena or next(libres)
        a["tono"] = ESCENAS[a["escena"]]
        a["etiqueta"] = etiqueta
    return arts


def tarjeta_guia(a, raiz):
    return (f'<a class="guia" href="{raiz}articulos/{a["slug"]}.html"><img src="{raiz}img/{a["escena"]}-s.webp" alt="" width="800" height="500" loading="lazy">'
            f'<h3>{a["titulo"]}</h3></a>')


COPIAR_JS = """<script>
document.querySelectorAll('article pre').forEach(function(pre){
  var b=document.createElement('button');b.className='copiar';b.type='button';b.textContent='Copiar';
  b.onclick=function(){var t=pre.innerText.replace(/Copiar$|¡Copiado!$/,'').trim();
    (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='¡Copiado!';setTimeout(function(){b.textContent='Copiar'},1800)}).catch(function(){})};
  pre.appendChild(b);});
</script>"""


def portada_kit(raiz):
    return f'<img class="tapa" src="{raiz}img/kit-portada.webp" alt="Portada del Kit de IA para Restaurantes, Volumen 1" width="700" height="990" loading="lazy">'


def pagina_articulo(a, otros):
    extra = f'<script type="application/ld+json">{a["ld"]}</script>\n' if a["ld"] else ""
    rel = "".join(tarjeta_guia(o, "../") for o in otros[:3])
    return (head(f'{a["titulo"]} · Atajo IA', a["desc"], "../", extra, a["escena"], a["tono"]) +
f'''<div class="art-hero t-{a["tono"]}"><div class="art-txt"><p class="migas"><a href="../index.html#guias">Guías gratuitas</a> / {a["etiqueta"]}</p><h1>{a["titulo"]}</h1></div>
<img src="../img/{a["escena"]}.webp" alt="" width="1600" height="1000" fetchpriority="high"></div>
<div class="wrap angosto"><article>
<!--CUERPO-->
{a["cuerpo"]}
<!--/CUERPO-->
</article>
<aside class="cta-kit t-m">{portada_kit("../")}<div><h2>El sistema completo para su restaurante</h2>
<p>109 prompts, 17 módulos, 5 automatizaciones gratuitas y hoja de costeo en Excel.</p>
<a class="btn" href="{HOTMART}">Comprar el kit por USD {PRECIO}</a></div></aside>
</div>
<section class="guias-rel"><div class="wrap"><h2>Más guías gratuitas</h2><div class="guias">{rel}</div></div></section>
{COPIAR_JS}
''' + pie("../"))


# Ejemplo de costeo (cifras ilustrativas): capa, costo, altura en la foto (%), lado
CAPAS = [("Pan", .45, 6, "i"), ("Lechuga", .12, 20, "d"), ("Cebolla", .08, 30, "i"), ("Salsa", .10, 41, "d"),
         ("Tomate", .15, 51, "i"), ("Queso", .30, 62, "d"), ("Carne", 1.40, 82, "i")]

# El índice del PDF contado como una carta de restaurante: (grupo, [(módulo, título, lo que trae)])
CARTA = [
 ("Para vender más", [(3, "Menú, precios y rentabilidad", "15 prompts"), (4, "Redes sociales y contenido", "15 prompts"), (5, "WhatsApp, pedidos y domicilios", "15 prompts"),
                      (11, "Marketing local y fidelización", "10 prompts")]),
 ("Para que vuelvan", [(6, "Reseñas y reputación en Google", "10 prompts"), (7, "Servicio en salón y ventas en mesa", "8 prompts")]),
 ("Para ordenar la casa", [(8, "Cocina, compras e inventario", "12 prompts"), (9, "Equipo y talento humano", "10 prompts"), (10, "Números del negocio", "8 prompts")]),
 ("Para empezar bien", [(1, "El método", "3 prompts"), (2, "Ficha maestra de su negocio", "3 prompts"), (14, "Plan de 30 días", "1 hora al día")]),
 ("Para tener a la mano", [(12, "Automatizaciones gratuitas", "5 guías"), (13, "Casos prácticos", "3 casos"), (15, "Listas de verificación", "15 listas"), (16, "Glosario", "de consulta"), (17, "Lo que viene", "la colección")]),
]

AUTOS = ["WhatsApp que responde solo", "Reservas que se registran solas", "Reseñas con código QR", "Carta digital que usted actualiza", "Reporte semanal de ventas"]

COSTEO_JS = """<script>
(function(){
  var r=document.getElementById('precio');if(!r)return;
  var costo=parseFloat(r.dataset.costo),f=function(n){return n.toFixed(2).replace('.',',')};
  function p(){var v=parseFloat(r.value),c=Math.round(costo/v*100);
    document.getElementById('v-precio').textContent='$'+f(v);
    document.getElementById('v-pct').textContent=c+' %';
    document.getElementById('v-queda').textContent='$'+f(v-costo);
    document.getElementById('v-juicio').textContent=c>35?'Por encima del 35 %: suba el precio o ajuste la receta.':c>=28?'Dentro del rango en el que trabajan muchos restaurantes (28 a 35 %).':'Por debajo del 28 %: hay margen para un combo o una promoción.';
    r.style.setProperty('--p',((v-r.min)/(r.max-r.min)*100)+'%');}
  r.addEventListener('input',p);p();
})();
</script>"""


def index(arts):
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": "Kit de IA para Restaurantes · Volumen 1", "brand": "Atajo IA",
        "description": "109 prompts, 17 módulos, 5 automatizaciones gratuitas, casos prácticos y hoja de costeo para restaurantes.",
        "image": SITIO + "img/hero.webp", "offers": {"@type": "Offer", "price": PRECIO, "priceCurrency": "USD", "url": HOTMART}}, ensure_ascii=False)
    guias = "".join(tarjeta_guia(a, "") for a in arts)
    total = sum(c[1] for c in CAPAS)
    f = lambda n: f"{n:.2f}".replace(".", ",")
    capas = "".join(f'<li class="{lado}" style="--y:{y}%"><span>{n}</span><b>${f(c)}</b></li>' for n, c, y, lado in CAPAS)
    carta = "".join(f'<div class="grupo"><h3>{g}</h3><ul>' + "".join(f'<li><span>{t}</span><i></i><b>{q}</b></li>' for _, t, q in items) + "</ul></div>" for g, items in CARTA)
    perros = "".join(f'<li><img src="img/corte-perro{i}.webp" alt="" loading="lazy"><span>{t}</span></li>' for i, t in enumerate(AUTOS, 1))
    estrellas = '<img src="img/corte-estrella.webp" alt="" loading="lazy">' * 5
    hojas = "".join(f'<img src="img/hoja-{i}.webp" alt="{t}" width="620" height="877" loading="lazy">' for i, t in
                    enumerate(["Página del módulo de menú, precios y rentabilidad", "Página con prompts listos para copiar", "Página con un ejemplo de costeo resuelto", "Página del módulo de reseñas en Google"], 1))
    return (head("Kit de IA para Restaurantes · Atajo IA",
                 "Volumen 1: 109 prompts, 17 módulos y 5 automatizaciones gratuitas para que su restaurante venda más, atienda mejor y controle sus costos con inteligencia artificial.",
                 "", f'<script type="application/ld+json">{ld}</script>\n', "hero") +
f'''<section class="hero">
<picture><source media="(max-width:860px)" srcset="img/hero-movil.webp"><img src="img/hero.webp" alt="Un celular servido en un plato como si fuera el plato fuerte, con limón, cilantro y salsa" width="2200" height="1242" fetchpriority="high"></picture>
<div class="wrap"><div class="hero-txt">
<h1>Usted cocina. La inteligencia artificial atiende lo demás.</h1>
<p>109 instrucciones listas para copiar en ChatGPT, Claude o Gemini gratis. Venda más, responda WhatsApp al instante y sepa cuánto gana con cada plato.</p>
<div class="botones"><a class="btn" href="{HOTMART}">Comprar el kit por USD {PRECIO}</a><a class="enlace" href="#dentro">Ver el kit por dentro</a></div>
<p class="garantia">Acceso inmediato y 7 días de garantía.</p>
</div></div></section>

<section id="dentro" class="dentro"><div class="wrap">
<h2>Mírelo por dentro</h2>
<p class="lead">Un manual en PDF de 17 módulos, más una hoja de Excel que calcula el costo y la rentabilidad de sus platos. Sin teoría de relleno: se abre, se copia y se usa.</p></div>
<div class="hojas">{portada_kit("")}{hojas}</div>
</section>

<section class="costeo t-b"><div class="wrap">
<div class="costeo-txt"><h2>¿Cuánto le deja de verdad una hamburguesa?</h2>
<p>La hoja de costeo del kit hace esta cuenta con cada plato de su carta. Mueva el precio y vea qué pasa.</p>
<div class="calc"><label for="precio">Precio de venta <output id="v-precio" for="precio">$8,00</output></label>
<input id="precio" type="range" min="5" max="14" step="0.25" value="8" data-costo="{total:.2f}">
<dl><div><dt>Costo de ingredientes</dt><dd>${f(total)}</dd></div><div><dt>Porcentaje de costo</dt><dd id="v-pct">33 %</dd></div><div><dt>Le queda por unidad</dt><dd id="v-queda">$5,40</dd></div></dl>
<p id="v-juicio" aria-live="polite">Dentro del rango en el que trabajan muchos restaurantes (28 a 35 %).</p></div>
<p class="nota">Cifras de ejemplo. Lo que queda todavía debe cubrir nómina, arriendo, servicios e impuestos.</p></div>
<div class="despiece"><img src="img/corte-hambur.webp" alt="Hamburguesa separada en capas: pan, lechuga, cebolla, salsa, tomate, queso y carne" width="494" height="1196" loading="lazy"><ul>{capas}</ul></div>
</div></section>

<section class="wasap t-c"><div class="wrap">
<div><h2>Responda el WhatsApp sin soltar la sartén</h2>
<p>Mensajes de bienvenida, reservas, pedidos, demoras y cobros, escritos con el tono de su negocio. Usted los configura una vez en WhatsApp Business.</p></div>
<div class="charla" role="img" aria-label="Ejemplo de conversación por WhatsApp entre un cliente y el restaurante"><p class="el">Hola, ¿tienen mesa para 4 hoy?</p><p class="yo">¡Hola! Sí, tenemos mesa a las 7:00 y a las 8:30. ¿Cuál le reservo?</p><p class="el">7:00, por favor. ¿Hay algo sin gluten?</p><p class="yo">Listo, mesa para 4 a las 7:00. Le envío los platos sin gluten de la carta.</p></div>
</div><img class="mano" src="img/corte-mano-burger.webp" alt="" width="776" height="573" loading="lazy"></section>

<section class="resenas t-r"><div class="wrap">
<div class="estrellas" role="img" aria-label="Cinco estrellas hechas con rodajas de carambola">{estrellas}</div>
<h2>Una mala reseña también se puede servir bien</h2>
<div class="dos"><blockquote><p>«La comida llegó fría y nadie nos dio una explicación.»</p><footer>Reseña de ejemplo</footer></blockquote>
<blockquote class="resp"><p>«Gracias por contarnos, Laura. Un plato frío no es lo que queremos servir. Ya revisamos la entrega de ese turno y nos gustaría atenderla de nuevo. ¿Nos escribe al WhatsApp del restaurante?»</p><footer>Respuesta de ejemplo con el prompt 6.2 del kit</footer></blockquote></div>
</div></section>

<section class="carta"><div class="wrap"><div class="carta-hoja">
<h2>La carta completa</h2><p class="lead">17 módulos. Pida lo que necesite hoy y deje el resto para mañana.</p>
<div class="grupos">{carta}</div>
</div></div></section>

<section class="autos t-s"><div class="wrap"><h2>Cinco automatizaciones para llevar</h2>
<p class="lead">Explicadas paso a paso, con herramientas gratuitas y sin programar.</p>
<ul class="perros">{perros}</ul></div></section>

<section class="treinta"><img src="img/treinta.webp" alt="Panal de huevos visto desde arriba" width="1600" height="1000" loading="lazy"><div class="wrap"><div class="ficha t-m"><h2>30 días, una hora al día</h2>
<p>El kit trae un plan de cuatro semanas que le dice qué hacer cada día: primero la ficha de su negocio, después la carta, las ventas y por último los números.</p></div></div></section>

<section id="comprar" class="comprar t-m"><div class="wrap">
<div class="tapa-caja">{portada_kit("")}</div>
<div><h2>Kit de IA para Restaurantes, Volumen 1</h2>
<p class="monto">USD {PRECIO}</p><p class="unico">Un solo pago. Los archivos son suyos.</p>
<ul class="lista"><li>Manual en PDF con 109 prompts en 17 módulos</li><li>Hoja de costeo y rentabilidad en Excel</li><li>5 automatizaciones gratuitas paso a paso</li><li>3 casos prácticos y 15 listas de verificación</li><li>Plan de implementación de 30 días</li></ul>
<a class="btn" href="{HOTMART}">Comprar el kit por USD {PRECIO}</a>
<p><strong>Garantía de 7 días.</strong> Si el kit no le sirve, le devolvemos el 100 % de su dinero.</p>
<p class="alt">¿Compra desde fuera de Latinoamérica? <a href="{GUMROAD}">Pague con tarjeta internacional en Gumroad</a>.</p></div>
</div></section>

<section class="prueba"><img src="img/gratis.webp" alt="Una mano toma una papa frita" width="1600" height="1000" loading="lazy"><div class="wrap"><div class="ficha t-b"><h2>Pruebe una antes de pedir el plato</h2>
<p>Descargue gratis 10 prompts del kit. Sin registro y sin datos de pago.</p><a class="btn" href="guia-gratis.html">Descargar 10 prompts gratis</a></div></div></section>

<section id="guias"><div class="wrap"><h2>Guías gratuitas para su restaurante</h2><div class="guias">{guias}</div></div></section>

<section id="coleccion" class="coleccion t-b"><div class="wrap"><h2>Este es el Volumen 1. Vienen tres más.</h2>
<p class="lead">Quien compra el Volumen 1 recibe la noticia de cada lanzamiento en su correo.</p>
<ol><li class="t-m"><b>1</b><h3>Bases</h3><p>Método, carta y precios, atención, reputación, cocina, equipo y números.</p><span>Disponible</span></li>
<li class="t-r"><b>2</b><h3>Ventas y crecimiento digital</h3><p>Asistentes de IA para pedidos, publicidad con presupuestos pequeños y venta directa.</p><span>Próximamente</span></li>
<li class="t-c"><b>3</b><h3>Operación inteligente y finanzas</h3><p>Costeo avanzado, inventario automatizado, tableros y proyecciones.</p><span>Próximamente</span></li>
<li class="t-s"><b>4</b><h3>Escalar</h3><p>Nuevas sedes, marcas virtuales, estándares y preparación para franquiciar.</p><span>Próximamente</span></li></ol>
</div></section>

<section class="medida"><img src="img/medida.webp" alt="Una cinta métrica alrededor de un ají" width="1600" height="1000" loading="lazy"><div class="wrap"><div class="medida-txt"><h2>¿Lo prefiere hecho a la medida?</h2>
<p>Preparamos un kit exclusivo con su carta, sus costos y sus metas: prompts adaptados, costeo de sus platos, calendario de contenido y plan de 90 días.</p>
<a class="btn" href="mailto:{CONTACTO}?subject=Kit%20a%20la%20medida">Pedir una propuesta</a><p class="alt">O escriba a {CONTACTO}</p></div></div></section>

<section class="preguntas"><div class="wrap"><h2>Antes de comprar</h2>
<div class="faq">
<details><summary>¿Necesito saber de tecnología?</summary><p>No. Cada prompt se copia y se pega, y cada automatización viene explicada paso a paso.</p></details>
<details><summary>¿Tengo que pagar alguna herramienta?</summary><p>No. El kit usa las versiones gratuitas de ChatGPT, Claude o Gemini, WhatsApp Business y una cuenta de Google.</p></details>
<details><summary>¿Sirve para una cafetería o una cocina oculta?</summary><p>Sí. Funciona para restaurantes, cafeterías, panaderías, comidas rápidas y cocinas ocultas, y trae un caso práctico de cafetería y otro de cocina oculta.</p></details>
<details><summary>¿Cómo recibo el kit?</summary><p>Al completar el pago, Hotmart (o Gumroad, si paga allí) le da acceso inmediato a los archivos.</p></details>
<details><summary>¿La IA se puede equivocar?</summary><p>Sí. Revise siempre precios, alérgenos y datos antes de publicar o enviar una respuesta.</p></details>
<details><summary>¿Y si no me sirve?</summary><p>Tiene 7 días de garantía. Si el kit no le sirve, le devolvemos el 100 % de su dinero.</p></details>
</div></div></section>

<section class="mitad t-m"><div class="wrap"><img src="img/corte-sandwich2.webp" alt="Sándwich partido en dos mitades" loading="lazy"><div><h2>La mitad es suya</h2><p>Recomiende el kit a dueños de restaurantes y gane el 50 % de cada venta con nuestro programa de afiliados en Hotmart.</p>
<a class="btn" href="afiliados.html">Conocer el programa</a></div></div></section>
{COSTEO_JS}
''' + pie(""))


def afiliados():
    return (head("Programa de afiliados · Atajo IA", "Gane el 50 % de cada venta recomendando el Kit de IA para Restaurantes.", "", "", "mitad") +
f'''<div class="art-hero t-m"><div class="art-txt"><h1>La mitad de cada venta es suya</h1>
<p>Recomiende el Kit de IA para Restaurantes y gane el 50 %. Hotmart registra sus ventas y le paga directamente.</p>
<div class="botones"><a class="btn" href="{AFILIADOS}">Afiliarme gratis</a></div></div>
<img src="img/mitad.webp" alt="Sándwich partido en dos mitades" width="1600" height="1000" fetchpriority="high"></div>

<section><div class="wrap"><h2>Así funciona</h2>
<ol class="pasos"><li class="t-s"><h3>Afíliese gratis</h3><p>Use el botón de esta página para afiliarse en Hotmart. La aprobación es automática.</p></li>
<li class="t-r"><h3>Comparta su enlace</h3><p>Recibe un enlace único y materiales de promoción listos para compartir.</p></li>
<li class="t-c"><h3>Gane el 50 %</h3><p>Por cada venta en los 180 días siguientes a un clic suyo, recibe la mitad.</p></li></ol></div></section>

<section class="t-b"><div class="wrap reglas"><div><h2>Ideal para quien ya habla con dueños de restaurantes</h2>
<p class="lead">Consultores de marketing, proveedores, creadores de contenido gastronómico, contadores de pymes y escuelas de cocina.</p>
<a class="btn" href="{AFILIADOS}">Afiliarme gratis</a></div>
<dl><dt>Publicidad honesta</dt><dd>No se permite publicidad engañosa ni prometer resultados de ventas.</dd>
<dt>Marca protegida</dt><dd>No se permite pujar por la marca «Atajo IA» en anuncios de búsqueda.</dd>
<dt>Cero spam</dt><dd>No se permite el envío de mensajes no solicitados.</dd></dl></div></section>
''' + pie(""))


def guia_gratis():
    return (head("Guía gratis: 10 prompts de IA para restaurantes · Atajo IA",
                 "Descargue gratis 10 instrucciones listas para ChatGPT o Gemini: publicaciones del menú, respuestas a reseñas de Google y costo de un plato en minutos.", "", "", "gratis", "b") +
f'''<section class="prueba sola"><img src="img/gratis.webp" alt="Una mano toma una papa frita" width="1600" height="1000" fetchpriority="high"><div class="wrap"><div class="ficha t-b"><h1>10 prompts gratis para su restaurante</h1>
<p>Instrucciones listas para copiar en ChatGPT o Gemini: publicaciones del menú, respuestas a reseñas, mensajes de WhatsApp y el costo de un plato. Sin registro y sin datos de pago.</p>
<a class="btn" href="guia-gratis-10-prompts-restaurantes.pdf" download>Descargar la guía en PDF</a></div></div></section>

<section><div class="wrap"><h2>Listo en cinco minutos</h2>
<ol class="pasos"><li class="t-m"><h3>Descárguela</h3><p>Es un PDF corto que puede abrir en el celular o en el computador.</p></li>
<li class="t-r"><h3>Copie un prompt</h3><p>Péguelo en ChatGPT o Gemini y cambie lo que está entre corchetes por los datos de su negocio.</p></li>
<li class="t-c"><h3>Revise y use</h3><p>Revise siempre precios, alérgenos y datos antes de publicar o enviar.</p></li></ol></div></section>

<section class="sin-tope"><div class="wrap"><aside class="cta-kit t-m">{portada_kit("")}<div><h2>¿Se quedó con hambre?</h2>
<p>El kit completo trae 109 prompts en 17 módulos, 5 automatizaciones gratuitas y hoja de costeo, con garantía de 7 días.</p>
<a class="btn" href="{HOTMART}">Comprar el kit por USD {PRECIO}</a></div></aside></div></section>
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
