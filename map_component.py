"""Mapa em tela cheia (Leaflet) que devolve ao Python a posição do usuário.

Envia dois eventos (triggers):
- ``located``: posição do GPS do navegador, ``{"lat", "lon"}`` ou ``{"error"}``.
- ``picked``: ponto clicado no mapa, ``{"lat", "lon"}``.
"""

from collections.abc import Callable

import streamlit as st

_CSS = """
.mapa-tela {
    position: fixed;
    inset: 0;
    z-index: 0;
    cursor: crosshair;
}
.mapa-tela.mapa-escuro .leaflet-tile-pane {
    filter: invert(1) hue-rotate(180deg) brightness(0.95) contrast(0.9);
}
.mapa-tela .leaflet-control-attribution {
    font-size: 10px;
}
"""

_HTML = """
<div class="mapa-tela" role="application"
     aria-label="Mapa: clique em um ponto para ver o tempo naquele local"></div>
"""

_JS = """
const LEAFLET_VERSION = "1.9.4";
const LEAFLET_CSS = `https://unpkg.com/leaflet@${LEAFLET_VERSION}/dist/leaflet.css`;
const LEAFLET_JS = `https://unpkg.com/leaflet@${LEAFLET_VERSION}/dist/leaflet-src.esm.js`;
// Blocos do OpenStreetMap: sem chave de API (a CARTO passou a exigir uma).
const TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
const ATTRIBUTION =
    '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

const instances = new WeakMap();

function loadLeafletCss() {
    if (document.getElementById("leaflet-css")) return;
    const link = document.createElement("link");
    link.id = "leaflet-css";
    link.rel = "stylesheet";
    link.href = LEAFLET_CSS;
    document.head.appendChild(link);
}

function locate(inst) {
    if (!navigator.geolocation) {
        inst.send("located", { error: "Este navegador não oferece geolocalização." });
        return;
    }
    navigator.geolocation.getCurrentPosition(
        (pos) => inst.send("located", { lat: pos.coords.latitude, lon: pos.coords.longitude }),
        (err) => inst.send("located", { error: err.message || "Localização indisponível." }),
        { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 },
    );
}

async function setup(parentElement, inst, data) {
    loadLeafletCss();
    const L = await import(LEAFLET_JS);
    inst.L = L;
    const el = parentElement.querySelector(".mapa-tela");
    inst.map = L.map(el, { zoomControl: false, worldCopyJump: true }).setView([-15, -50], 4);
    L.control.zoom({ position: "bottomright" }).addTo(inst.map);
    inst.map.on("click", (e) => {
        const { lat, lng } = e.latlng.wrap();
        inst.send("picked", { lat, lon: lng });
    });
    inst.resize = new ResizeObserver(() => inst.map.invalidateSize());
    inst.resize.observe(el);

    inst.lastLocate = data.locate_request;
    if (!data.point) locate(inst);
}

function update(inst, data) {
    const { L, map } = inst;
    if (!inst.tiles) {
        inst.tiles = L.tileLayer(TILE_URL, { attribution: ATTRIBUTION, maxZoom: 19 }).addTo(map);
    }
    // O OSM só tem versão clara; no tema escuro os blocos são escurecidos por CSS.
    map.getContainer().classList.toggle("mapa-escuro", data.theme === "dark");

    const point = data.point;
    const pointKey = point ? `${point.lat},${point.lon}` : null;
    if (pointKey !== inst.pointKey) {
        inst.pointKey = pointKey;
        if (point) {
            const latlng = [point.lat, point.lon];
            if (!inst.marker) {
                inst.marker = L.circleMarker(latlng, {
                    radius: 9,
                    color: "#ffffff",
                    weight: 3,
                    fillColor: "#0369A1",
                    fillOpacity: 1,
                }).addTo(map);
            } else {
                inst.marker.setLatLng(latlng);
            }
            map.flyTo(latlng, Math.max(map.getZoom(), data.zoom ?? 10), { duration: 1.2 });
        } else if (inst.marker) {
            inst.marker.remove();
            inst.marker = null;
        }
    }

    if (data.locate_request !== inst.lastLocate) {
        inst.lastLocate = data.locate_request;
        locate(inst);
    }
}

export default function (component) {
    const { data, parentElement, setTriggerValue } = component;
    let inst = instances.get(parentElement);
    if (!inst) {
        inst = {};
        instances.set(parentElement, inst);
        inst.ready = setup(parentElement, inst, data ?? {});
    }
    inst.send = setTriggerValue;
    inst.ready.then(() => update(inst, data ?? {}));

    return () => {
        if (inst.resize) inst.resize.disconnect();
        if (inst.map) inst.map.remove();
        instances.delete(parentElement);
    };
}
"""

_MAP = st.components.v2.component(
    "mapa_tela_cheia",
    html=_HTML,
    css=_CSS,
    js=_JS,
    isolate_styles=False,
)


def full_screen_map(
    *,
    key: str,
    point: tuple[float, float] | None,
    theme: str,
    locate_request: int = 0,
    zoom: int = 10,
    on_located: Callable[[], None] | None = None,
    on_picked: Callable[[], None] | None = None,
):
    """Desenha o mapa ocupando a janela inteira, atrás do resto do app.

    ``point`` é o local marcado (lat, lon). Aumentar ``locate_request`` pede o
    GPS de novo. Sem ``point``, o GPS é pedido ao abrir o mapa.
    """
    return _MAP(
        key=key,
        data={
            "point": {"lat": point[0], "lon": point[1]} if point else None,
            "theme": theme,
            "locate_request": locate_request,
            "zoom": zoom,
        },
        on_located_change=on_located or (lambda: None),
        on_picked_change=on_picked or (lambda: None),
    )
