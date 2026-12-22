import os as _os0; _os0.chdir(_os0.path.dirname(_os0.path.abspath(__file__)))   # copia para la nube de diario/pintar.py (modelo APROBADO el 20-dic): si cambia uno, cambiar el otro
#!/usr/bin/env python3
"""Diez opciones de diseño para la historia «Parte de nieve» (19-dic-2026, tarde).
Dulce: «no me gusta la idea… encontrar otro que vaya con el estilo de todas estas cosas que hemos hablado hoy…
prepárame 10 opciones». Estilo de hoy: foto a sangre, poca letra, Figtree con subrayado turquesa, tres franjas, frase corta.
Datos de muestra: el parte del viernes 18-dic (día abierto). HTML → Chrome → JPG 1080x1920."""
import os, subprocess
B = os.getcwd() + "/fondos/"
F = {"alc": B+"montanas-sierra-nevada/alcazaba-nevado-vertical-4x5.jpg", "alc2": B+"montanas-sierra-nevada/alcazaba-nevado.jpg",
     "mul": B+"montanas-sierra-nevada/mulhacen-cara-norte.jpg", "ata": B+"montanas-sierra-nevada/caras-norte-alcazaba-mulhacen-veleta-atardecer.jpg",
     "corn": B+"montanas-sierra-nevada/alcazaba-cornisa-mulhacen-nevados.jpg",
     "pico": B+"libres sin credito (3-nov)/sierra-atardecer-pico.jpg", "nub": B+"libres sin credito (3-nov)/snow-nubes.jpg",
     "vel": B+"libres sin credito (3-nov)/veleta-panoramica.jpg",
     "mdv": B+"montanas-sierra-nevada/mulhacen-desde-veleta.jpg", "cum": "/Users/dulcelopez/Desktop/POW/07 Fotos/Videos para la web (paisajes, 12-dic)/cumbres-nevadas-nubes.jpg"}
CRED = {"mdv": "Foto: M. Á. Hontanilla Pozo · CC BY-SA", "alc": "Foto: Juanjosepascua · CC BY-SA", "alc2": "Foto: Juanjosepascua · CC BY-SA", "corn": "Foto: Juanjosepascua · CC BY-SA",
        "mul": "Foto: Carlos Serra · CC BY-SA", "ata": "Foto: Andrés Martín Rodríguez · CC BY-SA"}
u = lambda k: "'file://" + F[k].replace(" ", "%20") + "'"
CSS = '''@font-face{font-family:F;src:url(file://AQUI_/fuentes/Figtree-variable.ttf);font-weight:300 900}
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:F,sans-serif;color:#fff;position:relative;background:#0d0d0a}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.velo{position:absolute;inset:0}
.pow{font:800 66px/1 F;letter-spacing:-.02em}.pow i{font-style:normal;color:#74b4b5}
.cap{font:700 24px/1.3 F;letter-spacing:.3em;text-transform:uppercase}
.u{background:linear-gradient(#74b4b5,#74b4b5) 0 92%/100% 10px no-repeat;padding-bottom:4px}
.cred{position:absolute;left:0;right:0;bottom:2px;text-align:center;font:500 17px/1 F;opacity:.6}
.fecha{font:800 46px/1.1 F;letter-spacing:-.02em;margin-top:10px}
.abs{position:absolute}.c{text-align:center}'''
CSS = CSS.replace("AQUI_", os.getcwd())
FECHA = "Viernes 18 de diciembre"
def arreglar(b):
    """19-dic: «poner la fecha del día un poco más grande, que la gente sepa que es actual»."""
    b = b.replace('Parte de nieve · %s' % FECHA, 'Parte de nieve</div><div class="fecha">%s' % FECHA)
    b = b.replace('Parte de nieve<br>%s' % FECHA, 'Parte de nieve</div><div class="fecha">%s' % FECHA)
    b = b.replace('</span> · %s' % FECHA, '</span></div><div class="fecha">%s' % FECHA)
    b = b.replace('class="cap" style="margin-top:30px">%s<' % FECHA, 'class="fecha" style="margin-top:22px">%s<' % FECHA)
    b = b.replace('Parte de nieve · 18 dic', 'Parte de nieve · <span style="font:800 34px/1 F;letter-spacing:0;text-transform:none">Vie 18 dic</span>')
    b = b.replace('</span> · 18 dic', '</span> · <span style="font:800 34px/1 F;letter-spacing:0;text-transform:none">Vie 18 dic</span>')
    b = b.replace('font:600 32px/1.2 F;margin-top:26px">%s · Sierra Nevada' % FECHA, 'font:800 46px/1.15 F;letter-spacing:-.02em;margin-top:26px">%s' % FECHA)
    b = b.replace('font:600 34px/1.2 F;margin-top:6px">%s · Sierra Nevada' % FECHA, 'font:800 44px/1.15 F;letter-spacing:-.02em;margin-top:8px">%s' % FECHA)
    b = b.replace('font:600 36px/1.2 F;margin-top:36px">%s<' % FECHA, 'font:800 46px/1.15 F;letter-spacing:-.02em;margin-top:30px">%s<' % FECHA)
    return b
def pag(body, cred=None, extra=""):
    body = arreglar(body)
    c = '<div class="cred">%s</div>' % CRED[cred] if cred in CRED else ""
    return '<!doctype html><meta charset="utf-8"><style>%s%s</style><body>%s%s</body>' % (CSS, extra, body, c)

# ---- parte REAL de hoy (20-dic-2026): sencilla «Una frase» + completa «Una frase» (un poco más clara, detalles turquesa)
import sys, json, datetime
sys.path.insert(0, os.getcwd()); import parte_nube as PN
hoy = PN.hoy_madrid(); x = PN.datos(*PN.elegir(PN.leer(), hoy))
CASO = os.environ.get("CASO", "")
if CASO == "abierta":
    x.update(estado="Abierta", prevision=False, retraso="", no_abre=False, pistas="9", remontes="8", avisos=["Aforo limitado."], cielo="Nuboso parcial", visibilidad="Total", temp="−5", tmin="−6", tmax="1", viento_min="15", viento_max="35")
if CASO == "retraso":
    x.update(estado="Prevision", prevision=True, retraso="10:30", no_abre=False, avisos=["Aforo limitado.", "Ts Parador abierto al público."])
if CASO == "cerrada":
    x.update(estado="Cerrada", prevision=False, retraso="", no_abre=True, pistas="0", remontes="0", avisos=[])
DIAS = ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]; MES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
FECHA = "%s %d de %s" % (DIAS[hoy.weekday()], hoy.day, MES[hoy.month-1])
TQ = "#8fd0d1"
esp = x["esp_max"] if x["esp_min"] == x["esp_max"] else "%s–%s" % (x["esp_min"], x["esp_max"])
cielo = x["cielo"].capitalize(); abre = x.get("retraso") or ""
dot = lambda c: '<span style="display:inline-block;width:17px;height:17px;border-radius:50%%;background:%s;margin:0 7px 0 0;vertical-align:-1px;border:2px solid #fff"></span>' % c
col = x["colores"]; nombres = (("V","#3a9b5c","verde"),("A","#2f6fb5","azul"),("R","#d04a3a","roja"),("N","#111","negra"))
PIS = '<span style="margin-left:14px"></span>'.join(dot(c) + "%d %s%s" % (col[k], n, "" if col[k]==1 else ("es" if n=="azul" else "s")) for k,c,n in nombres if col[k])
rem_sub = " · ".join("%d %s" % t if isinstance(t, tuple) else str(t) for t in x["remontes_tipos"]) if x["remontes_tipos"] else "abiertos"   # 20-dic: vienen como (4, "telesillas")
D = [("Pistas", x["pistas"], PIS or "abiertas"), ("Kilómetros", x["km"], "esquiables"), ("Desnivel", x["desnivel"] + " m", "de descenso"), ("Remontes", x["remontes"], rem_sub),
     ("Temperatura", x["temp"] + " °C", "hoy de %s a %s °C" % (x["tmin"], x["tmax"])), ("Viento", "%s–%s km/h" % (x["viento_min"], x["viento_max"]), "según la zona"),
     ("Cielo", cielo, "visibilidad " + x["visibilidad"].lower()), ("Índice UV", x["uv"], "zona de " + ", ".join(x["zonas"]))]
def rej():
    h = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 40px">'
    for a, b, c in D:
        h += '<div style="padding:22px 0 20px;border-top:2px solid %s"><div class="cap" style="font-size:23px;font-weight:800;color:%s">%s</div><div style="font:800 58px/1.05 F;letter-spacing:-.02em;margin-top:8px;white-space:nowrap">%s</div><div style="font:500 24px/1.25 F;opacity:.92;margin-top:6px">%s</div></div>' % (TQ + "88", TQ, a, b, c)
    return h + '</div>'
avs = ([("Apertura prevista a las %s." % abre)] if abre else []) + x["avisos"]
aviso = ('<div style="margin-top:22px;background:#74b4b5;color:#0d0d0a;border-radius:22px;padding:20px 26px;display:flex;gap:16px;align-items:baseline"><span class="cap" style="font-size:18px;white-space:nowrap">Aviso</span><span style="font:700 30px/1.3 F">%s</span></div>' % " ".join(avs) if avs else "") + '<div style="font:500 20px/1 F;opacity:.7;margin-top:26px">Datos del parte oficial de Sierra Nevada · %s h</div>' % x["hora"]
bg = lambda k, v, pos="center": '<div class="bg" style="background-image:url(%s);background-position:%s"></div><div class="velo" style="background:%s"></div>' % (u(k), pos, v)
top = lambda izq=False: ('<div class="abs%s" style="top:210px;left:%s;right:%s"><div class="pow">POW<i>.</i></div><div class="cap" style="margin-top:26px"><span style="color:%s">Parte de nieve</span></div><div class="fecha">%s</div></div>' % ("" if izq else " c", "80px" if izq else "0", "80px" if izq else "0", TQ, FECHA))

# ---- 20-dic-2026: UNA sola historia. Modelo elegido: «Buenos días, completo», con «Parte de nieve» y la fecha arriba
# en grande y sin el «Buenos días. Hay nieve polvo.». El mismo diseño con varias fotos, para ir alternando.
def rej2():
    h = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:44px 40px">'
    for a, b, c in [d for d in D if d[0] not in (('Desnivel', 'Índice UV', 'Pistas', 'Kilómetros', 'Remontes') if CERRADA else ('Desnivel', 'Índice UV'))]:
        h += '<div><div class="cap" style="font-size:23px;font-weight:800;color:%s">%s</div><div style="font:800 58px/1.05 F;letter-spacing:-.02em;margin-top:8px;white-space:nowrap">%s</div><div style="font:500 24px/1.25 F;opacity:.92;margin-top:6px">%s</div></div>' % (TQ, a, b, c)
    return h + '</div>'
_e = PN.elegir(PN.leer(), hoy)
_p = _e[0] if isinstance(_e, (tuple, list)) else _e
if CASO == "abierta":
    _p["nieve"]["longitud"] = "6,5 Km"; _p["general"]["textoprevisionapertura"] = "Aforo limitado."
    _p["remontes"] = dict([("tcalandalus", {"#text": "True"})] + [("ts%d" % i, {"#text": "True"}) for i in range(4)] + [("alfombra%d" % i, {"#text": "True"}) for i in range(3)])
if CASO == "retraso":
    _p["general"]["textoprevisionapertura"] = "Se retrasa la apertura a las 10:30h por limpieza de hielo en los remontes.Previsión de apertura para el dia 20 de diciembre, si las condiciones meteorológicas lo permiten. Aforo limitado. Ts Parador abierto al público."
if CASO == "cerrada":
    _p["general"]["textoprevisionapertura"] = "La estación permanece cerrada hoy por efectos de la adversa meteorología en las instalaciones y el área esquiable."
    _p["remontes"] = {}
_n = (_e[0] if isinstance(_e, (tuple, list)) else _e).get("nieve", {}) if isinstance((_e[0] if isinstance(_e, (tuple, list)) else _e), dict) else {}
ESP_OF = (_n.get("espesorborreguiles") or "").strip() or ("%s-%s" % (x["esp_min"], x["esp_max"]))
if "-" not in ESP_OF and not ESP_OF[:1].isdigit(): ESP_OF = "%s-%s" % (x["esp_min"], x["esp_max"])
CAL = (_n.get("calidadnieve") or x["calidad"]).strip()
_lon = (_n.get("longitud") or "").strip()
if _lon: D[1] = ("Kilómetros", _lon.replace("Km", "km"), "esquiables")
D[-1] = ("Índice UV", x["uv"], ""); D[-2] = ("Cielo", cielo, "visibilidad " + x["visibilidad"].lower())
# 20-dic: bajo los remontes, el desglose como lo pone Cetursa: «2 TC - 2 TS - 3 ALF» (telecabinas, telesillas, alfombras)
_rm = ((_e[0] if isinstance(_e, (tuple, list)) else _e).get("remontes", {}) or {}); _c = {"TC": 0, "TS": 0, "ALF": 0}
for _k, _v in _rm.items():
    if _k.startswith("@"): continue
    _est = (_v.get("#text") if isinstance(_v, dict) else _v) or ""
    if str(_est).strip().lower() in ("true", "prevision", "previsión", "abierto", "parcial"):
        _c["TC" if _k.startswith("tc") else "ALF" if _k.startswith("alfombra") else "TS"] += 1
_des = " - ".join("%d %s" % (_c[k], k) for k in ("TC", "TS", "ALF") if _c[k])
# 20-dic, 10:40: con la estación ya abierta el parte marca algún remonte que aún no cuenta en el total oficial
# (salían 8 contra 7 y el desglose caía a «2 telecabinas · 2 telesillas · 3 cintas»): si no cuadra, se cuentan solo los «True».
if sum(_c.values()) != int(x["remontes"] or 0):
    _c = {"TC": 0, "TS": 0, "ALF": 0}
    for _k, _v in _rm.items():
        if not _k.startswith("@") and str((_v.get("#text") if isinstance(_v, dict) else _v) or "").strip().lower() == "true":
            _c["TC" if _k.startswith("tc") else "ALF" if _k.startswith("alfombra") else "TS"] += 1
    _des = " - ".join("%d %s" % (_c[k], k) for k in ("TC", "TS", "ALF") if _c[k])
if _des and sum(_c.values()) == int(x["remontes"] or 0): D[3] = ("Remontes", x["remontes"], _des)
print("remontes:", _c, x["remontes"])
D[0] = ("Pistas", x["pistas"], "abiertas")   # 20-dic: «eso se lo quitamos» (el desglose por colores)
# 20-dic: «cuando hay retraso de apertura tiene que poner exactamente las mismas palabras que Cetursa»
import re as _re
_txt = ((_e[0] if isinstance(_e, (tuple, list)) else _e).get("general", {}) or {}).get("textoprevisionapertura") or ""
_fr = [s.strip() for s in _re.split(r"(?<=[a-záéíóúñ0-9)])\.\s*(?=[A-ZÁÉÍÓÚÑ])", _txt.strip()) if s.strip()]
CERRADA = bool(x.get("no_abre")) or str(x.get("estado", "")).strip().lower().startswith("cerrad")
_ret = [s if s.endswith(".") else s + "." for s in _fr if _re.search(r"cerrad|no abr|permanece" if CERRADA else r"retras", s, _re.I)]
if CERRADA and not _ret: _ret = ["Hoy la estación no abre."]
# 22-dic: «hay que eliminar esta frase del recuadro: Previsión de apertura para el día 22 de diciembre» (iba pegada tras un paréntesis y no se separaba)
# 20-dic: «el mensaje del retraso de apertura, cuando lo haya, ponlo más llamativo»: recuadro turquesa justo debajo de la fecha
BANDA = ('<div style="margin-top:34px;background:rgba(255,255,255,.32);color:#fff;border:5px solid #74b4b5;border-radius:22px;padding:22px 28px;font:700 27px/1.45 F;letter-spacing:.16em;text-transform:uppercase;text-align:center">%s</div>' % " ".join(_ret)) if _ret else ""
# 20-dic: «en estación cerrada pon esto en negrita: PERMANECE CERRADA HOY»: el resto de la frase, más fino
if CERRADA and BANDA:
    BANDA = BANDA.replace("font:700 27px/1.45 F", "font:500 27px/1.45 F")
    BANDA = _re.sub(r"(permanecer?[áa]? cerrada hoy|permanecer?[áa]? cerrada|no abr\w+ hoy|cerrada hoy)", r'<b style="font-weight:900">\1</b>', BANDA, count=1, flags=_re.I)
# 22-dic: «"se retrasa la apertura a las 10:30 h" tiene que estar en negrita»: el resto de la frase, más fino (como en cerrada)
if BANDA and not CERRADA:
    BANDA = BANDA.replace("font:700 27px/1.45 F", "font:500 27px/1.45 F")
    BANDA = _re.sub(r"(se retrasa[^.]*?a las \d{1,2}\s*[:.,]?\s*\d{0,2}\s*h?\b)", r'<b style="font-weight:900">\1</b>', BANDA, count=1, flags=_re.I)
# 20-dic: «cuando haya retraso hay que marcar que lo que pone abajo es la previsión, porque por el momento está cerrada»
_prev = [s if s.endswith(".") else s + "." for s in _fr if _re.search(r"previsi[oó]n de apertura", s, _re.I)]
ES_PREV = (bool(x.get("prevision")) or bool(_ret)) and not CERRADA
# 20-dic: «esto quítalo» (la frase «Previsión de apertura para el día…»): fuera; la previsión se nota en «previstas»/«previstos»
if ES_PREV:
    D[0] = ("Pistas", x["pistas"], "previstas"); D[1] = (D[1][0], D[1][1], "previstos")
if _ret: avs = list(x["avisos"])
print("oficial:", ESP_OF, CAL, _lon)
print("aviso:", avs)
aviso2 = ('<div style="margin-top:34px;border-top:2px solid #ffffff66;padding-top:26px"><span class="cap" style="font-size:23px;font-weight:800;color:%s">Aviso de la estación</span><div style="font:600 32px/1.3 F;margin-top:8px">%s</div></div>' % (TQ, " ".join(avs)) if avs else "") + '<div style="font:500 20px/1 F;opacity:.7;margin-top:28px">Datos del parte oficial de Sierra Nevada · %s h</div>' % x["hora"]
VELOS = {'0': 'linear-gradient(#0b1b2be6 0%,#0b1b2bb3 55%,#0b1b2b66 100%)', '1': 'linear-gradient(#0b1b2bc4 0%,#0b1b2b8f 55%,#0b1b2b47 100%)', '2': 'linear-gradient(#0b1b2ba6 0%,#0b1b2b70 55%,#0b1b2b33 100%)'}
VELO = VELOS[os.environ.get('VELO', '2')]   # 20-dic: «me gusta la B» (el más claro)
FOTOS = [("alc", "center bottom", "Alcazaba"), ("mdv", "center", "Mulhacen desde el Veleta"), ("mul", "center", "Mulhacen cara norte"), ("corn", "center 30%", "Alcazaba y Mulhacen")]   # 20-dic: «fotos me gustan la 1, 2, 4 y 5» (fuera Alcazaba de frente y Veleta)
O = {}
_solo = int(os.environ.get("FOTO", "0"))
for i, (k, pos, nom) in [z for z in enumerate([(a_, b_, c_) for a_, b_, c_ in FOTOS], 1) if not _solo or z[0] == _solo]:
    O["%d - %s" % (i, nom)] = pag(bg(k, VELO, pos) +
      ('<div class="abs" style="top:%dpx;left:80px;right:80px"><div class="pow">POW<i>.</i></div>' % (200 if (BANDA and not CERRADA) else 250) +   # 22-dic: «el modelo de retraso de apertura hay que subir el texto un poco»
       '<div style="font:800 128px/.98 F;letter-spacing:-.04em;margin-top:44px">Parte de <span style="color:%s">nieve</span></div>'
       '<div style="font:800 62px/1.1 F;letter-spacing:-.025em;margin-top:16px">%s</div>' % (TQ, FECHA))
      + BANDA +
      ('<div class="cap" style="font-size:27px;font-weight:800;color:%s;margin-top:%dpx">Espesores: %s</div>'
       '<div style="font:800 118px/1 F;letter-spacing:-.035em;margin-top:10px;white-space:nowrap">%s<span style="font:800 56px/1 F;letter-spacing:-.01em"> cm</span></div>'
       '<div style="font:500 30px/1.25 F;opacity:.92;margin-top:10px">Zonas: %s</div>'
       '<div style="margin-top:%dpx">' % (TQ, 44 if BANDA else 60, CAL, ESP_OF, ", ".join(x["zonas"]), 48 if BANDA else 60))
      + rej2() + aviso2 + '</div></div>', k)
CH = PN.chrome()
from PIL import Image, ImageDraw, ImageFont
pref = "%s - Parte de nieve - " % hoy.isoformat(); ims = []
for n, h in O.items():
    open("salida/%s.html" % n, "w", encoding="utf-8").write(h)
    subprocess.run([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1080,1920", "--allow-file-access-from-files", "--virtual-time-budget=2500", "--screenshot=%s/salida/%s.png" % (os.getcwd(), n), "file://%s/salida/%s.html" % (os.getcwd(), n.replace(" ", "%20"))], capture_output=True, timeout=180)
    im = Image.open("salida/%s.png" % n).convert("RGB"); im.save("salida/%s%s.jpg" % (pref, n), quality=93); os.remove("salida/%s.png" % n); ims.append((n, im.resize((432, 768))))
f = ImageFont.truetype(os.getcwd() + "/fuentes/Figtree-variable.ttf", 24); f.set_variation_by_axes([800])
sh = Image.new("RGB", (4*460+40, 880), "#f6f9f9"); d = ImageDraw.Draw(sh)
for j, (n, im) in enumerate(ims): d.text((30+j*460, 30), n.replace(" - ", " · "), fill="#0d0d0a", font=f); sh.paste(im, (30+j*460, 84))
if not _solo: sh.save("salida/ELIGE - las 4 fotos elegidas.jpg", quality=88)
print(x["estado"], x["hora"], x.get("retraso"), x["pistas"], x["no_abre"])
