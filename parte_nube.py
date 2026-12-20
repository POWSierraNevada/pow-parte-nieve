#!/usr/bin/env python3
"""Historia diaria «Parte de nieve» de POW, en la nube (sin el Mac de Dulce).

17-dic-2026, Dulce: «si mi ordenador no está encendido no funciona… que la historia
se publique sola todos los días a las 9».

  parte_nube.py pintar            → lee el parte oficial y deja historias/AAAA-MM-DD.jpg
  parte_nube.py publicar <url>    → publica esa imagen como historia en Instagram
  parte_nube.py seguir            → si hoy abre tarde, espera a esa hora, vuelve a mirar y pinta la historia nueva
  parte_nube.py renovar           → renueva la llave de Instagram (dura 60 días) y la imprime

Es la misma plantilla que parte_nieve.py del Mac (estilo I, 1080 x 1920), congelada en
plantilla.html. Los datos salen de la API que usa la propia web de la estación.
La llave de Instagram va en la variable IG_TOKEN (secreto del repositorio), nunca en el código.
"""
import os, re, sys, json, time, datetime, subprocess, shutil, html as H
import urllib.request, urllib.parse, urllib.error

AQUI = os.path.dirname(os.path.abspath(__file__))
API = "https://umb.sierranevada.es/umbraco/api/parte/previsiones"
IG = "https://graph.instagram.com/"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
FONDO = ('<div class="foto" style="background-image:url(fondo.jpg);background-position:center 45%;"></div>'
         '<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(8,16,30,0.50) 0%,'
         'rgba(8,16,30,0.38) 45%,rgba(8,16,30,0.64) 100%)"></div><div class="grano"></div>')
LOGO = ('<img src="pow-11.png" style="position:absolute;left:459px;top:232px;width:180px;'
        'filter:drop-shadow(0 1px 8px rgba(0,0,0,.22))">')


def hoy_madrid():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    except Exception:
        return datetime.date.today()


# ---------- el parte ----------
def leer():
    req = urllib.request.Request(API, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def limpio(s):
    return " ".join(str(s or "").split())


def hora(s):
    """«9:29:04» → «09:29» (17-dic: el parte vino sin cero delante y salía «9:29: h»)."""
    h = limpio(s).split(":")
    return "%02d:%s" % (int(h[0]), h[1][:2]) if len(h) > 1 and h[0].isdigit() else limpio(s)[:5]


def grados(s):
    """«-5» → «−5», con el signo menos de verdad."""
    return limpio(s).replace("-", "\u2212")


def cielo(s):
    s = limpio(s)
    if "parcial" in s.lower():
        return "Parcialmente nuboso"
    return s[:1].upper() + s[1:].lower() if s else ""


def elegir(d, hoy):
    """El parte de hoy; si aún no está, la previsión de hoy. None si no hay nada de hoy."""
    partes = {p["Name"]: p["Parte"]["partenieve"] for p in d["Partes"]}
    fecha = hoy.strftime("%d/%m/%Y")
    for nombre in ("Hoy", "Previsión", "Prevision"):
        p = partes.get(nombre)
        if p and p["general"]["fecha"] == fecha:
            return p, nombre
    return None


ZONAS = [("veleta", "Veleta"), ("laguna", "Laguna"), ("borreguiles", "Borreguiles"),
         ("lomadilar", "Loma Dílar"), ("rio", "Río"), ("parador", "Parador")]


def num(s):
    """«230 m» → «230»; «4,3 Km» → «4,3»."""
    m = re.search(r"\d+(?:[.,]\d+)?", str(s or ""))
    return m.group(0).replace(".", ",") if m else ""


def uv(s):
    try:
        v = float(str(s).replace(",", "."))
    except ValueError:
        return ""
    return "Bajo" if v < 3 else "Moderado" if v < 6 else "Alto" if v < 8 else "Muy alto" if v < 11 else "Extremo"


def remontes_por_tipo(r):
    """Los remontes abiertos, contados por tipo (1 telecabina, 3 telesillas…)."""
    c = {"tc": 0, "ts": 0, "tq": 0, "alfombra": 0}
    for k, v in r.items():
        if isinstance(v, dict) and str(v.get("#text")) == "True":
            for t in c:
                if k.startswith(t):
                    c[t] += 1
                    break
    nombres = {"tc": ("telecabina", "telecabinas"), "ts": ("telesilla", "telesillas"),
               "tq": ("telesquí", "telesquís"), "alfombra": ("cinta", "cintas")}
    return [(n, nombres[t][0] if n == 1 else nombres[t][1]) for t, n in c.items() if n]


def pistas_por_color(pi):
    """Pistas abiertas por color: V verde, A azul, R roja, N negra."""
    c = {"V": 0, "A": 0, "R": 0, "N": 0}
    pg = (pi.get("paginas") or {}).get("pagina") or []
    for pag in (pg if isinstance(pg, list) else [pg]):
        zonas = pag.get("zona") or []
        for zona in (zonas if isinstance(zonas, list) else [zonas]):
            for v in zona.values():
                if isinstance(v, dict) and "@dificultad" in v:
                    tramos = [x for x in v.values() if isinstance(x, dict)]
                    if str(v.get("@estado")) == "True" or any(str(x.get("#text")) == "True" for x in tramos):
                        d = str(v["@dificultad"]).upper()[:1]
                        if d in c:
                            c[d] += 1
    return c


def avisos(texto):
    """Las frases cortas de las observaciones de la estación (máximo 4)."""
    t = limpio(texto)
    t = re.sub(r"\bTs\.\s*", "Telesilla ", t)
    t = re.sub(r"\bTc\.?\s+", "Telecabina ", t)
    t = re.sub(r"\bTq\.\s*", "Telesquí ", t)
    trozos = re.split(r"(?<=[.!])\s+|\n+|,\s+(?=[A-ZÁÉÍÓÚ])", t)
    # 18-dic: también «Remontes y pistas abiertos.» a secas: no avisa de nada, los números ya lo dicen
    fuera = ("prevision de apertura", "previsión de apertura", "remontes y pistas abiertos")
    salen = []
    for s in trozos:
        s = s.strip().rstrip(".").strip()
        if not s or len(s) > 60 or s.lower().startswith(fuera):
            continue
        salen.append(s[:1].upper() + s[1:] + ".")
    orden = lambda s: next((i for i, k in enumerate(("cerrad", "viento", "aforo", "acceso")) if k in s.lower()), 9)
    return sorted(salen, key=orden)[:3]


def retraso(texto):
    """19-dic: «Se retrasa la apertura de la estacion a las 10:30h debido a las condiciones meteorológicas
    adversas, (lluvia en todas las zonas).» → ("10:30", "por lluvia en todas las zonas").
    Esa frase es larga y avisos() la tiraba: la historia decía «previsión: 6 pistas» con la estación cerrada."""
    t = limpio(texto)
    m = re.search(r"retras\w*\s+(?:la\s+)?apertura[^.]*?a\s+las\s+(\d{1,2})\s*[:.,]?\s*(\d{2})?", t, re.I)
    if not m:
        return "", ""
    frase = t[m.start():].split(". ")[0]
    par = re.search(r"\(([^)]+)\)", frase)
    deb = re.search(r"debido a\s+(?:las\s+|los\s+|la\s+|el\s+)?([^.,(]+)", frase, re.I)
    motivo = ("por " + par.group(1).strip()) if par else (("por " + deb.group(1).strip()) if deb else "")
    return "%d:%s" % (int(m.group(1)), m.group(2) or "00"), motivo.rstrip(" .,")


NO_ABRE = re.compile(r"\b(no abrir[áa]|no abre|no se abrir[áa]|permanecer[áa] cerrad[ao]|"
                     r"cerrad[ao] (?:todo el d[ií]a|toda la jornada|durante toda la jornada))", re.I)


def motivo_de(texto):
    """«(lluvia en todas las zonas)» o «debido a …» → «por lluvia en todas las zonas»."""
    t = limpio(texto)
    par = re.search(r"\(([^)]+)\)", t)
    deb = re.search(r"debido a\s+(?:las\s+|los\s+|la\s+|el\s+)?([^.,(]+)", t, re.I)
    return (("por " + par.group(1).strip()) if par else (("por " + deb.group(1).strip()) if deb else "")).rstrip(" .,")


def datos(p, nombre):
    n, r, pi = p["nieve"], p["remontes"], p["pistas"]
    pags = p["meteorologia"]["paginas"]["pagina"]
    met = pags[0]
    prevision = nombre != "Hoy" or limpio(p.get("estadoestacion")).lower().startswith("prev")
    remontes = r.get("@totalremontesprevision") if prevision else r.get("@totalremontesabiertos")
    pistas = pi.get("@totalpistasprevision") if prevision else pi.get("@totalpistasabiertas")
    km = pi.get("@kilometrosesquiablesprevision") if prevision else pi.get("@kilometrosesquiables")
    vientos = [int(v) for v in (num(met.get("viento" + z)) for z in ("pradollano", "borreguiles", "veleta")) if v.isdigit()]
    colores = pistas_por_color(pi)
    tipos = remontes_por_tipo(r)
    return {
        "estado": limpio(p.get("estadoestacion")),
        "prevision": prevision,
        "hora": hora(p["general"]["hora"]),
        "esp_min": limpio(n.get("espesorminimo")), "esp_max": limpio(n.get("espesormaximo")),
        "calidad": limpio(n.get("calidadnieve")).lower(),
        "pistas": limpio(pistas), "km": limpio(km).replace("Km", "km"),
        "km_num": num(km), "desnivel": num(n.get("desnivel")),
        "remontes": limpio(remontes),
        # el desglose solo si cuadra con el total oficial (en las previsiones no siempre viene)
        "remontes_tipos": tipos if sum(a for a, _ in tipos) == int(num(remontes) or 0) else [],
        "colores": colores if sum(colores.values()) == int(num(pistas) or 0) else {},
        "zonas": [nom for k, nom in ZONAS if limpio(n.get("calidad" + k)).upper() not in ("", "CERRADA")],
        "temp": grados(met.get("temperaturaborreguiles")),
        "tmin": grados(met.get("mintemperaturaprevistaborreguiles")),
        "tmax": grados(met.get("maxtemperaturaprevistaborreguiles")),
        "viento": limpio(met.get("vientoborreguiles")),
        "viento_min": str(min(vientos)) if vientos else "", "viento_max": str(max(vientos)) if vientos else "",
        "cielo": cielo(met.get("estadocieloborreguiles")),
        "visibilidad": limpio(met.get("visibilidadborreguiles")).capitalize(),
        "uv": uv(limpio(n.get("indiceuv"))),
        "avisos": avisos(p["general"].get("textoprevisionapertura")),
        # apertura retrasada (estación cerrada hasta esa hora) y por qué
        "retraso": retraso(p["general"].get("textoprevisionapertura"))[0],
        "motivo": retraso(p["general"].get("textoprevisionapertura"))[1] or motivo_de(p["general"].get("textoprevisionapertura")),
        # 19-dic: «hoy no abre» (si el parte lo dice; si la estación lo anuncia antes en redes, se fuerza a mano)
        "no_abre": bool(NO_ABRE.search(limpio(p["general"].get("textoprevisionapertura")))),
    }


def comprobar(x):
    """Si al parte le falta lo principal, mejor no publicar nada que publicar una historia con huecos."""
    faltan = [k for k in ("hora", "pistas", "remontes", "temp") if x[k] == ""]
    if not (x["esp_min"] or x["esp_max"]):
        faltan.append("espesor")
    if faltan:
        raise SystemExit("Al parte oficial le faltan datos (%s). No se publica." % ", ".join(faltan))
    # Por la tarde, con la estación ya cerrada, el parte pasa a «previsión» con todo a cero
    # (visto el 16-dic a las 16:42: 0 pistas, « m» esquiables). Eso no se publica nunca.
    if x["prevision"] and (x["pistas"] in ("", "0") or x["remontes"] in ("", "0")):
        raise SystemExit("El parte viene como previsión y con pistas o remontes a cero. No se publica.")
    abierta = x["prevision"] or x["remontes"] not in ("", "0")
    if abierta and not any(c.isdigit() for c in x["km"]):
        raise SystemExit("El parte no trae los kilómetros esquiables. No se publica.")


# ---------- el dibujo (igual que parte_nieve.py del Mac) ----------
CSS_PARTE = """
.a-som{text-shadow:0 1px 3px rgba(0,0,0,.45),0 2px 22px rgba(0,0,0,.32)}
.pn-cap{font:700 21px/1.2 F,sans-serif;letter-spacing:.3em;text-transform:uppercase;opacity:.92}
.pn-big{font-weight:800;letter-spacing:-.035em;line-height:.9}
.pn-fila{display:grid;border-top:2px solid rgba(255,255,255,.6)}
.pn-c{padding:24px 0 0}
.pn-v{font:800 70px/1 F,sans-serif;letter-spacing:-.03em;margin-top:12px;white-space:nowrap}
.pn-v small{font-size:.42em;font-weight:700;letter-spacing:0;margin-left:4px}
.pn-d{font:500 25px/1.25 F,sans-serif;margin-top:8px;opacity:.95}
.pn-w{font:800 52px/1.05 F,sans-serif;letter-spacing:-.02em;margin-top:14px}
.pn-wl{font-size:42px}
.pn-punto{display:inline-block;width:22px;height:22px;border-radius:50%;margin:0 10px -2px 0;border:2px solid rgba(255,255,255,.9)}
.pn-color{display:inline-block;margin:0 18px;font:700 28px/1 F,sans-serif;white-space:nowrap}
.pn-cero{opacity:.45;font-weight:500}
.pn-caja{border:2.5px solid rgba(255,255,255,.95);background:rgba(10,22,36,.38);padding:26px 34px 22px;text-align:left}
.pn-caja li{list-style:none;font:600 29px/1.3 F,sans-serif;padding-left:30px;position:relative;margin-top:8px}
.pn-caja li:before{content:"";position:absolute;left:0;top:.42em;width:13px;height:13px;border-radius:50%;background:var(--turq)}
"""
COLORES = [("V", "verde", "verdes", "#3cae5c"), ("A", "azul", "azules", "#2f7fd8"),
           ("R", "roja", "rojas", "#e0413a"), ("N", "negra", "negras", "#111111")]


def lista_y(cosas):
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + " y " + cosas[-1]


def cm(x):
    if x["esp_min"] and x["esp_max"] and x["esp_min"] != x["esp_max"]:
        return "%s–%s" % (x["esp_min"], x["esp_max"])
    return x["esp_max"] or x["esp_min"]


def celda(etq, valor, detalle="", clase="pn-v"):
    return ('<div class="pn-c"><div class="pn-cap">%s</div><div class="%s">%s</div>%s</div>'
            % (etq, clase, valor, '<div class="pn-d">%s</div>' % detalle if detalle else ""))


def pieza(x, hoy, guia=False):
    fecha = "%s %d de %s" % (DIAS[hoy.weekday()], hoy.day, MESES[hoy.month - 1])
    # 19-dic: si el parte dice que hoy no abre, manda eso (con su motivo) sobre el «está cerrada» de siempre
    cerrada = x["remontes"] in ("", "0") and not x["prevision"] and not x.get("no_abre")
    # velo: 17-dic, 10:30, Dulce «ponle el velo menos fuerte» (antes 0.62 / 0.46 / 0.74)
    # más suave arriba y un poco más detrás de la letra pequeña de abajo, que va sobre nieve blanca
    c = FONDO.replace("rgba(8,16,30,0.50) 0%,rgba(8,16,30,0.38) 45%,rgba(8,16,30,0.64) 100%",
                      "rgba(8,16,30,0.40) 0%,rgba(8,16,30,0.22) 40%,rgba(8,16,30,0.36) 58%,"
                      "rgba(8,16,30,0.46) 86%,rgba(8,16,30,0.34) 100%")
    assert "0.22) 40%" in c
    # --- arriba: POW., fecha y el titular «Parte de nieve»
    c += LOGO.replace("left:459px;top:232px;width:180px", "left:475px;top:300px;width:130px")
    c += ('<div class="abs centro a-som" style="top:368px">'
          '<div class="pn-cap">%s%s</div>'
          '<div class="pn-big" style="font-size:120px;margin-top:20px">Parte de <span class="a-sub">nieve</span></div></div>'
          % ("Previsión · " if x["prevision"] and not (x.get("retraso") or x.get("no_abre")) else "", fecha))
    zonas = (" en " + lista_y(x["zonas"])) if 0 < len(x["zonas"]) <= 2 else ""
    no_abre = bool(x.get("no_abre")) and not cerrada
    retrasada = bool(x.get("retraso")) and not cerrada and not no_abre
    if no_abre:
        # 19-dic, 10:05, Dulce: «han dicho ya que hoy no abre». Lo grande es eso; luego nieve y tiempo, sin pistas ni remontes.
        c += ('<div class="abs centro a-som" style="top:548px">'
              '<div style="font:700 50px/1.2 F,sans-serif">Hoy la estación</div>'
              '<div class="pn-big" style="font-size:180px;margin-top:8px">no abre</div>'
              '<div style="font:600 40px/1.2 F,sans-serif;margin-top:22px">%s</div></div>'
              % H.escape(x.get("motivo") or ""))
    elif retrasada:
        # 19-dic: «Se retrasa la apertura… a las 10:30h… (lluvia en todas las zonas)». Lo grande es la hora
        # a la que abre; la nieve pasa a la fila de datos.
        c += ('<div class="abs centro a-som" style="top:548px">'
              '<div style="font:700 46px/1.2 F,sans-serif">Estación cerrada · abre a las</div>'
              '<div class="pn-big" style="font-size:186px;margin-top:10px">%s<span style="font-size:.36em;letter-spacing:0;margin-left:14px">h</span></div>'
              '<div style="font:600 40px/1.2 F,sans-serif;margin-top:16px">%s</div></div>'
              % (x["retraso"], H.escape(x.get("motivo") or "apertura retrasada")))
    else:
        # --- el dato grande: la nieve
        c += ('<div class="abs centro a-som" style="top:566px">'
              '<div class="pn-big" style="font-size:196px">%s<span style="font-size:.36em;letter-spacing:0;margin-left:14px">cm</span></div>'
              '<div style="font:600 44px/1.2 F,sans-serif;margin-top:14px">de nieve <b style="font-weight:800">%s</b>%s</div></div>'
              % (cm(x), H.escape(x["calidad"]), H.escape(zonas)))
    if cerrada:
        c += ('<div class="abs centro a-som" style="top:960px"><div class="pn-big" style="font-size:84px;line-height:1.1">'
              'Hoy la estación<br>está cerrada</div></div>')
    else:
        verbo = "previstos" if x["prevision"] else "abiertos"
        # --- fila de 4: pistas, km, desnivel, remontes
        if no_abre:
            pass
        elif retrasada:   # la nieve entra en la fila, en lugar del desnivel
            c += ('<div class="abs a-som" style="top:884px;left:80px;right:80px">'
                  '<div class="pn-fila" style="grid-template-columns:1.45fr .85fr 1.05fr .9fr;column-gap:26px">%s%s%s%s</div></div>'
                  % (celda("Nieve", "%s<small>cm</small>" % cm(x), H.escape(x["calidad"])),
                     celda("Pistas", x["pistas"], "previstas" if x["prevision"] else "abiertas"),
                     celda("Kilómetros", "%s<small>km</small>" % (x["km_num"] or "–"), "esquiables"),
                     celda("Remontes", x["remontes"], verbo)))
        else:
            c += ('<div class="abs a-som" style="top:884px;left:80px;right:80px">'
                  '<div class="pn-fila" style="grid-template-columns:1fr 1.15fr 1.15fr 1fr;column-gap:26px">%s%s%s%s</div></div>'
                  % (celda("Pistas", x["pistas"], "previstas" if x["prevision"] else "abiertas"),
                     celda("Kilómetros", "%s<small>km</small>" % (x["km_num"] or "–"), "esquiables"),
                     celda("Desnivel", "%s<small>m</small>" % (x["desnivel"] or "–"), "de bajada"),
                     celda("Remontes", x["remontes"], verbo)))
        # --- pistas por color y remontes por tipo
        lineas = ""
        # 17-dic, 10:25: todo más abajo («baja el texto un poco, está muy agrupado arriba»).
        # 17-dic, 10:20: Dulce tachó la línea de colores («Todas verdes, perfectas para tus primeras bajadas»): fuera.
        # x["colores"] se sigue calculando por si un día se quiere volver a poner.
        if x["remontes_tipos"] and not no_abre:
            lineas += ('<div class="pn-d" style="margin-top:16px;font-size:27px">%s</div>'
                       % lista_y(["%d %s" % (n, nom) for n, nom in x["remontes_tipos"]]))
        if lineas:
            c += '<div class="abs centro a-som" style="top:1080px;left:60px;right:60px">%s</div>' % lineas
        # --- el tiempo
        temp = "%s<small>°C</small>" % x["temp"] if x["temp"] else "–"
        rango_t = "hoy de %s a %s °C" % (x["tmin"], x["tmax"]) if x["tmin"] and x["tmax"] else "en Borreguiles"
        if x["viento_min"] and x["viento_max"] and x["viento_min"] != x["viento_max"]:
            viento = "%s–%s<small>km/h</small>" % (x["viento_min"], x["viento_max"])
        else:
            viento = "%s<small>km/h</small>" % (x["viento"] or "–")
        cielo_txt = x["cielo"].replace("Cubierto y nevando", "Nevando") or "–"
        extra = "<br>".join(H.escape(s) for s in (("visibilidad " + x["visibilidad"].lower()) if x["visibilidad"] else "",
                                                  ("índice UV " + x["uv"].lower()) if x["uv"] else "") if s)
        # 18-dic: «Parcialmente nuboso» ocupaba dos líneas grandes y lo de debajo se metía en la caja de avisos.
        # Si el cielo es largo: letra algo menor, columna más ancha y la fila sube un poco.
        largo = len(cielo_txt) > 10
        if no_abre:
            c += ('<div class="abs a-som" style="top:884px;left:80px;right:80px">'
                  '<div class="pn-fila" style="grid-template-columns:1.3fr 0.95fr 1.25fr;column-gap:28px">%s%s%s</div></div>'
                  % (celda("Nieve", "%s<small>cm</small>" % cm(x), H.escape(x["calidad"]) + H.escape(zonas)),
                     celda("Temperatura", temp, rango_t),
                     celda("Viento", viento, "según la zona")))
            c += ('<div class="abs a-som" style="top:1120px;left:80px;right:80px"><div class="pn-fila" style="grid-template-columns:1fr">%s</div></div>'
                  % celda("Cielo", H.escape(cielo_txt), H.escape(", ".join(s for s in (("visibilidad " + x["visibilidad"].lower()) if x["visibilidad"] else "",
                                                                                      ("índice UV " + x["uv"].lower()) if x["uv"] else "") if s)), "pn-w"))
        else:
          c += ('<div class="abs a-som" style="top:%dpx;left:80px;right:80px">'
              '<div class="pn-fila" style="grid-template-columns:0.95fr 1.2fr 1.35fr;column-gap:28px">%s%s%s</div></div>'
              % (1176 if largo else 1200,
                 celda("Temperatura", temp, rango_t),
                 celda("Viento", viento, "según la zona"),
                 celda("Cielo", H.escape(cielo_txt), extra, "pn-w pn-wl" if largo else "pn-w")))
        # --- avisos de la estación
        if x["avisos"]:
            c += ('<div class="abs a-som" style="top:1422px;left:80px;right:80px"><div class="pn-caja">'
                  '<div class="pn-cap" style="font-size:20px">Avisos de la estación</div><ul>%s</ul></div></div>'
                  % "".join("<li>%s</li>" % H.escape(a) for a in x["avisos"]))
    c += ('<div class="abs centro a-som" style="top:1640px"><div class="pn-d" style="font-size:21px;opacity:1">'
          '%s</div></div>' % H.escape(x.get("fuente") or "Datos del parte oficial de Sierra Nevada · %s h" % x["hora"]))
    if guia:
        c += ('<div class="zona" style="left:220px;top:1700px;width:640px;height:110px">Pegatina de enlace «Reserva tu clase»</div>'
              '<div class="segura" style="top:0;height:250px">Zona que tapa Instagram</div>'
              '<div class="segura" style="bottom:0;height:250px">Zona de la caja de respuesta</div>')
    h = open(os.path.join(AQUI, "plantilla.html"), encoding="utf-8").read()
    h = h.replace("</style>", CSS_PARTE + "</style>", 1).replace("@@CUERPO@@", c)
    return h.replace("<body ", '<body class="guia" ', 1) if guia else h


def chrome():
    for c in (os.environ.get("CHROME"), "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if c and (os.path.exists(c) or shutil.which(c)):
            return c
    raise SystemExit("No encuentro Chrome para pintar la historia.")


def pintar_jpg(html_txt, salida):
    from PIL import Image
    ruta = os.path.join(AQUI, "_parte_tmp.html")
    open(ruta, "w", encoding="utf-8").write(html_txt)
    png = salida[:-4] + ".png"
    subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=1080,1920", "--allow-file-access-from-files",
                    "--virtual-time-budget=2500", "--screenshot=" + png, "file://" + ruta],
                   check=True, capture_output=True, timeout=180)
    im = Image.open(png).convert("RGB")
    assert im.size == (1080, 1920), im.size
    im.save(salida, quality=92, subsampling=0)
    os.remove(png); os.remove(ruta)


def pintar():
    hoy = hoy_madrid()
    esperas = int(os.environ.get("ESPERAS", "6"))      # si el parte de hoy aún no ha salido: 6 intentos, uno cada 5 minutos
    for i in range(esperas):
        e = elegir(leer(), hoy)
        if e:
            break
        if i < esperas - 1:
            time.sleep(300)
    else:
        raise SystemExit("El parte oficial no trae datos de hoy (%s). No se publica." % hoy.strftime("%d/%m/%Y"))
    x = datos(*e)
    os.makedirs(os.path.join(AQUI, "historias"), exist_ok=True)
    # lo que decía el parte oficial a esa hora, guardado tal cual por si hay que mirar qué pasó
    json.dump(e[0], open(os.path.join(AQUI, "historias", hoy.isoformat() + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    comprobar(x)
    salida = os.path.join(AQUI, "historias", hoy.isoformat() + ".jpg")
    # 19-dic: los cuatro diseños que le gustan a Dulce (disenos.py), uno distinto cada día.
    # pieza() de arriba es el diseño del 17-dic, que ya no quiere; se queda por si hay que volver.
    import disenos
    letra = disenos.letra_de(x, hoy)
    pintar_jpg(disenos.pieza(x, hoy, letra), salida)
    # ficha para quien publica: solo existe si la imagen de hoy está pintada y los datos han pasado comprobar()
    json.dump({"fecha": hoy.isoformat(), "diseno": letra, "estado": disenos.estado(x), "hora_parte": x["hora"],
               "retraso": x.get("retraso") or "", "vuelta": 1,
               "prevision": x["prevision"], "nieve_cm": disenos.cm(x), "pistas": x["pistas"], "remontes": x["remontes"]},
              open(os.path.join(AQUI, "historias", hoy.isoformat() + ".lista.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps(x, ensure_ascii=False))
    print(salida)


# ---------- los días que abre tarde ----------
def ahora_madrid():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None)
    except Exception:
        return datetime.datetime.now()


def seguir():
    """20-dic, Dulce: «todos los días que haya retraso de apertura hay que volver a mirar el parte unos minutos
    después para ver si ha abierto o no y actualizar el parte y publicarlo».
    Si la historia de hoy decía «abre a las HH:MM», espera hasta 5 minutos después de esa hora y vuelve a leer
    el parte. Si ha cambiado (ya abierta, no abre, o abre a otra hora) pinta historias/FECHA-2.jpg (-3, -4) y
    escribe su nombre: quien llama la publica. Si no hay nada nuevo que contar, no escribe nada."""
    import disenos
    log = lambda m: sys.stderr.write(m + "\n")
    hoy = hoy_madrid()
    ruta = os.path.join(AQUI, "historias", hoy.isoformat() + ".lista.json")
    if not os.path.exists(ruta):
        return
    ficha = json.load(open(ruta, encoding="utf-8"))
    if ficha.get("estado") != "retraso" or not ficha.get("retraso") or ficha.get("vuelta", 1) >= 4:
        return
    h, m = (int(t) for t in ficha["retraso"].split(":"))
    objetivo = datetime.datetime.combine(hoy, datetime.time(h % 24, m)) + datetime.timedelta(minutes=5)
    falta = (objetivo - ahora_madrid()).total_seconds()
    if falta > 4 * 3600:
        return log("Abre dentro de más de cuatro horas: no se espera.")
    if falta > 0 and not os.environ.get("SIN_ESPERA"):
        log("Abre a las %s: espero %d minutos y vuelvo a mirar." % (ficha["retraso"], falta // 60))
        time.sleep(falta)
    x = None
    for intento in range(int(os.environ.get("VUELTAS", "7"))):      # hasta una hora más, de 10 en 10 minutos
        if intento:
            time.sleep(600)
        try:
            el = elegir(leer(), hoy)
        except Exception as err:
            log("No he podido leer el parte (%s)." % err)
            continue
        if not el:
            continue
        x = datos(*el)
        if not (disenos.estado(x) == "retraso" and x["retraso"] == ficha["retraso"]):
            break
        log("El parte de las %s sigue diciendo que abre a las %s." % (x["hora"], x["retraso"]))
        x = None
    if x is None:
        return log("El parte no ha cambiado: no se publica nada más.")
    try:
        comprobar(x)
    except SystemExit as err:
        return log(str(err))
    vuelta = ficha.get("vuelta", 1) + 1
    nombre = "%s-%d.jpg" % (hoy.isoformat(), vuelta)
    pintar_jpg(disenos.pieza(x, hoy, "D"), os.path.join(AQUI, "historias", nombre))
    ficha.update({"estado": disenos.estado(x), "retraso": x.get("retraso") or "", "vuelta": vuelta, "hora_parte": x["hora"],
                  "prevision": x["prevision"], "pistas": x["pistas"], "remontes": x["remontes"], "imagen": nombre})
    json.dump(ficha, open(ruta, "w", encoding="utf-8"), ensure_ascii=False)
    log("Nuevo: %s (parte de las %s)." % (ficha["estado"], x["hora"]))
    print(nombre)


# ---------- Instagram ----------
def ig(ruta, metodo="GET", **campos):
    campos["access_token"] = os.environ["IG_TOKEN"]
    q = urllib.parse.urlencode(campos)
    if metodo == "GET":
        req = urllib.request.Request(IG + ruta + "?" + q)
    else:
        req = urllib.request.Request(IG + ruta, data=q.encode(), method="POST")
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        raise SystemExit("Instagram ha dicho que no (%s): %s" % (e.code, e.read().decode("utf-8", "replace")[:600]))


def publicar(url):
    r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30)   # Instagram la baja de esta dirección
    assert r.status == 200, "la imagen no está a la vista en %s" % url
    caja = ig("me/media", "POST", image_url=url, media_type="STORIES")["id"]
    for _ in range(20):
        estado = ig(caja, fields="status_code").get("status_code")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            raise SystemExit("Instagram no ha podido preparar la imagen (%s)." % estado)
        time.sleep(5)
    hecho = ig("me/media_publish", "POST", creation_id=caja)
    print("Historia publicada · id %s" % hecho.get("id"))


def renovar():
    r = ig("refresh_access_token", grant_type="ig_refresh_token")
    sys.stderr.write("Llave renovada: vale %d días más.\n" % (int(r.get("expires_in", 0)) // 86400))
    print(r["access_token"])


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "pintar"
    if modo == "pintar":
        pintar()
    elif modo == "publicar":
        publicar(sys.argv[2])
    elif modo == "seguir":
        seguir()
    elif modo == "renovar":
        renovar()
    else:
        raise SystemExit(__doc__)
