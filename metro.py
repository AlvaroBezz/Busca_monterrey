import heapq
import math
import networkx as nx

# Datos de la red (Excel del grupo: Metrorrey_tiempos_entre_estaciones.xlsx)
# (id, nombre, lineas, lat, lon)
ESTACIONES = [
    ("talleres", "Talleres", "L1", 25.75389, -100.36528),
    ("san_bernabe", "San Bernabé", "L1", 25.74833, -100.36167),
    ("unidad_modelo", "Unidad Modelo", "L1", 25.74194, -100.355),
    ("aztlan", "Aztlán", "L1", 25.73222, -100.3475),
    ("penitenciaria", "Penitenciaría", "L1", 25.72333, -100.3425),
    ("alfonso_reyes", "Alfonso Reyes", "L1", 25.71611, -100.3425),
    ("mitras", "Mitras", "L1", 25.70556, -100.3425),
    ("simon_bolivar", "Simón Bolívar", "L1", 25.69904, -100.34324),
    ("hospital", "Hospital", "L1", 25.69194, -100.34417),
    ("edison", "Edison", "L1", 25.68694, -100.33361),
    ("central", "Central", "L1", 25.68694, -100.32444),
    ("cuauhtemoc", "Cuauhtémoc", "L1 L2", 25.68611, -100.31694),
    ("del_golfo", "Del Golfo", "L1", 25.68512, -100.30663),
    ("felix_u_gomez", "Félix U. Gómez", "L1 L3", 25.68389, -100.29667),
    ("parque_fundidora", "Parque Fundidora", "L1", 25.68361, -100.28806),
    ("y_griega", "Y Griega", "L1", 25.68333, -100.27933),
    ("eloy_cavazos", "Eloy Cavazos", "L1", 25.68, -100.26417),
    ("lerdo_de_tejada", "Lerdo de Tejada", "L1", 25.67972, -100.25278),
    ("exposicion", "Exposición", "L1", 25.67944, -100.24556),
    ("sendero", "Sendero", "L2", 25.76861, -100.29278),
    ("santiago_tapia", "Santiago Tapia", "L2", 25.75926, -100.29568),
    ("san_nicolas", "San Nicolás", "L2", 25.75262, -100.29805),
    ("anahuac", "Anáhuac", "L2", 25.74028, -100.3025),
    ("universidad", "Universidad", "L2", 25.72444, -100.30833),
    ("ninos_heroes", "Niños Héroes", "L2", 25.71722, -100.31111),
    ("regina", "Regina", "L2", 25.7079, -100.3141),
    ("general_anaya", "General Anaya", "L2", 25.69694, -100.31667),
    ("alameda", "Alameda", "L2", 25.67694, -100.31833),
    ("fundadores", "Fundadores", "L2", 25.67267, -100.3197),
    ("padre_mier", "Padre Mier", "L2", 25.66888, -100.31544),
    ("general_i_zaragoza", "General I. Zaragoza", "L2 L3", 25.66778, -100.31028),
    ("hospital_metropolitano", "Hospital Metropolitano", "L3", 25.71376, -100.27359),
    ("los_angeles", "Los Ángeles", "L3", 25.70812, -100.28171),
    ("ruiz_cortines", "Ruiz Cortines", "L3", 25.70375, -100.28796),
    ("colonia_moderna", "Colonia Moderna", "L3", 25.70046, -100.2926),
    ("metalurgicos", "Metalúrgicos", "L3", 25.69102, -100.29582),
    ("colonia_obrera", "Colonia Obrera", "L3", 25.67789, -100.29766),
    ("santa_lucia", "Santa Lucía", "L3", 25.6714, -100.29855),
]

# (linea, desde, hasta, metros, seg_marcha, tipo_via)
TRAMOS = [
    ("L1", "talleres", "san_bernabe", 762, 62, "elevado"),
    ("L1", "san_bernabe", "unidad_modelo", 1037, 76, "elevado"),
    ("L1", "unidad_modelo", "aztlan", 1400, 95, "elevado"),
    ("L1", "aztlan", "penitenciaria", 1179, 84, "elevado"),
    ("L1", "penitenciaria", "alfonso_reyes", 854, 67, "elevado"),
    ("L1", "alfonso_reyes", "mitras", 628, 55, "elevado"),
    ("L1", "mitras", "simon_bolivar", 620, 55, "elevado"),
    ("L1", "simon_bolivar", "hospital", 1621, 106, "elevado"),
    ("L1", "hospital", "edison", 1271, 88, "elevado"),
    ("L1", "edison", "central", 977, 73, "elevado"),
    ("L1", "central", "cuauhtemoc", 805, 64, "elevado"),
    ("L1", "cuauhtemoc", "del_golfo", 1105, 80, "elevado"),
    ("L1", "del_golfo", "felix_u_gomez", 1072, 78, "elevado"),
    ("L1", "felix_u_gomez", "parque_fundidora", 918, 70, "elevado"),
    ("L1", "parque_fundidora", "y_griega", 931, 71, "elevado"),
    ("L1", "y_griega", "eloy_cavazos", 1663, 108, "elevado"),
    ("L1", "eloy_cavazos", "lerdo_de_tejada", 1215, 85, "elevado"),
    ("L1", "lerdo_de_tejada", "exposicion", 770, 63, "elevado"),
    ("L2", "sendero", "santiago_tapia", 1214, 85, "elevado"),
    ("L2", "santiago_tapia", "san_nicolas", 872, 68, "elevado"),
    ("L2", "san_nicolas", "anahuac", 1622, 106, "elevado"),
    ("L2", "anahuac", "universidad", 2086, 130, "elevado"),
    ("L2", "universidad", "ninos_heroes", 955, 72, "elevado"),
    ("L2", "ninos_heroes", "regina", 1213, 85, "subterraneo"),
    ("L2", "regina", "general_anaya", 1400, 95, "subterraneo"),
    ("L2", "general_anaya", "cuauhtemoc", 1354, 93, "subterraneo"),
    ("L2", "cuauhtemoc", "alameda", 1157, 82, "subterraneo"),
    ("L2", "alameda", "fundadores", 556, 52, "subterraneo"),
    ("L2", "fundadores", "padre_mier", 674, 58, "subterraneo"),
    ("L2", "padre_mier", "general_i_zaragoza", 597, 54, "subterraneo"),
    ("L3", "hospital_metropolitano", "los_angeles", 884, 68, "elevado"),
    ("L3", "los_angeles", "ruiz_cortines", 862, 67, "elevado"),
    ("L3", "ruiz_cortines", "colonia_moderna", 1008, 75, "elevado"),
    ("L3", "colonia_moderna", "metalurgicos", 1037, 76, "elevado"),
    ("L3", "metalurgicos", "felix_u_gomez", 1533, 102, "elevado"),
    ("L3", "felix_u_gomez", "colonia_obrera", 617, 55, "elevado"),
    ("L3", "colonia_obrera", "santa_lucia", 616, 55, "elevado"),
    ("L3", "santa_lucia", "general_i_zaragoza", 943, 71, "subterraneo"),
]

V_MAX = 80
PARADA_S = 20
PARADA_TRANSBORDO_S = 35
HORA_APERTURA = "05:00"
HORA_CIERRE = "24:00"

FRANJAS = [
    ("Apertura", "05:00", "06:30", 1.00, 0.90, (6, 7, 8), False),
    ("Punta mañana", "06:30", "09:30", 1.05, 1.75, (4, 5, 6), True),
    ("Valle mañana", "09:30", "13:00", 1.00, 1.00, (7, 7, 7.5), False),
    ("Mediodía / salida escolar", "13:00", "16:30", 1.02, 1.30, (5, 6, 7.5), False),
    ("Punta tarde", "16:30", "20:00", 1.06, 1.80, (4, 5, 6), True),
    ("Noche", "20:00", "22:00", 1.00, 1.10, (6, 7, 8), False),
    ("Cierre", "22:00", "24:00", 1.00, 0.90, (8, 9, 10), False),
]
FIN_DE_SEMANA = ("Sábado/domingo/festivo", None, None, 1.00, 1.10, (7, 8, 9), False)
EVENTO = ("Evento masivo (Fundidora, Arena, estadios)", None, None, 1.10, 2.50, (4, 5, 6), True)

CLIMAS = {
    "despejado": ("Despejado", 1.00, 1.00, 1.00, "Nula"),
    "lluvia_ligera": ("Lluvia ligera", 1.05, 1.00, 1.15, "Baja"),
    "lluvia_intensa": ("Lluvia intensa", 1.15, 1.02, 1.30, "Media"),
    "tormenta": ("Tormenta eléctrica", 1.30, 1.05, 1.35, "Alta"),
    "granizo": ("Granizo", 1.40, 1.05, 1.30, "Alta"),
    "inundacion": ("Inundación / huracán", 1.60, 2.00, 1.50, "Muy alta"),
    "calor_extremo": ("Calor extremo", 1.04, 1.00, 1.05, "Baja"),
    "helada": ("Frío extremo / helada", 1.15, 1.02, 1.10, "Media"),
    "niebla": ("Niebla densa", 1.10, 1.00, 1.00, "Baja"),
    "viento_fuerte": ("Viento fuerte", 1.10, 1.00, 1.00, "Media"),
}

TRANSBORDOS = {
    "cuauhtemoc": (4, 5),
    "general_i_zaragoza": (3, 5),
    "felix_u_gomez": (3, 2),
}
PENALIZACION_TRANSBORDO = 10
PENALIZACION_NO_ACCESIBLE = 15

COLORES_LINEA = {"L1": "#F2C200", "L2": "#2E9E44", "L3": "#D7262E"}
NOMBRES_LINEA = {
    "L1": "Línea 1 (amarilla)",
    "L2": "Línea 2 (verde)",
    "L3": "Línea 3 (roja)",
}

estaciones = {}
for id_est, nombre, lin_str, lat, lon in ESTACIONES:
    lista_lin = lin_str.split()
    estaciones[id_est] = {
        "id": id_est,
        "nombre": nombre,
        "lineas": lista_lin,
        "lat": lat,
        "lon": lon,
        "transbordo": len(lista_lin) > 1,
        "accesible": lista_lin == ["L3"],
    }


def orden_linea(lin):
    tramos_lin = [t for t in TRAMOS if t[0] == lin]
    res = [tramos_lin[0][1]]
    for t in tramos_lin:
        res.append(t[2])
    return res


# Nodos con formato "estacion@linea" para representar los transbordos como aristas
grafo = nx.Graph()
for est in estaciones.values():
    for lin in est["lineas"]:
        grafo.add_node(f"{est['id']}@{lin}", estacion=est["id"], linea=lin)

for lin, desde, hasta, metros, segs, via in TRAMOS:
    grafo.add_edge(
        f"{desde}@{lin}",
        f"{hasta}@{lin}",
        tipo="tramo",
        metros=metros,
        segundos=segs,
        via=via,
    )

for est_id, (pasillo, saturacion) in TRANSBORDOS.items():
    l1, l2 = estaciones[est_id]["lineas"]
    grafo.add_edge(
        f"{est_id}@{l1}",
        f"{est_id}@{l2}",
        tipo="transbordo",
        pasillo=pasillo,
        saturacion=saturacion,
    )


def estacion_de(nodo):
    return grafo.nodes[nodo]["estacion"]


def linea_de(nodo):
    return grafo.nodes[nodo]["linea"]


def a_minutos(hora):
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def hora_mas(hora, mins):
    total = (a_minutos(hora) + round(mins)) % 1440
    return f"{total // 60:02d}:{total % 60:02d}"


def en_servicio(hora):
    m = a_minutos(hora)
    return a_minutos(HORA_APERTURA) <= m < a_minutos(HORA_CIERRE)


def franja_de(hora, dia="laborable", evento=False):
    if evento:
        return EVENTO
    if dia == "fin_de_semana":
        return FIN_DE_SEMANA
    m = a_minutos(hora)
    for f in FRANJAS:
        if a_minutos(f[1]) <= m < a_minutos(f[2]):
            return f
    return FRANJAS[0]


def intervalo_linea(franja, lin):
    idx = int(lin[1]) - 1
    return franja[5][idx]


def partes_coste(u, v, viaje):
    franja = viaje["franja"]
    clima = CLIMAS[viaje["clima"]]
    partes = {"marcha": 0, "parada": 0, "espera": 0, "transbordo": 0, "penalizacion": 0}

    if u == "INICIO":
        partes["espera"] = intervalo_linea(franja, linea_de(v)) / 2
        return partes
    if v == "FIN":
        return partes

    arista = grafo.edges[u, v]
    if arista["tipo"] == "tramo":
        f_via = clima[1] if arista["via"] == "elevado" else clima[2]
        partes["marcha"] = (arista["segundos"] * franja[3] * f_via) / 60
        if estacion_de(v) != viaje["destino"]:
            seg_parada = PARADA_TRANSBORDO_S if estaciones[estacion_de(v)]["transbordo"] else PARADA_S
            partes["parada"] = (seg_parada * franja[4] * clima[3]) / 60
    else:
        extra = arista["saturacion"] if franja[6] else 0
        partes["transbordo"] = arista["pasillo"] + extra
        partes["espera"] = intervalo_linea(franja, linea_de(v)) / 2
        if viaje["menos_transbordos"]:
            partes["penalizacion"] += PENALIZACION_TRANSBORDO
        if viaje["accesible"] and not estaciones[estacion_de(v)]["accesible"]:
            partes["penalizacion"] += PENALIZACION_NO_ACCESIBLE

    return partes


def coste_arista(u, v, viaje):
    return sum(partes_coste(u, v, viaje).values())


def haversine_km(lat1, lon1, lat2, lon2):
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def heuristica(nodo, viaje):
    if nodo == "FIN":
        return 0.0
    if nodo == "INICIO":
        a = estaciones[viaje["origen"]]
    else:
        a = estaciones[estacion_de(nodo)]
    b = estaciones[viaje["destino"]]
    return (haversine_km(a["lat"], a["lon"], b["lat"], b["lon"]) / V_MAX) * 60


def vecinos_de(nodo, viaje):
    if nodo == "INICIO":
        return [n for n in grafo if estacion_de(n) == viaje["origen"]]
    lista = list(grafo.neighbors(nodo))
    if estacion_de(nodo) == viaje["destino"]:
        lista.append("FIN")
    return lista


def reconstruir_camino(padre, destino):
    camino = [destino]
    while camino[-1] in padre:
        camino.append(padre[camino[-1]])
    camino.reverse()
    return camino


def a_estrella(viaje, usar_h=True):
    cont = 0
    h0 = heuristica("INICIO", viaje) if usar_h else 0.0
    abiertos = [(h0, cont, "INICIO")]
    g = {"INICIO": 0.0}
    padre = {}
    cerrados = set()

    while abiertos:
        _, _, actual = heapq.heappop(abiertos)
        if actual in cerrados:
            continue
        cerrados.add(actual)

        if actual == "FIN":
            return reconstruir_camino(padre, "FIN"), g["FIN"], len(cerrados)

        for vec in vecinos_de(actual, viaje):
            if vec in cerrados:
                continue
            nuevo_g = g[actual] + coste_arista(actual, vec, viaje)
            if nuevo_g < g.get(vec, math.inf):
                g[vec] = nuevo_g
                padre[vec] = actual
                cont += 1
                h_val = heuristica(vec, viaje) if usar_h else 0.0
                heapq.heappush(abiertos, (nuevo_g + h_val, cont, vec))

    return None, math.inf, len(cerrados)


def calcular_ruta(origen, destino, hora="08:15", dia="laborable", clima="despejado",
                  evento_masivo=False, minimizar_transbordos=False, accesible=False):
    avisos = []
    hora_efectiva = hora
    if not en_servicio(hora):
        hora_efectiva = HORA_APERTURA
        avisos.append(
            "Metro cerrado a esa hora (05:00 a 24:00). Se calcula con el primer servicio de la mañana."
        )

    franja = franja_de(hora_efectiva, dia, evento_masivo)
    viaje = {
        "origen": origen,
        "destino": destino,
        "franja": franja,
        "clima": clima,
        "menos_transbordos": minimizar_transbordos,
        "accesible": accesible,
    }

    if CLIMAS[clima][4] in ("Alta", "Muy alta"):
        avisos.append(
            f"{CLIMAS[clima][0]}: posible suspensión parcial del servicio. "
            "Conviene revisar los avisos de Metrorrey."
        )

    if origen == destino:
        return {"ok": False, "motivo": "El origen y el destino son la misma estación.", "avisos": avisos}

    camino, coste_total, expandidos = a_estrella(viaje)
    if camino is None:
        return {"ok": False, "motivo": "No se ha encontrado ruta entre esas estaciones.", "avisos": avisos}

    desglose = {"en_tren": 0.0, "esperas": 0.0, "transbordos": 0.0, "penalizaciones": 0.0}
    tiempo = 0.0
    metros = 0
    minuto_de = {}

    for u, v in zip(camino, camino[1:]):
        p = partes_coste(u, v, viaje)
        desglose["en_tren"] += p["marcha"] + p["parada"]
        desglose["esperas"] += p["espera"]
        desglose["transbordos"] += p["transbordo"]
        desglose["penalizaciones"] += p["penalizacion"]
        tiempo += sum(p.values()) - p["penalizacion"]
        if v != "FIN":
            minuto_de[v] = tiempo
            if u != "INICIO" and grafo.edges[u, v]["tipo"] == "tramo":
                metros += grafo.edges[u, v]["metros"]

    nodos = camino[1:-1]
    pasos = []
    for i, n in enumerate(nodos):
        if i == 0:
            accion = "subir"
        elif i == len(nodos) - 1:
            accion = "bajar"
        elif estacion_de(nodos[i + 1]) == estacion_de(n):
            accion = "transbordo"
        elif estacion_de(nodos[i - 1]) == estacion_de(n):
            continue
        else:
            accion = "pasar"

        est = estaciones[estacion_de(n)]
        pasos.append({
            "estacion": est["id"],
            "nombre": est["nombre"],
            "linea": linea_de(n),
            "minuto": round(minuto_de[n], 1),
            "accion": accion,
            "lat": est["lat"],
            "lon": est["lon"],
        })

    segmentos = []
    for n in nodos:
        lin = linea_de(n)
        if not segmentos or segmentos[-1]["linea"] != lin:
            segmentos.append({
                "linea": lin,
                "color": COLORES_LINEA[lin],
                "estaciones": [],
                "minuto_inicio": minuto_de[n],
            })
        segmentos[-1]["estaciones"].append(estacion_de(n))
        segmentos[-1]["minuto_fin"] = minuto_de[n]

    segmentos_filtrados = [s for s in segmentos if len(s["estaciones"]) > 1]
    if segmentos_filtrados:
        segmentos = segmentos_filtrados
    else:
        segmentos = segmentos[:1]

    for s in segmentos:
        s["desde"] = s["estaciones"][0]
        s["hasta"] = s["estaciones"][-1]
        s["num_paradas"] = len(s["estaciones"]) - 1
        orden = orden_linea(s["linea"])
        if orden.index(s["hasta"]) > orden.index(s["desde"]):
            s["direccion"] = estaciones[orden[-1]]["nombre"]
        else:
            s["direccion"] = estaciones[orden[0]]["nombre"]

    if accesible:
        no_acc = []
        for p in pasos:
            if p["accion"] != "pasar" and not estaciones[p["estacion"]]["accesible"]:
                if p["nombre"] not in no_acc:
                    no_acc.append(p["nombre"])
        if no_acc:
            avisos.append(
                "Parte del trayecto no tiene accesibilidad completa en L1 y L2 "
                f"({', '.join(no_acc)})."
            )

    if en_servicio(hora) and a_minutos(hora_efectiva) + tiempo >= 1440:
        avisos.append("Aviso: la llegada estimada es posterior al cierre del metro (24:00).")

    return {
        "ok": True,
        "modo": "salida",
        "origen": estaciones[origen]["nombre"],
        "destino": estaciones[destino]["nombre"],
        "tiempo_total_min": round(tiempo, 1),
        "coste_astar_min": round(coste_total, 2),
        "hora_salida": hora_efectiva,
        "hora_llegada": hora_mas(hora_efectiva, tiempo),
        "num_transbordos": len(segmentos) - 1,
        "distancia_km": round(metros / 1000, 2),
        "franja": franja[0],
        "clima": CLIMAS[clima][0],
        "pasos": pasos,
        "segmentos": segmentos,
        "avisos": avisos,
        "desglose": {k: round(v, 2) for k, v in desglose.items()},
        "nodos_expandidos": expandidos,
    }


def calcular_ruta_llegando_a(origen, destino, hora_llegada, **opciones):
    salida = hora_mas(hora_llegada, -30)
    r = calcular_ruta(origen, destino, hora=salida, **opciones)
    for _ in range(4):
        if not r["ok"]:
            break
        nueva_salida = hora_mas(hora_llegada, -r["tiempo_total_min"])
        if nueva_salida == salida:
            break
        salida = nueva_salida
        r = calcular_ruta(origen, destino, hora=salida, **opciones)
    r["modo"] = "llegada"
    return r


if __name__ == "__main__":
    # Pequeña comprobación por consola (A* vs Dijkstra para la memoria)
    v_prueba = {
        "origen": "talleres",
        "destino": "hospital_metropolitano",
        "franja": franja_de("08:15"),
        "clima": "despejado",
        "menos_transbordos": False,
        "accesible": False,
    }
    _, c_astar, exp_astar = a_estrella(v_prueba, usar_h=True)
    _, c_dijk, exp_dijk = a_estrella(v_prueba, usar_h=False)
    print(f"A*: {c_astar:.2f} min ({exp_astar} nodos) | Dijkstra: {c_dijk:.2f} min ({exp_dijk} nodos)")
