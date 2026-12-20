#!/usr/bin/env python3
"""Los cuatro diseños de la historia «Parte de nieve» que le gustan a Dulce (19-dic-2026), con datos de verdad.

  A · Una frase        «Hoy, 20–40 cm de nieve polvo.» + rejilla de datos
  B · Tres cifras      cm · pistas · temperatura en grande + rejilla
  C · Tres franjas     nieve / pistas / cielo, cada una sobre su foto
  D · ¿Se esquía hoy?  «Sí.» + rejilla. Es también el de los días raros: «No.» y «Desde las 10:30.»

Dulce, 19-dic: «podemos alternar entre esos» → se alternan solos, uno cada día (A, B, C, D, A…).
Los días que la estación no abre o abre tarde sale siempre el D, que es el que lo dice en grande.

TONO: "1" igual de oscuro · "2" un poco más claro.   TURQUESA: detalles en el turquesa del logo.
Nunca fondo negro ni paneles de color (dicho por ella el 19-dic).

  python3 disenos.py muestra <carpeta>   → pinta los cuatro y los días raros con datos de muestra
"""
import os, sys, datetime, html as H

AQUI = os.path.dirname(os.path.abspath(__file__))
TONO = os.environ.get("PARTE_TONO", "1")
TURQUESA = os.environ.get("PARTE_TURQUESA", "1") == "1"
LOGO_TQ = "#74b4b5"                       # el turquesa del logo
TQ = "#8fd0d1" if TURQUESA else "#ffffff"   # un punto más claro, para que se lea sobre la foto
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
MES3 = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
CRED = {"mdv": "Foto: M. Á. Hontanilla Pozo · CC BY-SA", "alc": "Foto: Juanjosepascua · CC BY-SA",
        "alc2": "Foto: Juanjosepascua · CC BY-SA"}
COLORES = [("V", "verde", "verdes", "#3a9b5c"), ("A", "azul", "azules", "#2f6fb5"),
           ("R", "roja", "rojas", "#d04a3a"), ("N", "negra", "negras", "#111111")]
CSS = '''@font-face{font-family:F;src:url(fuentes/Figtree-variable.ttf);font-weight:300 900}
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:F,sans-serif;color:#fff;position:relative;background:#0b1b2b}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.velo{position:absolute;inset:0}
.pow{font:800 54px/1 F;letter-spacing:-.02em}.pow i{font-style:normal;color:#74b4b5}
.cap{font:700 24px/1.3 F;letter-spacing:.3em;text-transform:uppercase}
.u{background:linear-gradient(#74b4b5,#74b4b5) 0 92%/100% 10px no-repeat;padding-bottom:4px}
.cred{position:absolute;left:0;right:0;bottom:36px;text-align:center;font:500 19px/1 F;opacity:.6}
.abs{position:absolute}.c{text-align:center}'''


def velo():
    return ('linear-gradient(#0b1b2bd9 0%,#0b1b2b99 40%,#0b1b2bb3 100%)' if TONO == "1"
            else 'linear-gradient(#0b1b2bb3 0%,#0b1b2b66 40%,#0b1b2b8c 100%)')


def e(s):
    return H.escape(str(s or ""))


def cabe(texto, ancho, maximo, factor=0.56):
    """Tamaño de letra para que «texto» quepa en «ancho» píxeles sin partirse."""
    return max(40, min(maximo, int(ancho / (max(len(texto), 1) * factor))))


def cm(x):
    if x["esp_min"] and x["esp_max"] and x["esp_min"] != x["esp_max"]:
        return "%s–%s" % (x["esp_min"], x["esp_max"])
    return x["esp_max"] or x["esp_min"]


def cielo_corto(x):
    c = x["cielo"] or ""
    return {"Parcialmente nuboso": "Sol y nubes", "Cubierto y nevando": "Nevando", "Cubierto y lloviendo": "Lloviendo"}.get(c, c) or "–"


def estado(x):
    """normal · no_abre · retraso · cerrada"""
    cerrada = x["remontes"] in ("", "0") and not x["prevision"]
    if x.get("no_abre"):
        return "no_abre"
    # 20-dic: el aviso «se retrasa la apertura a las 10:30» puede seguir escrito cuando ya ha abierto.
    # Solo cuenta mientras el parte sigue en previsión o sin remontes; si ya hay remontes abiertos, está abierta.
    if x.get("retraso") and (x["prevision"] or cerrada):
        return "retraso"
    if cerrada:
        return "cerrada"
    return "normal"


def punto(color):
    return ('<span style="display:inline-block;width:17px;height:17px;border-radius:50%%;background:%s;'
            'margin:0 7px 0 0;vertical-align:-1px;border:2px solid #fff"></span>' % color)


def pistas_colores(x):
    """«● 5 verdes ● 3 azules ● 1 roja», solo si el desglose cuadra con el total oficial."""
    col = x.get("colores") or {}
    trozos = []
    for k, uno, varios, color in COLORES:
        n = col.get(k, 0) if isinstance(col, dict) else 0
        if n:
            trozos.append((punto(color) if TURQUESA else "") + "%d %s" % (n, uno if n == 1 else varios))
    sep = '<span style="margin-left:14px"></span>' if TURQUESA else " · "
    return sep.join(trozos)


def remontes_txt(x, sep=" · "):
    return sep.join("%d %s" % (n, nom) for n, nom in (x.get("remontes_tipos") or []))


def viento_txt(x):
    if x["viento_min"] and x["viento_max"] and x["viento_min"] != x["viento_max"]:
        return "%s–%s km/h" % (x["viento_min"], x["viento_max"]), "según la zona"
    return ("%s km/h" % x["viento"] if x["viento"] else "–"), "en Borreguiles"


def celdas(x):
    est = estado(x)
    prev = x["prevision"]
    temp = ("%s °C" % x["temp"]) if x["temp"] else "–"
    rango = "hoy de %s a %s °C" % (x["tmin"], x["tmax"]) if x["tmin"] and x["tmax"] else "en Borreguiles"
    v, vsub = viento_txt(x)
    tiempo = [("Temperatura", temp, rango), ("Viento", v, vsub),
              ("Cielo", cielo_corto(x), ("visibilidad " + x["visibilidad"].lower()) if x["visibilidad"] else ""),
              ("Índice UV", x["uv"] or "–", "zona de Borreguiles")]
    if est in ("no_abre", "cerrada"):
        zonas = ", ".join(x["zonas"][:2]) if 0 < len(x["zonas"]) <= 2 else "en la estación"
        return [("Nieve", "%s cm" % cm(x), e(x["calidad"])), ("Zona", "Borreguiles", "datos del tiempo")] + tiempo if False else \
               [("Nieve", "%s cm" % cm(x), e(x["calidad"]) + (" · " + e(zonas) if zonas else ""))] + tiempo[:3]
    return [("Pistas", x["pistas"], pistas_colores(x) or ("previstas" if prev else "abiertas")),
            ("Kilómetros", "%s km" % (x["km_num"] or "–"), "esquiables"),
            ("Desnivel", "%s m" % (x["desnivel"] or "–"), "de descenso"),
            ("Remontes", x["remontes"], e(remontes_txt(x)) or ("previstos" if prev else "abiertos"))] + tiempo


def rejilla(x):
    cs = celdas(x)
    h = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 40px">'
    for a, b, c in cs:
        t = 58 if len(b) <= 11 else cabe(b, 440, 58)
        h += ('<div style="padding:22px 0 20px;border-top:2px solid %s"><div class="cap" style="font-size:19px;color:%s">%s</div>'
              '<div style="font:800 %dpx/1.05 F;letter-spacing:-.02em;margin-top:8px;white-space:nowrap;height:61px;display:flex;align-items:flex-end">%s</div>'
              '<div style="font:500 24px/1.25 F;opacity:.92;margin-top:6px;white-space:nowrap">%s</div></div>'
              % ((TQ + "88") if TURQUESA else "#ffffff55", TQ if TURQUESA else "#9fd3d4", a, t, e(b), c))
    return h + '</div>'


def fuente(x):
    return e(x.get("fuente") or ("%s del parte oficial de Sierra Nevada · %s h"
                                 % ("Previsión" if x["prevision"] else "Datos", x["hora"])))


def aviso(x, maximo=2):
    av = (x.get("avisos") or [])[:maximo]
    h = ""
    if av:
        h += ('<div style="margin-top:22px;background:#74b4b5;color:#0d0d0a;border-radius:22px;padding:20px 26px;display:flex;gap:16px;align-items:baseline">'
              '<span class="cap" style="font-size:18px;white-space:nowrap">Aviso</span><span style="font:700 30px/1.3 F">%s</span></div>'
              % "<br>".join(e(a) for a in av))
    return h + '<div style="font:500 20px/1 F;opacity:.7;margin-top:26px">%s</div>' % fuente(x)


def fondo(k, pos="center"):
    return ('<div class="bg" style="background-image:url(fotos/%s.jpg);background-position:%s"></div>'
            '<div class="velo" style="background:%s"></div>' % (k, pos, velo()))


def arriba(hoy, izq=False):
    fecha = "%s %d de %s" % (DIAS[hoy.weekday()], hoy.day, MESES[hoy.month - 1])
    return ('<div class="abs%s" style="top:210px;left:%s;right:%s"><div class="pow">POW<i>.</i></div>'
            '<div class="cap" style="margin-top:26px"><span style="color:%s">Parte de nieve</span> · %s</div></div>'
            % ("" if izq else " c", "80px" if izq else "0", "80px" if izq else "0", TQ, fecha))


def pagina(cuerpo, cred=None):
    c = '<div class="cred">%s</div>' % CRED[cred] if cred in CRED else ""
    return '<!doctype html><meta charset="utf-8"><style>%s</style><body>%s%s</body>' % (CSS, cuerpo, c)


# ---------- A · Una frase ----------
def dis_a(x, hoy):
    l1, l2 = "Hoy, %s cm" % cm(x), "de nieve %s." % x["calidad"]
    t = min(112, cabe(l1, 920, 112), cabe(l2, 920, 112))
    return pagina(fondo("alc") + arriba(hoy, True) +
                  '<div class="abs" style="left:80px;right:80px;top:400px"><div style="font:800 %dpx/1 F;letter-spacing:-.04em;white-space:nowrap">'
                  '%s<br>de <span class="u">nieve %s.</span></div><div style="margin-top:64px">%s%s</div></div>'
                  % (t, e(l1), e(x["calidad"]), rejilla(x), aviso(x)), "alc")


# ---------- B · Tres cifras ----------
def dis_b(x, hoy):
    grande = x["esp_max"] or x["esp_min"]
    entre = ('<br><span style="font-size:24px;opacity:.9">de %s a %s cm</span>' % (x["esp_min"], x["esp_max"])
             if x["esp_min"] and x["esp_max"] and x["esp_min"] != x["esp_max"] else "")
    tres = ((grande, " cm", "de nieve <b>%s</b>%s" % (e(x["calidad"]), entre)),
            (x["pistas"], "", "pistas <b>%s</b>" % ("previstas" if x["prevision"] else "abiertas")),
            (x["temp"] or "–", "°", e(cielo_corto(x).lower())))
    cifras = ''.join('<div><div style="font:800 %dpx/.9 F;letter-spacing:-.05em;white-space:nowrap">%s<span style="font-size:44px;letter-spacing:0;color:%s">%s</span></div>'
                     '<div style="font:500 30px/1.2 F;margin-top:10px;height:66px">%s</div></div>'
                     % (190 if len(a) <= 2 else 140, e(a), TQ, b, c) for a, b, c in tres)
    return pagina(fondo("mdv") + arriba(hoy) +
                  '<div class="abs c" style="left:60px;right:60px;top:400px"><div style="display:grid;grid-template-columns:1.3fr 1fr 1fr;align-items:end">%s</div></div>'
                  '<div class="abs" style="left:80px;right:80px;top:740px">%s%s</div>' % (cifras, rejilla(x), aviso(x)), "mdv")


# ---------- C · Tres franjas ----------
def dis_c(x, hoy):
    vf = 'linear-gradient(90deg,#0b1b2bcc,#0b1b2b55)' if TONO == "1" else 'linear-gradient(90deg,#0b1b2b99,#0b1b2b26)'

    def franja(k, grande, html_grande, lineas, abajo=60):
        return ('<div style="position:relative;height:640px;background:url(fotos/%s.jpg) center/cover"><div style="position:absolute;inset:0;background:%s"></div>'
                '<div style="position:absolute;left:80px;right:80px;bottom:%dpx"><div style="width:90px;height:8px;background:#74b4b5;margin-bottom:22px"></div>'
                '<div style="font:800 %dpx/1 F;letter-spacing:-.04em;white-space:nowrap">%s</div><div style="font:500 34px/1.4 F;margin-top:14px">%s</div></div></div>'
                % (k, vf, abajo, cabe(grande, 920, 104), html_grande, "<br>".join(l for l in lineas if l)))
    zonas = (" en " + " y ".join(x["zonas"])) if 0 < len(x["zonas"]) <= 2 else ""
    prev = x["prevision"]
    rem = remontes_txt(x, ", ")
    temp = "%s °C" % x["temp"] + (", hoy de %s a %s °C" % (x["tmin"], x["tmax"]) if x["tmin"] and x["tmax"] else "")
    v = ("Viento de %s a %s km/h" % (x["viento_min"], x["viento_max"]) if x["viento_min"] and x["viento_max"] and x["viento_min"] != x["viento_max"]
         else ("Viento de %s km/h" % x["viento"] if x["viento"] else ""))
    if x["visibilidad"]:
        v += (" · " if v else "") + "visibilidad " + x["visibilidad"].lower()
    av = (x.get("avisos") or [])[:1]
    pill = ("<span style='background:#74b4b5;color:#0d0d0a;border-radius:10px;padding:2px 12px;font-weight:700'>Aviso: %s</span>"
            % e(av[0][:1].lower() + av[0][1:].rstrip(".")) if av else "")
    cuerpo = (franja("alc2", "Nieve %s." % x["calidad"], "Nieve <span style='color:%s'>%s.</span>" % (TQ if TURQUESA else LOGO_TQ, e(x["calidad"])),
                     ["%s cm%s" % (cm(x), e(zonas))]) +
              franja("vel", "%s pistas." % x["pistas"], "%s pistas." % e(x["pistas"]),
                     [pistas_colores(x) or ("previstas para hoy" if prev else "abiertas"),
                      "%s km · %s m de desnivel" % (x["km_num"] or "–", x["desnivel"] or "–"),
                      "%s remontes%s" % (x["remontes"], (": " + e(rem)) if rem else (" previstos" if prev else " abiertos"))]) +
              franja("pico", cielo_corto(x) + ".", e(cielo_corto(x)) + ".", [temp, v, pill], 130) +
              '<div class="abs" style="top:120px;left:80px;right:80px;display:flex;justify-content:space-between;align-items:baseline">'
              '<div class="pow" style="font-size:44px">POW<i>.</i></div><div class="cap" style="font-size:20px"><span style="color:%s">%s</span> · %d %s</div></div>'
              % (TQ, "Previsión" if prev else "Parte de nieve", hoy.day, MES3[hoy.month - 1]) +
              '<div class="cred" style="bottom:66px;opacity:.8">%s</div>' % fuente(x))
    return pagina(cuerpo, "alc2")


# ---------- D · ¿Se esquía hoy? (y los días raros) ----------
def dis_d(x, hoy):
    est = estado(x)
    motivo = x.get("motivo") or ""
    if est == "normal":
        grande, t = "Sí.", 250
        debajo = '<span style="color:%s">%s cm</span> de nieve %s' % (TQ, cm(x), e(x["calidad"]))
    elif est == "retraso":
        grande = "Desde las %s." % x["retraso"]
        t = cabe(grande, 920, 150)
        debajo = "Apertura retrasada" + ('<br><span style="font-weight:500">%s</span>' % e(motivo) if motivo else "")
    else:
        grande, t = "No.", 250
        debajo = (("Hoy la estación no abre" + ('<br><span style="font-weight:500">%s</span>' % e(motivo) if motivo else ""))
                  if est == "no_abre" else "Ahora la estación está cerrada")
    td = 46 if est == "normal" else 42
    return pagina(fondo("alc2", "60% center") + arriba(hoy, True) +
                  '<div class="abs" style="left:80px;right:80px;top:390px"><div style="font:600 54px/1.1 F">¿Se esquía hoy?</div>'
                  '<div style="font:900 %dpx/.9 F;letter-spacing:-.05em;white-space:nowrap;margin-top:%dpx"><span class="u" style="background-size:100%% 16px">%s</span></div>'
                  '<div style="font:700 %dpx/1.25 F;margin-top:34px">%s</div><div style="margin-top:50px">%s%s</div></div>'
                  % (t, 0 if t == 250 else 30, e(grande), td, debajo, rejilla(x), aviso(x)), "alc2")


DISENOS = {"A": dis_a, "B": dis_b, "C": dis_c, "D": dis_d}


def letra_de(x, hoy):
    """Uno distinto cada día; los días raros, siempre el D."""
    if estado(x) != "normal":
        return "D"
    return "ABCD"[hoy.toordinal() % 4]


def pieza(x, hoy, letra=None):
    letra = letra or os.environ.get("PARTE_DISENO") or letra_de(x, hoy)
    if estado(x) != "normal":
        letra = "D"
    return DISENOS[letra](x, hoy)


if __name__ == "__main__":
    import parte_nube as P
    if len(sys.argv) > 2 and sys.argv[1] == "muestra":
        dest = sys.argv[2]
        os.makedirs(dest, exist_ok=True)
        base = {"estado": "Abierta", "prevision": False, "hora": "09:00", "esp_min": "20", "esp_max": "40", "calidad": "polvo",
                "pistas": "9", "km": "6,5 km", "km_num": "6,5", "desnivel": "349", "remontes": "8",
                "remontes_tipos": [(1, "telecabina"), (4, "telesillas"), (3, "cintas")], "colores": {"V": 5, "A": 3, "R": 1, "N": 0},
                "zonas": ["Borreguiles"], "temp": "−5", "tmin": "−6", "tmax": "1", "viento": "15", "viento_min": "15",
                "viento_max": "35", "cielo": "Parcialmente nuboso", "visibilidad": "Total", "uv": "Bajo", "avisos": ["Aforo limitado."],
                "retraso": "", "motivo": "", "no_abre": False}
        hoy = datetime.date(2026, 12, 18)
        casos = [("A - Una frase", "A", base), ("B - Tres cifras", "B", base), ("C - Tres franjas", "C", base), ("D - Se esquia hoy", "D", base),
                 ("D - dia que abre tarde", "D", dict(base, retraso="10:30", motivo="por lluvia en todas las zonas", prevision=True, pistas="6", colores={}, remontes="5", remontes_tipos=[], calidad="húmeda", avisos=[])),
                 ("D - dia que no abre", "D", dict(base, no_abre=True, motivo="por condiciones meteorológicas adversas", pistas="0", remontes="0", calidad="húmeda", cielo="Cubierto", avisos=["Telesilla Parador abierto."])),
                 ("A - caso dificil", "A", dict(base, esp_min="100", esp_max="250", calidad="primavera", pistas="110", colores={}, km_num="105,3", temp="−12", cielo="Cubierto y nevando", viento_min="40", viento_max="110", avisos=["Zona Laguna cerrada por viento.", "Aforo limitado.", "Otro aviso."])),
                 ("B - caso dificil", "B", dict(base, esp_min="100", esp_max="250", calidad="primavera", pistas="110", colores={}, km_num="105,3", temp="−12", cielo="Parcialmente nuboso", prevision=True))]
        for nombre, letra, x in casos:
            P.pintar_jpg(pieza(x, hoy, letra), os.path.join(dest, nombre + ".jpg"))
            print(nombre)
