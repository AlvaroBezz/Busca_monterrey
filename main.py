import os
from datetime import datetime, timedelta, timezone
from nicegui import ui

import metro
from metro import COLORES_LINEA, NOMBRES_LINEA, estaciones

CENTRO = (25.712, -100.305)
ZOOM = 13

EMOJI_LINEA = {"L1": "🟡", "L2": "🟢", "L3": "🔴"}
EMOJI_CLIMA = {
    "despejado": "☀️", "lluvia_ligera": "🌦️", "lluvia_intensa": "🌧️", "tormenta": "⛈️",
    "granizo": "🧊", "inundacion": "🌊", "calor_extremo": "🔥", "helada": "❄️",
    "niebla": "🌫️", "viento_fuerte": "💨",
}

RUTAS_PRUEBA = [
    ("talleres", "exposicion", "Talleres → Exposición (L1 completa)"),
    ("sendero", "parque_fundidora", "Sendero → Parque Fundidora"),
    ("universidad", "hospital_metropolitano", "Universidad → Hospital Metropolitano"),
    ("san_bernabe", "general_i_zaragoza", "San Bernabé → General I. Zaragoza"),
]

ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/"
FONDOS = {
    "normal": (["https://tile.openstreetmap.org/{z}/{x}/{y}.png"], "© OpenStreetMap"),
    "satelite": (
        [
            ESRI + "World_Imagery/MapServer/tile/{z}/{y}/{x}",
            ESRI + "Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
        ],
        "© Esri, Maxar, Earthstar Geographics",
    ),
}

# TODO: si añadimos más estilos, sacarlo a un archivo .css
CSS = """
body {
    background: #F4F6F9;
    font-family: 'Segoe UI', Arial, sans-serif;
}
.cabecera {
    background: #1D3557;
}
.barra-lineas {
    height: 4px;
    background: linear-gradient(90deg, #F2C200 0 33.3%, #2E9E44 33.3% 66.6%, #D7262E 66.6%);
}
.panel {
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 2px 8px rgba(0, 0, 0, .05);
}
.btn-buscar {
    background: #1D3557 !important;
    color: white !important;
    border-radius: 10px !important;
    font-weight: 600;
}
.etiqueta-cabecera {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.8rem;
    background: rgba(255, 255, 255, .14);
    color: white;
}
.punto {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
}
.paso {
    position: relative;
    padding: 0 0 16px 30px;
}
.paso::before {
    content: '';
    position: absolute;
    left: 9px;
    top: 22px;
    bottom: 0;
    width: 5px;
    border-radius: 3px;
    background: var(--color, #CBD5E1);
}
.paso:last-child::before {
    display: none;
}
.icono-paso {
    position: absolute;
    left: 0;
    top: 0;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
}
.ejemplo-item {
    border-radius: 8px;
    cursor: pointer;
}
.ejemplo-item:hover {
    background: #F1F5F9;
}
.layout {
    display: flex;
    gap: 16px;
    align-items: flex-start;
    max-width: 1540px;
    margin: 0 auto;
    padding: 16px;
    width: 100%;
    box-sizing: border-box;
}
.col-izq {
    width: 420px;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    gap: 14px;
}
.contenedor-mapa {
    flex: 1;
    min-width: 0;
    height: calc(100vh - 120px);
    min-height: 460px;
    position: sticky;
    top: 16px;
    padding: 0 !important;
    overflow: hidden;
}
.mapa {
    width: 100%;
    height: 100%;
}
.leyenda {
    position: absolute;
    top: 12px;
    right: 12px;
    z-index: 1000;
    background: rgba(255, 255, 255, .95);
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 10px 12px;
}
.selector-fondo {
    position: absolute;
    left: 12px;
    bottom: 12px;
    z-index: 1000;
    border-radius: 999px;
}
.credito {
    position: absolute;
    right: 6px;
    bottom: 3px;
    z-index: 1000;
    font-size: 9px;
    color: #475569;
    background: rgba(255, 255, 255, .7);
    padding: 0 4px;
    border-radius: 4px;
}
@media (max-width: 1023px) {
    .layout { flex-direction: column; align-items: stretch; }
    .col-izq { width: 100%; }
    .contenedor-mapa { position: relative; top: 0; height: 65vh; }
    .solo-pc { display: none !important; }
}
"""


def hora_monterrey():
    return datetime.now(timezone(timedelta(hours=-6))).strftime("%H:%M")


def opciones_estaciones():
    opciones = {}
    for lin in ("L1", "L2", "L3"):
        for est_id in metro.orden_linea(lin):
            if est_id not in opciones:
                emojis = "".join(EMOJI_LINEA[l] for l in estaciones[est_id]["lineas"])
                extra = " (Arena Monterrey)" if est_id == "parque_fundidora" else ""
                opciones[est_id] = f"{emojis}  {estaciones[est_id]['nombre']}{extra}"
    return opciones


def formatear_transbordos(n):
    if n == 0:
        return "Sin transbordos"
    elif n == 1:
        return "1 transbordo"
    else:
        return str(n) + " transbordos"


def formatear_paradas(n):
    if n == 1:
        return "1 parada"
    return str(n) + " paradas"


@ui.page("/")
def pagina():
    ui.add_css(CSS)
    ui.colors(primary="#1D3557")
    ui.query(".nicegui-content").classes("p-0 gap-0")

    with ui.element("header").classes("cabecera w-full text-white"):
        with ui.row().classes("w-full items-center justify-between no-wrap px-6 py-4").style("max-width:1540px;margin:0 auto"):
            with ui.row().classes("items-center gap-3 no-wrap"):
                ui.icon("subway", size="1.8rem").classes("rounded-lg bg-white/15 p-2")
                with ui.column().classes("gap-0"):
                    ui.label("Metrorrey").classes("text-xl font-bold leading-none")
                    ui.label("Cálculo de trayecto óptimo · Líneas 1, 2 y 3").classes("text-xs opacity-80")
            with ui.row().classes("gap-2 solo-pc"):
                for lin, color in COLORES_LINEA.items():
                    with ui.element("span").classes("etiqueta-cabecera"):
                        ui.element("span").classes("punto").style(f"background:{color}")
                        ui.label(lin.replace("L", "Línea "))
        ui.element("div").classes("barra-lineas w-full")

    with ui.element("div").classes("layout"):
        with ui.element("div").classes("col-izq"):
            with ui.card().classes("panel w-full gap-3 p-4"):
                ui.label("Planificador de rutas").classes("text-lg font-bold")
                ui.label("Elige origen y destino o pulsa sobre las estaciones del mapa.").classes("text-xs text-slate-500 -mt-2")

                opciones = opciones_estaciones()
                with ui.row().classes("w-full items-center no-wrap gap-2"):
                    with ui.column().classes("grow gap-2"):
                        origen = ui.select(opciones, label="Origen", with_input=True, value="talleres").props("outlined dense").classes("w-full")
                        origen.add_slot("prepend", '<q-icon name="trip_origin" color="green-7" />')
                        destino = ui.select(opciones, label="Destino", with_input=True, value="hospital_metropolitano").props("outlined dense").classes("w-full")
                        destino.add_slot("prepend", '<q-icon name="place" color="red-7" />')
                    ui.button(icon="swap_vert", on_click=lambda: intercambiar()).props("round unelevated color=grey-2 text-color=grey-9")

                estilo_toggle = "spread unelevated no-caps dense toggle-color=primary color=grey-2 text-color=grey-9"
                modo = ui.toggle({"salida": "Salir a las", "llegada": "Llegar a las"}, value="salida").props(estilo_toggle).classes("w-full")

                with ui.row().classes("w-full no-wrap gap-2 items-center"):
                    hora = ui.input("Hora", value=hora_monterrey()).props("type=time outlined dense clearable").classes("grow")
                    ui.button("Ahora", on_click=lambda: hora.set_value(hora_monterrey())).props("flat dense no-caps color=grey-8")

                dia = ui.toggle({"laborable": "Laborable", "fin_de_semana": "Fin de semana / festivo"}, value="laborable").props(estilo_toggle).classes("w-full")
                clima = ui.select(
                    {k: f"{EMOJI_CLIMA[k]}  {v[0]}" for k, v in metro.CLIMAS.items()},
                    value="despejado",
                    label="Clima",
                ).props("outlined dense").classes("w-full")

                with ui.column().classes("gap-0"):
                    evento = ui.switch("Evento masivo").props("color=amber-8")
                    menos_transbordos = ui.switch("Minimizar transbordos").props("color=green-8")
                    accesible = ui.switch("Ruta accesible").props("color=blue-8")

                ui.button("Calcular ruta", icon="directions_subway", on_click=lambda: buscar()).props("unelevated no-caps").classes("w-full btn-buscar")

            zona_resultado = ui.column().classes("w-full gap-3")

        with ui.card().classes("panel contenedor-mapa"):
            mapa = ui.leaflet(center=CENTRO, zoom=ZOOM, options={"attributionControl": False}).classes("mapa")
            for capa in list(mapa.layers):
                mapa.remove_layer(capa)

            ui.toggle(
                {"normal": "Mapa", "satelite": "Satélite"},
                value="normal",
                on_change=lambda e: poner_fondo(e.value),
            ).props("rounded unelevated no-caps dense toggle-color=primary color=white text-color=grey-9").classes("selector-fondo")

            credito = ui.label().classes("credito")

            with ui.element("div").classes("leyenda"):
                ui.label("Leyenda").classes("text-xs font-bold text-gray-500 uppercase mb-1")
                for lin, color in COLORES_LINEA.items():
                    with ui.row().classes("items-center gap-2 no-wrap"):
                        ui.element("span").style(f"width:20px;height:5px;border-radius:3px;background:{color}")
                        ui.label(NOMBRES_LINEA[lin]).classes("text-xs")
                with ui.row().classes("items-center gap-2 no-wrap mt-1"):
                    ui.element("span").style("width:11px;height:11px;border-radius:50%;border:3px solid #1F2937;margin:0 4px")
                    ui.label("Transbordo").classes("text-xs")

    ui.label("Práctica de Inteligencia Artificial · Grupo 205, ETSI Informáticos (UPM)").classes("w-full text-center text-xs text-slate-400 pb-4")

    capas = {"fondo": [], "red": [], "ruta": []}
    tooltips = []
    estado_clic = {"turno": "origen"}

    def borrar_capas(tipo):
        for c in capas[tipo]:
            mapa.remove_layer(c)
        capas[tipo] = []

    def poner_fondo(clave):
        urls, texto = FONDOS[clave]
        with mapa:
            borrar_capas("fondo")
            capas["fondo"] = [mapa.tile_layer(url_template=u, options={"maxZoom": 19}) for u in urls]
        credito.set_text(texto)

    def crear_circulo(lat, lon, opts):
        datos = {"fillColor": "white", "fillOpacity": 1}
        datos.update(opts)
        return mapa.generic_layer(name="circleMarker", args=[(lat, lon), datos])

    def dibujar_red(atenuada=False):
        with mapa:
            borrar_capas("red")
            for lin, color in COLORES_LINEA.items():
                puntos = [(estaciones[e]["lat"], estaciones[e]["lon"]) for e in metro.orden_linea(lin)]
                linea_capa = mapa.generic_layer(
                    name="polyline",
                    args=[puntos, {"color": color, "weight": 6, "opacity": 0.35 if atenuada else 0.95}],
                )
                capas["red"].append(linea_capa)

            for e in estaciones.values():
                es_tb = e["transbordo"]
                capa = crear_circulo(e["lat"], e["lon"], {
                    "radius": 8 if es_tb else 5,
                    "weight": 3 if es_tb else 2,
                    "color": "#1F2937" if es_tb else COLORES_LINEA[e["lineas"][0]],
                    "opacity": 0.5 if atenuada else 1,
                })
                capas["red"].append(capa)
                tooltips.append((capa, f"<b>{e['nombre']}</b><br>{' · '.join(e['lineas'])}"))

    def poner_tooltips():
        for capa, texto in tooltips:
            capa.run_method("bindTooltip", texto)
        tooltips.clear()

    async def al_cargar_mapa():
        await mapa.initialized()
        # fuerza recálculo de tamaño para evitar el fallo de mapa gris al arrancar
        mapa.run_map_method("invalidateSize")
        poner_tooltips()

    def dibujar_ruta(r):
        borrar_capas("ruta")
        dibujar_red(atenuada=True)
        poner_tooltips()

        colores = {"subir": "#16A34A", "bajar": "#DC2626", "transbordo": "#1F2937"}
        with mapa:
            for seg in r["segmentos"]:
                puntos = [(estaciones[e]["lat"], estaciones[e]["lon"]) for e in seg["estaciones"]]
                for color, grosor in (("#1D3557", 14), (seg["color"], 8)):
                    capas["ruta"].append(mapa.generic_layer(
                        name="polyline",
                        args=[puntos, {"color": color, "weight": grosor, "opacity": 1}],
                    ))
            for p in r["pasos"]:
                if p["accion"] != "pasar":
                    capa = crear_circulo(p["lat"], p["lon"], {
                        "radius": 10,
                        "color": "white",
                        "weight": 3,
                        "fillColor": colores[p["accion"]],
                    })
                    capa.run_method("bindTooltip", p["nombre"], {"permanent": True, "direction": "top", "offset": [0, -10]})
                    capas["ruta"].append(capa)

        lats = [p["lat"] for p in r["pasos"]]
        lons = [p["lon"] for p in r["pasos"]]
        mapa.run_map_method("fitBounds", [[min(lats), min(lons)], [max(lats), max(lons)]], {"padding": [70, 70]})

    def quitar_ruta():
        borrar_capas("ruta")
        dibujar_red()
        poner_tooltips()
        mapa.set_center(CENTRO)
        mapa.set_zoom(ZOOM)

    def clic_en_mapa(ev):
        lat = ev.args["latlng"]["lat"]
        lon = ev.args["latlng"]["lng"]
        cercana = min(estaciones.values(), key=lambda est: metro.haversine_km(lat, lon, est["lat"], est["lon"]))
        if metro.haversine_km(lat, lon, cercana["lat"], cercana["lon"]) > 0.4:
            return
        if estado_clic["turno"] == "origen":
            origen.value = cercana["id"]
            estado_clic["turno"] = "destino"
            ui.notify(f"Origen: {cercana['nombre']}", position="top", type="positive", timeout=1500)
        else:
            destino.value = cercana["id"]
            estado_clic["turno"] = "origen"
            ui.notify(f"Destino: {cercana['nombre']}", position="top", type="info", timeout=1500)

    def intercambiar():
        origen.value, destino.value = destino.value, origen.value

    def buscar():
        opciones = {
            "dia": dia.value,
            "clima": clima.value,
            "evento_masivo": evento.value,
            "minimizar_transbordos": menos_transbordos.value,
            "accesible": accesible.value,
        }
        h = hora.value or hora_monterrey()
        if modo.value == "llegada":
            r = metro.calcular_ruta_llegando_a(origen.value, destino.value, h, **opciones)
        else:
            r = metro.calcular_ruta(origen.value, destino.value, hora=h, **opciones)

        zona_resultado.clear()
        with zona_resultado:
            mostrar_resultado(r)

        if r["ok"]:
            dibujar_ruta(r)
        else:
            quitar_ruta()

    def cargar_ejemplo(o, d):
        origen.value = o
        destino.value = d
        buscar()

    def mostrar_inicio():
        km = sum(t[3] for t in metro.TRAMOS) / 1000
        with ui.card().classes("panel w-full p-4 gap-3"):
            with ui.row().classes("w-full justify-around text-center"):
                for dato, desc in (("3", "líneas"), (str(len(estaciones)), "estaciones"), (f"{km:.0f} km", "de red")):
                    with ui.column().classes("items-center gap-0"):
                        ui.label(dato).classes("text-2xl font-bold")
                        ui.label(desc).classes("text-xs uppercase text-slate-500")
            ui.separator()
            ui.label("Rutas de prueba").classes("font-bold text-sm")
            for o, d, texto in RUTAS_PRUEBA:
                with ui.row().classes("ejemplo-item w-full items-center no-wrap gap-2 p-2").on("click", lambda o=o, d=d: cargar_ejemplo(o, d)):
                    ui.icon("near_me", size="xs").classes("text-slate-400")
                    ui.label(texto).classes("text-sm grow")
                    ui.icon("chevron_right", size="xs").classes("text-slate-400")

    def mostrar_resultado(r):
        if not r["ok"]:
            with ui.card().classes("panel w-full p-4"):
                ui.label(r["motivo"]).classes("font-medium")
            return

        llegada = r["modo"] == "llegada"
        with ui.card().classes("panel w-full p-0 gap-0 overflow-hidden"):
            with ui.column().classes("cabecera w-full p-4 gap-2 text-white"):
                ui.label(f"{r['origen']} → {r['destino']}").classes("text-sm opacity-85")
                with ui.row().classes("w-full items-end justify-between"):
                    with ui.row().classes("items-baseline gap-1"):
                        ui.label(f"{r['tiempo_total_min']:.0f}").classes("text-4xl font-bold")
                        ui.label("min").classes("text-lg opacity-80")
                    with ui.column().classes("items-end gap-0"):
                        ui.label("Sal a las" if llegada else "Llegada aprox.").classes("text-xs opacity-75")
                        ui.label(r["hora_salida"] if llegada else r["hora_llegada"]).classes("text-2xl font-bold")

                with ui.row().classes("gap-2"):
                    chips = [
                        (formatear_transbordos(r["num_transbordos"]), "sync_alt"),
                        (f"{r['distancia_km']:.1f} km", "straighten"),
                        (f"Llegada {r['hora_llegada']}" if llegada else f"Salida {r['hora_salida']}", "schedule"),
                    ]
                    for texto, icono in chips:
                        with ui.element("span").classes("etiqueta-cabecera"):
                            ui.icon(icono, size="xs")
                            ui.label(texto)

            with ui.column().classes("w-full p-4 gap-4"):
                for aviso in r["avisos"]:
                    with ui.row().classes("w-full no-wrap gap-2 rounded-lg bg-amber-50 border border-amber-200 p-3"):
                        ui.icon("warning_amber").classes("text-amber-600 text-lg")
                        ui.label(aviso).classes("text-sm text-amber-900")

                with ui.column().classes("w-full gap-0"):
                    for i, seg in enumerate(r["segmentos"]):
                        mostrar_segmento(r, i, seg)
                    with ui.element("div").classes("paso"):
                        with ui.element("div").classes("icono-paso").style("background:#DC2626"):
                            ui.icon("flag").classes("text-sm")
                        ui.label(f"Destino: {r['destino']}").classes("font-bold")
                        ui.label(f"Hacia las {r['hora_llegada']}").classes("text-xs text-slate-500")

                ui.label("Desglose del tiempo").classes("font-bold text-sm")
                partes = [
                    ("En tren", r["desglose"]["en_tren"], "#2563EB"),
                    ("Esperas", r["desglose"]["esperas"], "#F59E0B"),
                    ("Transbordos", r["desglose"]["transbordos"], "#DB2777"),
                ]
                total = sum(p[1] for p in partes) or 1
                with ui.element("div").classes("w-full flex rounded overflow-hidden").style("height:10px"):
                    for _, mins, color in partes:
                        ui.element("div").style(f"width:{100 * mins / total}%;background:{color}")
                with ui.row().classes("gap-x-4 gap-y-1"):
                    for nombre, mins, color in partes:
                        if mins > 0:
                            with ui.row().classes("items-center gap-1 no-wrap"):
                                ui.element("span").classes("punto").style(f"background:{color}")
                                ui.label(f"{nombre}: {mins:.0f} min").classes("text-xs text-slate-600")

                ui.label(
                    f"{r['franja']} · {r['clima']} · {r['nodos_expandidos']} nodos expandidos"
                ).classes("text-xs text-slate-400")

    def mostrar_segmento(r, i, seg):
        color = COLORES_LINEA[seg["linea"]]
        with ui.element("div").classes("paso").style(f"--color:{color}"):
            bg = color if i == 0 else "#1F2937"
            with ui.element("div").classes("icono-paso").style(f"background:{bg}"):
                ui.icon("directions_subway" if i == 0 else "sync_alt").classes("text-sm")

            desde = estaciones[seg["desde"]]["nombre"]
            with ui.row().classes("w-full justify-between no-wrap"):
                titulo = f"Sube en {desde}" if i == 0 else f"Transbordo en {desde}"
                ui.label(titulo).classes("font-bold text-sm")
                ui.label(metro.hora_mas(r["hora_salida"], seg["minuto_inicio"])).classes("text-xs text-slate-500")

            with ui.row().classes("items-center gap-2 mt-1"):
                fg = "#1F2937" if seg["linea"] == "L1" else "white"
                ui.label(NOMBRES_LINEA[seg["linea"]]).style(
                    f"background:{color};color:{fg};padding:2px 8px;border-radius:999px;font-weight:700;font-size:.75rem"
                )
                ui.label(f"dirección {seg['direccion']}").classes("text-xs text-slate-600")

            n = seg["num_paradas"]
            mins = seg["minuto_fin"] - seg["minuto_inicio"]
            resumen = f"{formatear_paradas(n)} · {mins:.0f} min · bajar en {estaciones[seg['hasta']]['nombre']}"
            intermedias = [estaciones[e]["nombre"] for e in seg["estaciones"][1:-1]]
            if intermedias:
                with ui.expansion(resumen).props("dense header-class='px-0 text-slate-600'").classes("w-full text-xs"):
                    ui.label("Intermedias: " + " · ".join(intermedias)).classes("text-xs text-slate-500")
            else:
                ui.label(resumen).classes("text-xs text-slate-600 mt-1")

    poner_fondo("normal")
    dibujar_red()
    mapa.on("map-click", clic_en_mapa)
    with zona_resultado:
        mostrar_inicio()
    ui.timer(0.3, al_cargar_mapa, once=True)


if __name__ in {"__main__", "__mp_main__"}:
    en_servidor = "PORT" in os.environ
    ui.run(
        title="Metrorrey · Ruta óptima",
        favicon="🚇",
        language="es",
        reload=False,
        host="0.0.0.0" if en_servidor else "127.0.0.1",
        port=int(os.environ.get("PORT", 8080)),
        show=not en_servidor,
    )
