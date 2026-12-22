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
    d = json.load(urllib.request.urlopen(req, timeout=30))
    # 22-dic, Dulce: «el parte de hoy ha salido con una doble S porque Cetursa lo ha escrito mal… que se corrijan
    # esas erratas antes de postear» (salió «lass condiciones»). Se corrige aquí, al leer, para que valga en todo.
    for parte in d.get("Partes") or []:
        try:
            g = parte["Parte"]["partenieve"]["general"]
        except (KeyError, TypeError):
            continue
        t = g.get("textoprevisionapertura")
        if isinstance(t, str) and sin_erratas(t) != t:
            g["textoprevisionapertura_cetursa"] = t          # lo que escribió Cetursa, tal cual, por si hay que mirarlo
            g["textoprevisionapertura"] = sin_erratas(t, avisar=True)
    return d


# Letras que en español nunca van dobles (sí pueden: ll, rr, cc, nn y las vocales). Solo se toca eso: las palabras
# siguen siendo las de Cetursa. No se tocan los nombres propios (mayúscula en mitad de la frase), las siglas ni
# las palabras de otros idiomas de la lista.
_DOBLE = re.compile(r"([bdfghjkmpqstvwxyz])\1+", re.I)
_NO_TOCAR = ("tss", "cross", "express", "expres", "pass", "jazz", "pizz", "mozzarella", "buffet", "app", "hobby",
             "shopping", "access", "fitness", "wellness", "business", "massage", "staff", "coffee", "office", "off",
             "shuttle", "puzzle", "dossier", "gamma", "session", "happy", "boss", "miss", "hockey", "kiss", "glass",
             "class", "press", "bull", "summit", "summer", "picassent", "booking", "rossignol", "odyssey", "issue")


# 22-dic, Dulce: «tildes que faltan corrige también». Solo palabras de esta lista (y las terminaciones de abajo), que
# sin tilde no existen en español o en un parte no pueden ser otra cosa. Las dudosas (esta, aun, limite, cerrara…) no se tocan.
_TILDES = {w.translate(str.maketrans("áéíóú", "aeiou")): w for w in (
    "día días estación previsión esquí telesquí telesquís público públicos pública además también según después más "
    "máximo máxima máximos máximas mínimo mínima mínimos mínimas número números kilómetro kilómetros centímetro "
    "centímetros línea líneas área áreas próximo próxima próximos próximas último última últimos últimas únicamente "
    "sábado sábados miércoles razón rápido rápida técnico técnica técnicos técnicas mecánico mecánica mecánicos "
    "mecánicas eléctrico eléctrica eléctricos eléctricas avería averías energía vía vías vehículo vehículos autobús "
    "teléfono código núcleo allí aquí ningún algún jardín trampolín panorámica olímpica águila "
    "podrá podrán abrirá abrirán permanecerá permanecerán estará estarán será serán habrá habrán tendrá tendrán "
    "retrasará retrasarán mantendrá mantendrán realizará realizarán informará comunicará "
    "ráfaga ráfagas débil débiles difícil difíciles fácil fáciles móvil móviles útil hábil hábiles "
    "práctica prácticas tráfico tránsito acústica crítico crítica máquina máquinas pisapistas "
    "Dílar Río Mulhacén Zahareña").split()}
_FINALES = ((r"([csx])ion$", r"\1ión"), (r"logia(s?)$", r"logía\1"), (r"logic([oa]s?)$", r"lógic\1"),
            (r"isim([oa]s?)$", r"ísim\1"), (r"grafic([oa]s?)$", r"gráfic\1"))


def _con_tilde(w):
    b = w.lower()
    bien = _TILDES.get(b) or _TILDES.get(b.capitalize())
    if not bien:
        for patron, cambio in _FINALES:
            if re.search(patron, b):
                bien = re.sub(patron, cambio, b)
                break
    if not bien or bien.lower() == b:
        return w
    if bien[:1].isupper() and not w[:1].isupper():      # «rio», «dilar» en minúscula: no es el nombre propio
        return w
    return bien.upper() if w.isupper() and len(w) > 1 else (bien[:1].upper() + bien[1:] if w[:1].isupper() else bien)


# 22-dic, Dulce: «faltas de ortografía también hay que corregirlas». Con un diccionario de español (carpeta ortografia/):
# si una palabra no existe y hay UNA sola palabra correcta a una letra de distancia, se cambia; si hay varias posibles
# o ninguna, se deja como la escribió Cetursa. Los nombres propios, las siglas y las palabras de _JERGA no se tocan.
_JERGA = set("""innivada innivadas innivado innivados innivación innivar forfait forfaits telesquí telesquís snowpark
    snowparks pisapistas online pradollano skipass freestyle freeride snowboard snowboards boardercross skicross
    halfpipe funpark afterski carving slalom eslalon gigante supergigante trineo trineos mirlo sulayr borreguiles
    telecabina telecabinas telesilla telesillas remonte remontes parking wifi web app apps email telemix raquetas
    esquiable esquiables esquiador esquiadores snow ski esquí montebajo cauchiles monachil dílar zayas dauro veleta
    alhambra stadium jara laguna parador cetursa mulhacén zahareña hoya mora km cm ha tc ts tq alf""".split())
_LETRAS = "abcdefghijklmnopqrstuvwxyzáéíóúüñ"
_PARES = [("b", "v"), ("g", "j"), ("c", "s"), ("c", "z"), ("s", "z"), ("y", "i"), ("ll", "y"), ("m", "n"), ("x", "s"),
          ("r", "rr"), ("c", "k"), ("qu", "k"), ("c", "cc"), ("gu", "g"), ("gü", "gu"), ("h", ""), ("hi", "y"),
          ("a", "á"), ("e", "é"), ("i", "í"), ("o", "ó"), ("u", "ú")]
_dic, _ya = None, {}


def _diccionario():
    global _dic
    if _dic is None:
        carpeta = os.path.join(AQUI, "ortografia")
        if carpeta not in sys.path:
            sys.path.insert(0, carpeta)
        from spylls.hunspell import Dictionary
        _dic = Dictionary.from_files(os.path.join(carpeta, "es_ES"))
    return _dic


def _existe(w):
    return w in _JERGA or _diccionario().lookup(w)


def _ortografia(w, principio=False):
    """La palabra bien escrita, o la misma si existe, si no se sabe cuál es o si algo falla."""
    if len(w) < 4 or w in _ya:
        return _ya.get(w, w)
    try:
        b = w.lower()
        if _existe(b) or _existe(w) or (principio and _existe(b.capitalize())):
            bien = b
        else:
            # 1.º las faltas de ortografía de verdad (b/v, g/j, h, c/s/z, y/ll, tildes…): una, y si no, dos a la vez
            def cambios(pal):
                salen = set()
                for x, y in _PARES + [(q, p) for p, q in _PARES]:
                    for k in range(len(pal) + 1):
                        if pal.startswith(x, k):
                            salen.add(pal[:k] + y + pal[k + len(x):])
                salen.discard(pal)
                return salen
            una = cambios(b)
            orto = sorted(c for c in una if _existe(c))
            if not orto:
                orto = sorted(c for c in set().union(*[cambios(u) for u in una]) if c != b and _existe(c))
            otras = []
            # 2.º una letra de más, de menos, cambiada o bailada (solo en palabras de 6 letras o más, y nunca la primera)
            if not orto and len(b) >= 6:
                otras = set()
                for k in range(1, len(b) + 1):
                    otras.update(b[:k] + l + b[k:] for l in _LETRAS)
                    if k < len(b):
                        otras.add(b[:k] + b[k + 1:])
                        otras.update(b[:k] + l + b[k + 1:] for l in _LETRAS)
                    if k < len(b) - 1:
                        otras.add(b[:k] + b[k + 1] + b[k] + b[k + 2:])
                otras = sorted(c for c in otras if c != b and _existe(c))
            posibles = orto or otras
            jerga = [c for c in posibles if c in _JERGA]
            bien = posibles[0] if len(posibles) == 1 else (jerga[0] if len(jerga) == 1 else b)
            if bien == b:
                sys.stderr.write("Palabra que no conozco y dejo como está: «%s»%s\n"
                                 % (w, (" (podría ser: %s)" % ", ".join(posibles[:5])) if posibles else ""))
        sale = w if bien == b else (bien.upper() if w.isupper() else (bien[:1].upper() + bien[1:] if w[:1].isupper() else bien))
    except Exception as err:
        sys.stderr.write("Ortografía sin comprobar (%s).\n" % err)
        sale = w
    _ya[w] = sale
    return sale


def sin_erratas(texto, avisar=False):
    """«lass condiciones» → «las condiciones»; «la estacion» → «la estación». Solo quita letras repetidas que no
    existen en español y pone las tildes que faltan en palabras de la lista: las palabras siguen siendo las de Cetursa."""
    def palabra(m):
        w, i = m.group(0), m.start()
        trozo = ((texto[:i].split() or [""])[-1] if texto[:i][-1:].strip() else "") + w
        trozo += (texto[m.end():].split() or [""])[0] if texto[m.end():][:1].strip() else ""
        if re.search(r"[/@]|www\.|\.(es|com|org|net)\b", trozo, re.I):   # direcciones de web y de correo
            return w
        bien = w
        antes = texto[:i].rstrip(" \t\"'«(¡¿")
        principio = not antes or antes[-1] in ".!?\n:;"
        if (_DOBLE.search(w) and not any(k in w.lower() for k in _NO_TOCAR)
                and not (w.isupper() and len(w) <= 4 and not texto.isupper())              # siglas
                and not (w[:1].isupper() and not w.isupper() and not principio)):          # nombre propio
            bien = _DOBLE.sub(lambda r: r.group(1), w)
        bien = _con_tilde(bien)
        if not (w[:1].isupper() and not w.isupper() and not principio) and not (w.isupper() and len(w) <= 4 and not texto.isupper()):
            bien = _ortografia(bien, principio)
        if avisar and bien != w:
            sys.stderr.write("Errata de Cetursa corregida: «%s» → «%s»\n" % (w, bien))
        return bien
    return re.sub(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", palabra, texto)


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
    """El parte de HOY; si aún no está, la previsión de HOY. None si Cetursa todavía no ha publicado el de hoy.
    20-dic, Dulce: «mucha atención a que sea del día actual y no se puede publicar utilizando los datos del día anterior».
    Dos comprobaciones: la fecha del parte es la de hoy, y su hora es de hoy (entre las 5:00 y ahora mismo): así no
    cuela ni el parte de ayer ni una previsión para hoy escrita ayer por la tarde.
    21-dic, Dulce: «no puedes utilizar un parte de Cetursa que haya sido publicado antes de las 9 am»: el de primera
    hora (8:08) es todavía una previsión y salió con «previstas». Solo valen los partes con hora de las 9:00 en adelante.
    22-dic, Dulce: «a partir de las 8:55 am cada día en vez de las 9 am» (el del 22-dic salió a las 8:55:44 y no valía).
    22-dic, más tarde: «pon desde las 8.53 am»."""
    partes = {p["Name"]: p["Parte"]["partenieve"] for p in d["Partes"]}
    fecha = hoy.strftime("%d/%m/%Y")
    ahora = ahora_madrid()
    for nombre in ("Hoy", "Previsión", "Prevision"):
        p = partes.get(nombre)
        if not p or limpio(p["general"].get("fecha")) != fecha:
            continue
        h = hora(p["general"].get("hora"))
        if hoy == ahora.date() and not ("08:53" <= h <= (ahora + datetime.timedelta(minutes=5)).strftime("%H:%M")):
            continue
        return p, nombre
    return None


def ahora_madrid():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None)
    except Exception:
        return datetime.datetime.now()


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
    # 22-dic: «Tss. Alhambra, Veleta y Emile Allais cerrados por acumulación de hielo.» salía roto («… Alhambra.» suelto):
    # «Tss.» son varios telesillas, y las comas de esa lista de nombres no separan avisos
    t = re.sub(r"\bTss\.\s*([^.]*)", lambda m: "Telesillas " + m.group(1).replace(", ", "\x01"), t)
    t = re.sub(r"\bTs\.\s*", "Telesilla ", t)
    t = re.sub(r"\bTc\.?\s+", "Telecabina ", t)
    t = re.sub(r"\bTq\.\s*", "Telesquí ", t)
    trozos = re.split(r"(?<=[.!])\s+|(?<=[a-záéíóú][.!])(?=[A-ZÁÉÍÓÚ])|\n+", t)   # 22-dic: ya no se corta por las comas: salía «En caso de apertura, telesillas Emile Allais.» a medias
    # 18-dic: también «Remontes y pistas abiertos.» a secas: no avisa de nada, los números ya lo dicen
    fuera = ("prevision de apertura", "previsión de apertura", "remontes y pistas abiertos")
    salen = []
    for s in trozos:
        s = s.replace("\x01", ", ").strip().rstrip(".").strip()
        if not s or len(s) > 80 or s.lower().startswith(fuera):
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
    faltan = [k for k in (("hora", "temp") if estado(x) == "cerrada" else ("hora", "pistas", "remontes", "temp")) if x[k] == ""]
    if not (x["esp_min"] or x["esp_max"]):
        faltan.append("espesor")
    if faltan:
        raise SystemExit("Al parte oficial le faltan datos (%s). No se publica." % ", ".join(faltan))
    # Por la tarde, con la estación ya cerrada, el parte pasa a «previsión» con todo a cero
    # (visto el 16-dic a las 16:42: 0 pistas, « m» esquiables). Eso no se publica nunca.
    if estado(x) != "cerrada" and x["prevision"] and (x["pistas"] in ("", "0") or x["remontes"] in ("", "0")):
        raise SystemExit("El parte viene como previsión y con pistas o remontes a cero. No se publica.")
    abierta = x["prevision"] or x["remontes"] not in ("", "0")
    if abierta and not any(c.isdigit() for c in x["km"]):
        raise SystemExit("El parte no trae los kilómetros esquiables. No se publica.")


# ---------- el dibujo: SOLO el modelo aprobado el 20-dic-2026 (pintar.py; abierta / retraso / cerrada) ----------
# 20-dic, Dulce: «SOLO utilices los tres que he aprobado»; «los modelos antiguos… no se utiliza nada de eso».
# Los diseños anteriores están en descartado/modelos-antiguos-20dic y en RECUERDOS; aquí no se pinta con ellos.
def estado(x):
    """abierta · retraso · cerrada (los tres casos del modelo aprobado)."""
    sin_remontes = x["remontes"] in ("", "0") and not x["prevision"]
    if x.get("no_abre") or limpio(x.get("estado")).lower().startswith("cerrad"):
        return "cerrada"
    if x.get("retraso") and (x["prevision"] or sin_remontes):
        return "retraso"
    return "cerrada" if sin_remontes else "abierta"


def pintar_aprobado(hoy, salida):
    """Lanza pintar.py con la foto que toca (rotan 4, una por día) y deja la imagen en «salida»."""
    import glob
    os.makedirs(os.path.join(AQUI, "salida"), exist_ok=True)
    for f in glob.glob(os.path.join(AQUI, "salida", "*")):
        os.remove(f)
    foto = os.environ.get("FOTO") or str(hoy.toordinal() % 4 + 1)
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(AQUI, "pintar.py")], env=dict(os.environ, FOTO=foto),
                       capture_output=True, text=True, timeout=400)
    hechas = glob.glob(os.path.join(AQUI, "salida", hoy.isoformat() + "*.jpg"))
    if r.returncode or not hechas:
        raise SystemExit("No se ha podido pintar el parte: " + (r.stdout + r.stderr).strip()[-400:])
    shutil.move(hechas[0], salida)
    return foto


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
    # 20-dic, Dulce: «si no lo ha publicado, sigue mirando cada minuto hasta que Cetursa publique el parte de ese día».
    tope = datetime.datetime.combine(hoy, datetime.time(*[int(t) for t in os.environ.get("TOPE", "14:20").split(":")]))
    e = None
    while True:
        try:
            e = elegir(leer(), hoy)
        except Exception as err:
            sys.stderr.write("No he podido leer el parte (%s).\n" % err)
        if e or os.environ.get("UNA_VEZ") or ahora_madrid() >= tope:
            break
        time.sleep(60)
    if not e:
        raise SystemExit("Cetursa no ha publicado todavía el parte de hoy (%s). No se publica nada." % hoy.strftime("%d/%m/%Y"))
    x = datos(*e)
    os.makedirs(os.path.join(AQUI, "historias"), exist_ok=True)
    # lo que decía el parte oficial a esa hora, guardado tal cual por si hay que mirar qué pasó
    json.dump(e[0], open(os.path.join(AQUI, "historias", hoy.isoformat() + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    comprobar(x)
    salida = os.path.join(AQUI, "historias", hoy.isoformat() + ".jpg")
    foto = pintar_aprobado(hoy, salida)
    # ficha para quien publica: solo existe si la imagen de hoy está pintada y los datos han pasado comprobar()
    json.dump({"fecha": hoy.isoformat(), "foto": foto, "estado": estado(x), "hora_parte": x["hora"],
               "retraso": x.get("retraso") or "", "vuelta": 1, "imagen": hoy.isoformat() + ".jpg",
               "prevision": x["prevision"], "pistas": x["pistas"], "remontes": x["remontes"]},
              open(os.path.join(AQUI, "historias", hoy.isoformat() + ".lista.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps(x, ensure_ascii=False))
    print(salida)


# ---------- los días que abre tarde ----------
def seguir():
    """20-dic, Dulce: «todos los días que haya retraso de apertura hay que volver a mirar el parte unos minutos
    después para ver si ha abierto o no y actualizar el parte y publicarlo».
    Si la historia de hoy decía «abre a las HH:MM», vuelve a leer el parte cada 5 minutos (22-dic), y cada minuto
    desde esa hora. Si ha cambiado (ya abierta, no abre, o abre a otra hora) pinta historias/FECHA-2.jpg (-3, -4) y
    escribe su nombre: quien llama la publica. Si no hay nada nuevo que contar, no escribe nada."""
    log = lambda m: sys.stderr.write(m + "\n")
    hoy = hoy_madrid()
    ruta = os.path.join(AQUI, "historias", hoy.isoformat() + ".lista.json")
    if not os.path.exists(ruta):
        return
    ficha = json.load(open(ruta, encoding="utf-8"))
    if ficha.get("estado") != "retraso" or not ficha.get("retraso") or ficha.get("vuelta", 1) >= 9:
        return
    h, m = (int(t) for t in ficha["retraso"].split(":"))
    # 20-dic, Dulce: «comprobando cada minuto a partir de la hora que han dicho… hasta que ponga si abren,
    # si cierran definitivamente ese día o si vuelven a retrasar; y si vuelven a retrasar, lo mismo».
    # 22-dic, Dulce: «cuando hay retraso de apertura tiene que seguir mirándose cada 5 minutos hasta que digan si
    # abren o cierran» (ese día Cetursa confirmó el cierre a las 9:51, con la apertura anunciada para las 10:30, y
    # el programa estaba dormido hasta las 10:30). Ya no se espera a la hora anunciada: se mira desde el principio,
    # cada 5 minutos, y cada minuto desde la hora anunciada (lo del 20-dic).
    objetivo = datetime.datetime.combine(hoy, datetime.time(h % 24, m))
    tope = datetime.datetime.combine(hoy, datetime.time(*[int(t) for t in os.environ.get("TOPE", "14:20").split(":")]))
    log("Abre a las %s: miro el parte cada 5 minutos, y cada minuto desde esa hora." % ficha["retraso"])
    x, visto = None, ""
    while True:                                        # hasta que el parte diga otra cosa
        try:
            el = elegir(leer(), hoy)
            cand = datos(*el) if el else None
        except Exception as err:
            cand = None
            log("No he podido leer el parte (%s)." % err)
        if cand and not (estado(cand) == "retraso" and cand["retraso"] == ficha["retraso"]):
            x = cand
            break
        if cand and cand["hora"] != visto:
            visto = cand["hora"]
            log("El parte de las %s sigue diciendo que abre a las %s." % (cand["hora"], cand["retraso"]))
        if os.environ.get("UNA_VEZ") or ahora_madrid() >= tope:
            break
        time.sleep(300 if ahora_madrid() < objetivo - datetime.timedelta(minutes=5) else 60)
    if x is None:
        return log("El parte no ha cambiado (he mirado hasta las %s): no se publica nada más." % ahora_madrid().strftime("%H:%M"))
    try:
        comprobar(x)
    except SystemExit as err:
        return log(str(err))
    vuelta = ficha.get("vuelta", 1) + 1
    nombre = "%s-%d.jpg" % (hoy.isoformat(), vuelta)
    pintar_aprobado(hoy, os.path.join(AQUI, "historias", nombre))
    ficha.update({"estado": estado(x), "retraso": x.get("retraso") or "", "vuelta": vuelta, "hora_parte": x["hora"],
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
