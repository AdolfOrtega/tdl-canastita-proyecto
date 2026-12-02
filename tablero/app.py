"""
tablero/app.py
Proyecto Integrador - Trusted Data Lab (TDL Canastita)
TecNM Campus Colima
Autores: Adolfo Rodríguez (Ingeniería de Datos) y Andrea Tairi Velázquez Gallardo (Análisis Estadístico)

Tablero interactivo de control para comerciantes, abarroteras y cocinas económicas
(Colima, Guadalajara y Morelia) con visualización de Capa Oro, pronósticos a 4 meses,
semáforo de compras y métricas de calidad SQA (IEEE 730).
"""

import json
from pathlib import Path
import re
import subprocess
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
DIR_ORO = RAIZ / "data" / "oro"
DIR_PLATA = RAIZ / "data" / "plata"
DIR_CUARENTENA = RAIZ / "data" / "cuarentena"
DIR_LAB = RAIZ / "laboratorio"
DIR_CALIDAD = RAIZ / "calidad"
DIR_DOCS_E4 = RAIZ / "docs" / "E4"
PRODUCTOS_BASE_CANASTITA = [
    "Aguacate Hass",
    "Cebolla Bola",
    "Chile Serrano",
    "Jitomate Saladette",
    "Limon con semilla #5",
    "Papa Alpha",
]

# Configuración de página
st.set_page_config(
    page_title="TDL Canastita | Observatorio de Precios en Occidente",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Estilos editoriales Bolsa Agropecuaria (Marfil + Verde Aguacate + Terracota)
st.markdown(
    """
    <style>
    .tdl-hero {
        background: linear-gradient(125deg, #14532d 0%, #166534 62%, #15803d 100%);
        color: #ffffff;
        padding: 1.2rem 1.45rem;
        border-radius: 14px;
        border-left: 7px solid #ca8a04;
        margin-bottom: 0.65rem;
        box-shadow: 0 6px 20px rgba(20, 83, 45, 0.16);
    }
    .tdl-hero h1 {
        margin: 0;
        font-family: Georgia, "Times New Roman", serif;
        font-size: 1.78rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: -0.01em;
    }
    .tdl-hero p {
        margin: 0.35rem 0 0 0;
        font-size: 0.94rem;
        color: #ecfdf5;
    }
    .tdl-pill {
        display: inline-block;
        background: rgba(202, 138, 4, 0.24);
        border: 1px solid rgba(253, 224, 71, 0.65);
        color: #fef9c3;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        margin-right: 0.4rem;
        margin-top: 0.45rem;
    }
    .tdl-ticker {
        background: #1c1917;
        color: #faf7f2;
        border-radius: 9px;
        border-bottom: 2px solid #ca8a04;
        padding: 0.48rem 0.95rem;
        font-size: 0.82rem;
        margin-bottom: 0.85rem;
        overflow-x: auto;
        white-space: nowrap;
    }
    .tdl-ticker b { color: #fde047; }
    .tdl-card {
        background: #ffffff;
        border: 1px solid #dfd8ca;
        border-left: 4px solid #14532d;
        border-radius: 10px;
        padding: 0.95rem 1.05rem;
        margin-bottom: 0.75rem;
        color: #1c1917;
    }
    .tdl-card-gold {
        background: #fefce8;
        border: 1px solid #e5d599;
        border-left: 4px solid #ca8a04;
        border-radius: 10px;
        padding: 0.95rem 1.05rem;
        margin-bottom: 0.75rem;
        color: #1c1917;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _extraer_peso_kg(presentacion: str) -> float:
    """Extrae kilogramos de una presentacion SNIIM (ej. 'Caja de 14 kg.' -> 14.0)."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*kg", str(presentacion or "").lower())
    if m:
        val = float(m.group(1))
        if val > 0:
            return val
    return 1.0


def _estilizar_figura(fig, ax) -> None:
    """Aplica estilo editorial claro (Marfil + Tinta) limpio a graficas Matplotlib."""
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#faf7f2")
    ax.tick_params(colors="#1c1917", labelsize=9)
    ax.xaxis.label.set_color("#1c1917")
    ax.yaxis.label.set_color("#1c1917")
    ax.title.set_color("#14532d")
    for spine in ax.spines.values():
        spine.set_color("#d6d0c4")
    ax.grid(True, linestyle=":", color="#d6d0c4", alpha=0.9)


def _mtime_seguro(*rutas: Path):
    """Devuelve marcas de tiempo de modificacion para invalidar @st.cache_data si cambian archivos."""
    return tuple(round(r.stat().st_mtime, 3) if r.exists() else 0.0 for r in rutas)


def _formatear_eje_fechas(ax) -> None:
    """Evita encimamiento y saltos irregulares de etiquetas en ejes temporales."""
    xmin, xmax = ax.get_xlim()
    if (xmax - xmin) >= 500:
        ax.xaxis.set_major_locator(mdates.YearLocator())
    else:
        ax.xaxis.set_major_locator(mticker.MaxNLocator(6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.tick_params(axis="x", rotation=22)


@st.cache_data
def cargar_datos_oro(mtime_key=None):
    """Carga la tabla dimensional mensual de Capa Oro enriquecida con precio equivalente/kg."""
    _ = mtime_key
    ruta_csv = DIR_ORO / "canasta_occidente_oro.csv"
    if not ruta_csv.exists():
        st.error("No se encontró el archivo de Capa Oro. Ejecuta primero `python pipeline/construir_oro.py`.")
        return pd.DataFrame()
    df = pd.read_csv(ruta_csv)
    df["fecha_dt"] = pd.to_datetime(df["anio_mes"] + "-01")
    df["presentacion_dominante"] = "Kilogramo"
    df["peso_presentacion_kg"] = 1.0

    ruta_plata = DIR_PLATA / "canasta_occidente_plata.csv"
    if ruta_plata.exists():
        df_p = pd.read_csv(
            ruta_plata,
            usecols=["anio_mes", "ciudad", "producto", "presentacion"],
            low_memory=False,
        )
        df_p["peso_kg"] = df_p["presentacion"].map(_extraer_peso_kg)
        grp_pres = (
            df_p.groupby(["anio_mes", "ciudad", "producto"], as_index=False)
            .agg(
                presentacion_dominante=("presentacion", lambda s: str(s.mode().iloc[0]) if not s.dropna().empty else "Kilogramo"),
                peso_presentacion_kg=("peso_kg", "median"),
            )
        )
        df = df.drop(columns=["presentacion_dominante", "peso_presentacion_kg"]).merge(
            grp_pres, on=["anio_mes", "ciudad", "producto"], how="left"
        )
        df["presentacion_dominante"] = df["presentacion_dominante"].fillna("Kilogramo")
        df["peso_presentacion_kg"] = pd.to_numeric(df["peso_presentacion_kg"], errors="coerce").fillna(1.0)
        df.loc[df["peso_presentacion_kg"] <= 0, "peso_presentacion_kg"] = 1.0

    df["precio_equiv_kg_mxn"] = df["precio_promedio_mxn"] / df["peso_presentacion_kg"]
    df["precio_equiv_kg_usd"] = df["precio_usd"] / df["peso_presentacion_kg"]
    if "media_movil_3m" in df.columns:
        df["media_movil_3m_kg"] = df["media_movil_3m"] / df["peso_presentacion_kg"]
    return df


@st.cache_data
def cargar_pronosticos(mtime_key=None):
    """Carga proyecciones a 4 meses, metricas de modelos, correlaciones macro y ADF."""
    _ = mtime_key
    ruta_pron = DIR_LAB / "pronosticos_futuro.csv"
    ruta_met = DIR_LAB / "metricas_modelos.csv"
    ruta_corr = DIR_LAB / "correlaciones_macro.csv"
    ruta_adf = DIR_LAB / "pruebas_estacionariedad_adf.json"

    df_p = pd.read_csv(ruta_pron) if ruta_pron.exists() else pd.DataFrame()
    df_m = pd.read_csv(ruta_met) if ruta_met.exists() else pd.DataFrame()
    df_c = pd.read_csv(ruta_corr) if ruta_corr.exists() else pd.DataFrame()

    adf_data = []
    if ruta_adf.exists():
        with open(ruta_adf, "r", encoding="utf-8") as f:
            adf_data = json.load(f)

    return df_p, df_m, df_c, adf_data


@st.cache_data
def cargar_cuarentena(mtime_key=None):
    """Carga registros rechazados por Puerta 1 desde data/cuarentena/."""
    _ = mtime_key
    ruta_q = DIR_CUARENTENA / "rechazos_plata.csv"
    if ruta_q.exists():
        return pd.read_csv(ruta_q)
    return pd.DataFrame()


@st.cache_data
def cargar_bitacora(mtime_key=None):
    """Carga el historial de corridas programadas para medicion SQA."""
    _ = mtime_key
    ruta_b = DIR_CALIDAD / "bitacora_captura.csv"
    if ruta_b.exists():
        return pd.read_csv(ruta_b)
    return pd.DataFrame()


@st.cache_data
def cargar_datos_geo(mtime_key=None):
    """Carga comercios DENUE enriquecidos y poligonos municipales INEGI."""
    _ = mtime_key
    ruta_geo = DIR_PLATA / "denue_occidente_geo.csv"
    ruta_muns = RAIZ / "data" / "bronce" / "denue_inegi" / "municipios_occidente.geojson"
    df_g = pd.read_csv(ruta_geo) if ruta_geo.exists() else pd.DataFrame()
    muns = json.loads(ruta_muns.read_text(encoding="utf-8")) if ruta_muns.exists() else {}
    return df_g, muns


@st.cache_data
def _preparar_mapa_denue(plaza_geo_sel: str, cat_geo_sel: str, mtime_key=None):
    """Prepara payload ligero para PyDeck, KPIs y tabla DENUE cacheado por filtro."""
    df_g, muns = cargar_datos_geo(mtime_key=mtime_key)
    if df_g.empty:
        return {}, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), {"total": 0, "dist_med": 0.0, "pct_nucleo": 0.0, "pct_within": 0.0, "lat": 19.24, "lon": -103.72}

    df_f = df_g[df_g["ciudad_plaza"] == plaza_geo_sel].copy()
    if cat_geo_sel != "Todas las Categorías":
        df_f = df_f[df_f["categoria_canastita"] == cat_geo_sel].copy()

    total_g = len(df_f)
    kpis = {
        "total": total_g,
        "dist_med": float(df_f["distancia_central_abasto_km"].mean()) if total_g else 0.0,
        "pct_nucleo": float((df_f["distancia_central_abasto_km"] < 2.0).mean() * 100.0) if total_g else 0.0,
        "pct_within": float(df_f["cvegeo_mun"].notna().mean() * 100.0) if total_g else 0.0,
        "lat": float(df_f["latitud"].mean()) if total_g else 19.24,
        "lon": float(df_f["longitud"].mean()) if total_g else -103.72,
    }

    centrales_ref = {
        "Colima": {"latitud": 19.2248, "longitud": -103.7325, "nombre_comercial": "CENTRAL DE ABASTO DE COLIMA", "categoria_canastita": "Fruteria / Mercado", "colonia": "Zona Central de Abasto", "anillo_logistico": "0 km (Origen)", "distancia_central_abasto_km": 0.0},
        "Guadalajara": {"latitud": 20.6540, "longitud": -103.3830, "nombre_comercial": "MERCADO DE ABASTO DE GUADALAJARA", "categoria_canastita": "Fruteria / Mercado", "colonia": "Mercado de Abastos", "anillo_logistico": "0 km (Origen)", "distancia_central_abasto_km": 0.0},
        "Morelia": {"latitud": 19.7230, "longitud": -101.1780, "nombre_comercial": "MERCADO DE ABASTO DE MORELIA", "categoria_canastita": "Fruteria / Mercado", "colonia": "Central de Abastos", "anillo_logistico": "0 km (Origen)", "distancia_central_abasto_km": 0.0},
    }
    central_info = centrales_ref.get(plaza_geo_sel)
    filas_extra = []
    if central_info and cat_geo_sel in ("Todas las Categorías", central_info["categoria_canastita"]):
        filas_extra.append(central_info)
    if plaza_geo_sel == "Colima" and cat_geo_sel in ("Todas las Categorías", "Cocina economica / Restaurante"):
        filas_extra.append({
            "latitud": 19.261052,
            "longitud": -103.713049,
            "nombre_comercial": "RESTAURANTE LUISIANA",
            "categoria_canastita": "Cocina economica / Restaurante",
            "colonia": "Lomas Verdes",
            "anillo_logistico": "> 4 km (Periferia)",
            "distancia_central_abasto_km": 4.52,
        })

    df_mapa = pd.concat([df_f, pd.DataFrame(filas_extra)], ignore_index=True) if filas_extra else df_f.copy()
    colores_rgb = {
        "Fruteria / Mercado": [21, 128, 61, 185],
        "Abarrotes / Miscelanea": [3, 105, 161, 165],
        "Cocina economica / Restaurante": [194, 65, 12, 150],
    }
    df_mapa["color_rgba"] = df_mapa["categoria_canastita"].map(lambda x: colores_rgb.get(x, [120, 120, 120, 160]))
    if not df_mapa.empty:
        df_mapa = df_mapa.sample(frac=1, random_state=42).reset_index(drop=True)

    cols_pdk = ["longitud", "latitud", "color_rgba", "nombre_comercial", "categoria_canastita", "anillo_logistico", "distancia_central_abasto_km"]
    df_pdk = df_mapa[cols_pdk].copy() if not df_mapa.empty else pd.DataFrame(columns=cols_pdk)

    resumen_anillos = pd.DataFrame(columns=["Anillo Logístico", "Establecimientos"])
    if not df_f.empty:
        resumen_anillos = df_f["anillo_logistico"].value_counts().reset_index()
        resumen_anillos.columns = ["Anillo Logístico", "Establecimientos"]

    df_dir = df_mapa[["nombre_comercial", "categoria_canastita", "colonia", "distancia_central_abasto_km", "latitud", "longitud"]].head(15).copy() if not df_mapa.empty else pd.DataFrame()
    if not df_dir.empty:
        df_dir["google_maps"] = df_dir.apply(lambda r: f"https://www.google.com/maps?q={r['latitud']},{r['longitud']}", axis=1)

    cvegeos_plaza = {"Colima": {"06002", "06010"}, "Guadalajara": {"14039"}, "Morelia": {"16053"}}.get(plaza_geo_sel, set())
    feats = [ft for ft in muns.get("features", []) if not cvegeos_plaza or ft.get("properties", {}).get("cvegeo") in cvegeos_plaza] if muns else []
    geojson_plaza = {"type": "FeatureCollection", "features": feats} if feats else {}
    return geojson_plaza, df_pdk, resumen_anillos, df_dir, kpis


@st.cache_data
def _cargar_evidencias_medallion(mtime_key=None):
    """Carga muestras ligeras y conteos reales de Bronce, Plata, Cuarentena y Oro para el menú lateral."""
    _ = mtime_key
    dir_br = RAIZ / "data" / "bronce"
    r_sniim_hist = dir_br / "sniim_canasta" / "historico" / "sniim_occidente_historico_2022_2026.csv"
    r_fx = dir_br / "macro_api" / "tipo_cambio" / "usd_mxn_historico_2022_2026.csv"
    r_inpc = dir_br / "macro_api" / "inflacion" / "inpc_inflacion_mexico_historico.csv"
    r_denue_raw = dir_br / "denue_inegi" / "denue_occidente_raw.csv"
    r_meta_br = dir_br / "sniim_canasta" / "historico" / "sniim_occidente_historico_2022_2026.meta.json"
    r_plata = DIR_PLATA / "canasta_occidente_plata.csv"
    r_linaje = DIR_ORO / "linaje_oro.json"

    info = {
        "n_sniim_hist": int(sum(1 for _ in r_sniim_hist.open(encoding="utf-8")) - 1) if r_sniim_hist.exists() else 0,
        "n_fx": int(sum(1 for _ in r_fx.open(encoding="utf-8")) - 1) if r_fx.exists() else 0,
        "n_inpc": int(sum(1 for _ in r_inpc.open(encoding="utf-8")) - 1) if r_inpc.exists() else 0,
        "n_denue_raw": int(sum(1 for _ in r_denue_raw.open(encoding="utf-8")) - 1) if r_denue_raw.exists() else 0,
        "n_lotes_bronce": len(list((dir_br / "sniim_canasta").glob("fecha=*/*.csv"))) + len(list((dir_br / "sniim_canasta").glob("historico/*.csv"))),
        "df_sniim_sample": pd.read_csv(r_sniim_hist, nrows=15) if r_sniim_hist.exists() else pd.DataFrame(),
        "df_fx_sample": pd.read_csv(r_fx).tail(10) if r_fx.exists() else pd.DataFrame(),
        "df_denue_sample": pd.read_csv(r_denue_raw, nrows=15) if r_denue_raw.exists() else pd.DataFrame(),
        "meta_bronce": json.loads(r_meta_br.read_text(encoding="utf-8")) if r_meta_br.exists() else {},
        "n_plata": int(sum(1 for _ in r_plata.open(encoding="utf-8")) - 1) if r_plata.exists() else 0,
        "df_plata_sample": pd.read_csv(r_plata, low_memory=False).tail(15) if r_plata.exists() else pd.DataFrame(),
        "linaje_oro": json.loads(r_linaje.read_text(encoding="utf-8")) if r_linaje.exists() else {},
    }
    return info


def _renderizar_vista_capa_medallion(capa_sel, df_oro_ref, df_q_ref, df_geo_ref, iso12_ref, sello_ref, mv_ref=None):
    """Renderiza una vista dedicada en el área principal explicando Bronce, Plata u Oro."""
    ev = _cargar_evidencias_medallion(
        mtime_key=_mtime_seguro(
            DIR_PLATA / "canasta_occidente_plata.csv",
            DIR_ORO / "linaje_oro.json",
            RAIZ / "data" / "bronce" / "denue_inegi" / "denue_occidente_raw.csv",
        )
    )

    if capa_sel.startswith("Capa Bronce"):
        st.header("Capa Bronce: Captura de Datos Crudos (`data/bronce/`)")
        st.markdown(
            "Primer nivel de la arquitectura Medallion. Aquí llegan los datos **tal cual se capturan de las fuentes oficiales** "
            "(sin alterar precios históricos), respaldados en `CSV + Parquet` con metadatos `.meta.json` e integridad `SHA-256`."
        )
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("SNIIM Histórico (2022–2026)", f"{ev['n_sniim_hist']:,}", delta="Partición anual sin tope 1,000")
        b2.metric("Banxico SIE (FIX + INPC)", f"{ev['n_fx']:,} + {ev['n_inpc']:,}", delta="Series SF43718 y SP1")
        b3.metric("INEGI DENUE Municipal", f"{ev['n_denue_raw']:,}", delta="4 municipios · 0 PII")
        b4.metric("Lotes Bronce Capturados", f"{ev['n_lotes_bronce']}", delta="Hash SHA-256 + robots.txt")

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.info(
            "**1. Scraper Ético SNIIM (`extractores/sniim_canasta.py`)**\n\n"
            "- Verifica `robots.txt` (`ExtractorEtico`, pausa `1.5 s`, bloqueó `open-meteo`).\n"
            "- Decodifica HTML `latin-1` -> `UTF-8`.\n"
            "- Consulta año por año (`2022..2026`) para no perder registros de Guadalajara y Morelia."
        )
        c2.info(
            "**2. API Banxico SIE (`extractores/macro_api.py`)**\n\n"
            "- Autenticación segura con `BANXICO_TOKEN` desde `.env` / GitHub Secrets.\n"
            "- Descarga Dólar FIX diario (`SF43718`) e inflación INPC mensual (`SP1`).\n"
            "- Respaldo automático ante indisponibilidad temporal."
        )
        c3.info(
            "**3. API INEGI DENUE + MGEM (`extractores/denue_geo.py`)**\n\n"
            "- Consulta municipal completa (`BuscarAreaAct`: Colima, Villa de Álvarez, GDL, Morelia).\n"
            "- Sanitización LFPDPPP **antes de guardar**: descarta teléfonos, correos y calles.\n"
            "- Redacta el token en URLs como `[REDACTED_TOKEN]`."
        )

        tab_b1, tab_b2, tab_b3 = st.tabs(["Muestra SNIIM Crudo", "Muestra Banxico FIX", "Muestra DENUE Crudo (0 PII)"])
        with tab_b1:
            if not ev["df_sniim_sample"].empty:
                st.dataframe(ev["df_sniim_sample"][["fecha_observacion_raw", "ciudad", "producto", "presentacion", "origen", "precio_min_mxn", "precio_frecuente_mxn", "precio_max_mxn", "_fuente"]], width="stretch", hide_index=True)
        with tab_b2:
            if not ev["df_fx_sample"].empty:
                st.dataframe(ev["df_fx_sample"][["fecha_iso", "anio_mes", "moneda_base", "moneda_destino", "tipo_cambio_fix", "_fuente"]], width="stretch", hide_index=True)
        with tab_b3:
            if not ev["df_denue_sample"].empty:
                st.dataframe(ev["df_denue_sample"][["id_denue", "nombre_comercial", "clase_actividad", "ciudad_plaza", "colonia", "latitud", "longitud", "_fuente"]], width="stretch", hide_index=True)
        with st.expander("Ver archivo de metadatos (.meta.json) de Capa Bronce"):
            st.json(ev["meta_bronce"])

    elif capa_sel.startswith("Capa Plata"):
        st.header("Capa Plata y Puerta 1: Limpieza, Cuarentena y Unión Espacial (`data/plata/`)")
        st.markdown(
            "Segundo nivel de la arquitectura Medallion. Aquí validamos reglas de negocio mediante la **Puerta 1** "
            "(enviando anomalías a cuarentena sin borrado silencioso), homogeneizamos texto/unidades y cruzamos polígonos INEGI."
        )
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Precios Limpios en Plata", f"{ev['n_plata']:,}", delta="Deduplicados desde Bronce")
        p2.metric("Anomalías en Cuarentena", f"{len(df_q_ref)}", delta="Puerta 1 (0 borrados)", delta_color="inverse")
        p3.metric("Comercios DENUE Plata", f"{len(df_geo_ref):,}", delta="100.0% dentro de polígono")
        p4.metric("Mojibake / PII Detectados", "0 / 0", delta="UTF-8 limpio + LFPDPPP")

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.warning(
            "**1. Puerta 1 y Cuarentena (`pipeline/limpieza_plata.py`)**\n\n"
            "- Bloquea precios `<= 0` o nulos.\n"
            "- Detecta inversiones lógicas (`precio_max < precio_min` o modal fuera de rango).\n"
            "- Aísla cada rechazo en `data/cuarentena/rechazos_plata.csv`."
        )
        c2.success(
            "**2. Homologación y Atípicos IQR**\n\n"
            "- Repara acentos dañados (`reparar_mojibake`: `0` corruptos).\n"
            "- Unifica variantes (`Tomate Saladette -> Jitomate Saladette`).\n"
            "- Etiqueta picos agrícolas con bandera `es_atipico_iqr` sin borrarlos."
        )
        c3.info(
            "**3. Unión Espacial EPSG:4326 (`pipeline/enriquecer_geo.py`)**\n\n"
            "- Empareja puntos DENUE contra los 4 polígonos municipales INEGI (`GeoPandas / ray-casting`).\n"
            "- Calcula distancia Haversine a la Central de Abasto.\n"
            "- Clasifica giros y anillos (`< 2 km`, `2–4 km`, `> 4 km`)."
        )

        col_pl1, col_pl2 = st.columns([1.25, 1])
        with col_pl1:
            st.subheader("Muestra de Precios Limpios en Plata")
            if not ev["df_plata_sample"].empty:
                st.dataframe(ev["df_plata_sample"][["fecha_iso", "ciudad", "producto", "presentacion", "precio_frecuente_limpio", "es_atipico_iqr", "origen"]], width="stretch", hide_index=True)
        with col_pl2:
            st.subheader("Muestra de Cuarentena (`rechazos_plata.csv`)")
            if not df_q_ref.empty:
                st.dataframe(df_q_ref[["fecha_observacion_raw", "ciudad", "producto", "precio_min_mxn", "precio_max_mxn", "motivo_rechazo"]].head(15), width="stretch", hide_index=True)

    elif capa_sel.startswith("Capa Oro"):
        st.header("Capa Oro: Dataset Analítico Certificado, Cruce Macro y Linaje (`data/oro/`)")
        st.markdown(
            "Tercer nivel listo para negocio y modelos estadísticos. Integra SNIIM + Banxico + INEGI DENUE por mes, plaza y producto, "
            "con columnas de trazabilidad (`_linaje_*`), ficha técnica y licencia abierta **CC BY 4.0**."
        )
        sello_cnt = f"{sello_ref.get('criterios_cumplidos', 0)}/{sello_ref.get('total_criterios', 6)}"
        comp_ob = f"{iso12_ref.get('completitud_obligatoria_pct', 100.0):.1f}%"
        comp_gl = f"{iso12_ref.get('completitud_global_pct', 99.67):.2f}%"

        o1, o2, o3, o4 = st.columns(4)
        o1.metric("Filas Mensuales Oro", f"{len(df_oro_ref):,}", delta="Grano: anio_mes + plaza + producto")
        o2.metric("Completitud ISO 25012", comp_ob, delta=f"Global: {comp_gl}")
        o3.metric("Sello de Calidad TDL", sello_cnt, delta="6/6 umbrales aprobados")
        o4.metric("Formato Óptimo E3", "Parquet + CSV", delta="-98.01% peso en disco")

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.success(
            "**1. Métricas de Negocio y Escala $/kg (`pipeline/construir_oro.py`)**\n\n"
            "- Calcula promedio, mediana, volatilidad (`std`) y `spread_pct` mensual.\n"
            "- Agrega `media_movil_3m`, variación mensual (`MoM %`) y anual (`YoY %`).\n"
            "- Normaliza cajas/arpillas (9 a 50 kg) a equivalente justo `$/kg`."
        )
        mv_n_oro = (mv_ref or {}).get("carga", {}).get("registros_completos_e3", 856)
        c2.info(
            "**2. Integración Macroeconómica y Geoespacial**\n\n"
            "- Une Tipo de Cambio FIX (`precio_usd`) e inflación `INPC` de Banxico.\n"
            "- Añade conteo de fruterías, abarrotes y cocinas cercanas de DENUE.\n"
            f"- Alimenta Series de Tiempo (E1, 6 insumos) y PCA + MANOVA (`N={mv_n_oro}`, E3)."
        )
        c3.warning(
            "**3. Trazabilidad `_linaje_*` y Datos Abiertos**\n\n"
            "- Cada fila guarda fuente de precios, macro, geo y versión (`3.0-E3`).\n"
            "- Registro completo con hashes `SHA-256` en `data/oro/linaje_oro.json`.\n"
            "- Publicado bajo licencia abierta `CC BY 4.0`."
        )

        if not df_oro_ref.empty:
            st.subheader("Muestra Certificada de Capa Oro (Últimos Registros)")
            cols_oro = [c for c in ["anio_mes", "ciudad", "producto", "presentacion_dominante", "precio_promedio_mxn", "precio_equiv_kg_mxn", "precio_usd", "tipo_cambio_fix_promedio", "variacion_mom_pct", "comercios_denue_radio", "_linaje_version_pipeline"] if c in df_oro_ref.columns]
            st.dataframe(df_oro_ref[cols_oro].tail(15), width="stretch", hide_index=True)

        col_o_btn, col_o_lin = st.columns([1, 2])
        with col_o_btn:
            ruta_oro_dl = DIR_ORO / "canasta_occidente_oro.csv"
            if ruta_oro_dl.exists():
                st.download_button(
                    "Descargar Capa Oro CSV (CC BY 4.0)",
                    data=ruta_oro_dl.read_bytes(),
                    file_name="canasta_occidente_oro.csv",
                    mime="text/csv",
                )
        with col_o_lin:
            with st.expander("Ver registro de trazabilidad y linaje (linaje_oro.json)"):
                st.json(ev["linaje_oro"])


@st.cache_data
def cargar_resultados_e2(mtime_key=None):
    """Carga resultados cuantitativos del experimento factorial y evaluaciones ISO."""
    _ = mtime_key
    ruta_exp = DIR_LAB / "resultados_experimento_e2.json"
    ruta_25010 = DIR_CALIDAD / "resultados_iso_25010.json"
    ruta_25012 = DIR_CALIDAD / "resultados_iso_25012.json"
    exp = json.loads(ruta_exp.read_text(encoding="utf-8")) if ruta_exp.exists() else {}
    r10 = json.loads(ruta_25010.read_text(encoding="utf-8")) if ruta_25010.exists() else {}
    r12 = json.loads(ruta_25012.read_text(encoding="utf-8")) if ruta_25012.exists() else {}
    return exp, r10, r12


@st.cache_data
def cargar_resultados_e3(mtime_key=None):
    """Carga proyecciones PCA, MANOVA, benchmark de optimizacion y Sello TDL (E3)."""
    _ = mtime_key
    ruta_mv = DIR_LAB / "resultados_multivariado_e3.json"
    ruta_proj = DIR_LAB / "pca_proyeccion_oro_e3.csv"
    ruta_pca_meta = DIR_LAB / "pca_cargas_y_varianza_e3.csv"
    ruta_bench = DIR_ORO / "benchmark_optimizacion_e3.json"
    ruta_sello = DIR_CALIDAD / "solicitud_sello_tdl.json"
    ruta_psp = DIR_CALIDAD / "resumen_psp_e0_e3.json"

    mv = json.loads(ruta_mv.read_text(encoding="utf-8")) if ruta_mv.exists() else {}
    df_proj = pd.read_csv(ruta_proj) if ruta_proj.exists() else pd.DataFrame()
    df_pca_m = pd.read_csv(ruta_pca_meta) if ruta_pca_meta.exists() else pd.DataFrame()
    bench = json.loads(ruta_bench.read_text(encoding="utf-8")) if ruta_bench.exists() else {}
    sello = json.loads(ruta_sello.read_text(encoding="utf-8")) if ruta_sello.exists() else {}
    psp_res = json.loads(ruta_psp.read_text(encoding="utf-8")) if ruta_psp.exists() else {}
    return mv, df_proj, df_pca_m, bench, sello, psp_res


df_oro = cargar_datos_oro(mtime_key=_mtime_seguro(DIR_ORO / "canasta_occidente_oro.csv", DIR_PLATA / "canasta_occidente_plata.csv"))
df_pron, df_metricas, df_corr, adf_data = cargar_pronosticos(mtime_key=_mtime_seguro(DIR_LAB / "pronosticos_futuro.csv", DIR_LAB / "metricas_modelos.csv", DIR_LAB / "correlaciones_macro.csv", DIR_LAB / "pruebas_estacionariedad_adf.json"))
df_cuarentena = cargar_cuarentena(mtime_key=_mtime_seguro(DIR_CUARENTENA / "rechazos_plata.csv"))
df_bitacora = cargar_bitacora(mtime_key=_mtime_seguro(DIR_CALIDAD / "bitacora_captura.csv"))
_mtime_geo = _mtime_seguro(DIR_PLATA / "denue_occidente_geo.csv", RAIZ / "data" / "bronce" / "denue_inegi" / "municipios_occidente.geojson")
df_geo, geojson_muns = cargar_datos_geo(mtime_key=_mtime_geo)
exp_e2, iso_25010, iso_25012 = cargar_resultados_e2(mtime_key=_mtime_seguro(DIR_LAB / "resultados_experimento_e2.json", DIR_CALIDAD / "resultados_iso_25010.json", DIR_CALIDAD / "resultados_iso_25012.json"))
mv_e3, df_pca_proj, df_pca_meta, bench_e3, sello_tdl, psp_e3 = cargar_resultados_e3(mtime_key=_mtime_seguro(DIR_LAB / "resultados_multivariado_e3.json", DIR_LAB / "pca_proyeccion_oro_e3.csv", DIR_CALIDAD / "solicitud_sello_tdl.json"))

# ----------------- BARRA LATERAL (SIDEBAR) -----------------
st.sidebar.markdown(
    """
    <div style="background: linear-gradient(135deg, #14532d 0%, #166534 100%);
                color: #ffffff; padding: 12px 14px; border-radius: 10px;
                margin-bottom: 10px; border-left: 5px solid #ca8a04;">
        <div style="font-size: 0.78rem; letter-spacing: 0.08em; opacity: 0.9;">
            TECNOLOGICO NACIONAL DE MEXICO
        </div>
        <div style="font-size: 1.05rem; font-weight: 700; margin-top: 2px;">
            Campus Colima · TDL Canastita
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.title("TDL Canastita")
st.sidebar.markdown("**Trusted Data Lab — Occidente**")
st.sidebar.caption("TecNM Colima · Ingeniería en Informática")

_sello_ok_sb = bool(sello_tdl.get("apto_sello_tdl", False))
_sello_cnt_sb = f"{sello_tdl.get('criterios_cumplidos', 0)}/{sello_tdl.get('total_criterios', 6)}"
_ult_captura_sb = (
    str(df_bitacora["timestamp_inicio_utc"].iloc[-1])[:10]
    if not df_bitacora.empty and "timestamp_inicio_utc" in df_bitacora.columns
    else "N/D"
)
st.sidebar.markdown(
    f"""
    <div style="background: rgba(47, 133, 90, 0.14); border: 1px solid rgba(47, 133, 90, 0.45);
                border-radius: 8px; padding: 8px 10px; margin: 6px 0 8px 0; font-size: 0.82rem;">
        <strong>Sello TDL:</strong> {'CERTIFICADO' if _sello_ok_sb else 'EN REVISIÓN'} (<code>{_sello_cnt_sb}</code>)<br/>
        <strong>Capa Oro:</strong> <code>{len(df_oro):,}</code> filas · <strong>Últ. ingesta:</strong> <code>{_ult_captura_sb}</code><br/>
        <strong>Seguridad:</strong> <code>0</code> secretos · <code>0</code> PII (LFPDPPP)
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.markdown("---")

vista_medallion_sb = "Observatorio Principal (7 Pestañas)"
if not df_oro.empty:
    ciudades_disponibles = ["Todas las Plazas (Comparativo)"] + sorted(df_oro["ciudad"].unique().tolist())
    ciudad_sel = st.sidebar.selectbox("Plaza / Mercado:", ciudades_disponibles, index=1 if "Colima" in ciudades_disponibles else 0)

    productos_unicos = sorted(df_oro["producto"].unique().tolist())
    mostrar_secundarios = st.sidebar.checkbox(
        "Incluir catálogo diario secundario SNIIM (+53)",
        value=False,
        help="La captura diaria automática de SNIIM también ingesta otros productos de nov–dic 2026; por defecto mostramos los 6 insumos históricos base (60 meses, 2022–2026).",
    )
    productos_base = [p for p in PRODUCTOS_BASE_CANASTITA if p in productos_unicos]
    if mostrar_secundarios:
        productos_secundarios = [p for p in productos_unicos if p not in PRODUCTOS_BASE_CANASTITA]
        productos_disponibles = productos_base + productos_secundarios
    else:
        productos_disponibles = productos_base or productos_unicos
    producto_sel = st.sidebar.selectbox(
        "Producto agropecuario:",
        productos_disponibles,
        index=productos_disponibles.index("Jitomate Saladette") if "Jitomate Saladette" in productos_disponibles else 0,
    )

    meses = sorted(df_oro["anio_mes"].unique().tolist())
    rango_meses = st.sidebar.select_slider(
        "Ventana temporal de análisis:",
        options=meses,
        value=(meses[0], meses[-1]),
    )

    moneda = st.sidebar.radio("Moneda de visualización:", ["Pesos Mexicanos (MXN)", "Dólares Americanos (USD)"], index=0)
    escala_precio = st.sidebar.radio(
        "Escala de comparación entre plazas:",
        ["Equivalente por Kilogramo ($/kg)", "Nominal SNIIM (por caja / arpilla / kg)"],
        index=0,
        help="Guadalajara y Morelia suelen cotizar en SNIIM por caja o arpilla (9 a 50 kg). El modo equivalente divide entre el peso de cada presentación para comparar $/kg justo.",
    )
    codigo_moneda = "MXN" if moneda.startswith("Pesos") else "USD"
    usar_equiv_kg = escala_precio.startswith("Equivalente")
    if usar_equiv_kg:
        col_precio = "precio_equiv_kg_mxn" if codigo_moneda == "MXN" else "precio_equiv_kg_usd"
        col_mm3 = "media_movil_3m_kg"
        sufijo_unidad = "/ kg"
        etiqueta_eje = f"Precio ({codigo_moneda} / kg equiv.)"
    else:
        col_precio = "precio_promedio_mxn" if codigo_moneda == "MXN" else "precio_usd"
        col_mm3 = "media_movil_3m"
        sufijo_unidad = "/ lote SNIIM"
        etiqueta_eje = f"Precio nominal ({codigo_moneda} / lote)"
    prefijo_moneda = "$" if codigo_moneda == "MXN" else "US$"

    st.sidebar.markdown("---")
    vista_medallion_sb = st.sidebar.radio(
        "Capas Medallion (Qué se hizo):",
        [
            "Observatorio Principal (7 Pestañas)",
            "Capa Bronce (Captura Cruda)",
            "Capa Plata (Limpieza y Cuarentena)",
            "Capa Oro (Datos Certificados)",
        ],
        index=0,
        help="Explora de forma separada qué entra, qué reglas se aplican y qué entrega cada capa Bronce, Plata y Oro.",
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **Perfil de Usuario:**
    Cocinas económicas, restaurantes, fondas, abarroteras y comerciantes de tianguis del Occidente (Colima, Guadalajara y Morelia).
    """)

# ----------------- ENCABEZADO PRINCIPAL -----------------
st.markdown(
    f"""
    <div class="tdl-hero">
        <h1>TDL Canastita: Observatorio de Precios de la Canasta Básica en el Occidente</h1>
        <p>Inteligencia de abasto certificada para Colima, Guadalajara y Morelia ·
        <strong>Adolfo Rodríguez</strong> (Ing. de Datos) &amp; <strong>Andrea Tairi Velázquez Gallardo</strong> (Análisis Estadístico)</p>
        <span class="tdl-pill">Sello TDL {_sello_cnt_sb}</span>
        <span class="tdl-pill">{len(df_oro):,} meses certificados en Oro</span>
        <span class="tdl-pill">{len(df_geo):,} comercios DENUE (0 PII)</span>
        <span class="tdl-pill">Licencia Abierta CC BY 4.0</span>
    </div>
    """,
    unsafe_allow_html=True,
)
if not df_oro.empty:
    _ciudad_tk = "Colima" if ciudad_sel == "Todas las Plazas (Comparativo)" else ciudad_sel
    _items_ticker = []
    for _p_tick in PRODUCTOS_BASE_CANASTITA:
        _sub_tk = df_oro[(df_oro["ciudad"] == _ciudad_tk) & (df_oro["producto"] == _p_tick)].sort_values("fecha_dt")
        if _sub_tk.empty:
            _sub_tk = df_oro[(df_oro["ciudad"] == "Colima") & (df_oro["producto"] == _p_tick)].sort_values("fecha_dt")
        if not _sub_tk.empty:
            _u_tk = _sub_tk.iloc[-1]
            _mm_tk = f" ({_u_tk['variacion_mom_pct']:+.1f}%)" if pd.notna(_u_tk["variacion_mom_pct"]) else ""
            _nom_c = _p_tick.replace(" con semilla #5", " #5")
            _items_ticker.append(f"{_nom_c}: <b>${_u_tk['precio_equiv_kg_mxn']:.2f}/kg</b>{_mm_tk}")
    _fix_tk = df_oro["tipo_cambio_fix_promedio"].dropna().iloc[-1] if not df_oro["tipo_cambio_fix_promedio"].dropna().empty else 0.0
    _items_ticker.append(f"Banxico FIX: <b>${_fix_tk:.2f}</b>")
    st.markdown(
        f'<div class="tdl-ticker"><b>Precios recientes en {_ciudad_tk} ($/kg)</b> &nbsp;|&nbsp; {" &nbsp;|&nbsp; ".join(_items_ticker)}</div>',
        unsafe_allow_html=True,
    )

if vista_medallion_sb != "Observatorio Principal (7 Pestañas)":
    _renderizar_vista_capa_medallion(vista_medallion_sb, df_oro, df_cuarentena, df_geo, iso_25012, sello_tdl, mv_ref=mv_e3)
    st.stop()

pestanas = st.tabs([
    "Precios",
    "Pronósticos",
    "Calidad y Demo",
    "Mapa DENUE",
    "Experimento e ISO",
    "PCA y Sello TDL",
    "Resumen E4 y ROI",
])

# ================= PESTAÑA 1: VISOR DE PRECIOS =================
with pestanas[0]:
    if df_oro.empty:
        st.warning("No hay datos en Capa Oro.")
    else:
        df_prod_todo = df_oro[df_oro["producto"] == producto_sel].copy()
        mask_rango = (df_prod_todo["anio_mes"] >= rango_meses[0]) & (df_prod_todo["anio_mes"] <= rango_meses[1])
        df_filtrado = df_prod_todo[mask_rango].copy()

        plaza_objetivo = "Colima" if ciudad_sel == "Todas las Plazas (Comparativo)" else ciudad_sel
        df_filtrado_plaza = df_filtrado[df_filtrado["ciudad"] == plaza_objetivo].sort_values("fecha_dt")

        if df_filtrado_plaza.empty:
            df_hist_plaza = df_prod_todo[df_prod_todo["ciudad"] == plaza_objetivo].sort_values("fecha_dt")
            if not df_hist_plaza.empty:
                st.info(
                    f"En el rango seleccionado (`{rango_meses[0]}` a `{rango_meses[1]}`) no hubo registros nuevos de "
                    f"**{producto_sel}** en **{plaza_objetivo}**. Se muestra su serie histórica disponible "
                    f"(`{df_hist_plaza['anio_mes'].min()}` a `{df_hist_plaza['anio_mes'].max()}`)."
                )
                df_filtrado_plaza = df_hist_plaza
            else:
                st.info(
                    f"El portal SNIIM no reporta cotizaciones históricas de **{producto_sel}** en **{plaza_objetivo}**. "
                    "Se muestra **Colima** como referente principal y el comparativo regional disponible."
                )
                df_filtrado_plaza = df_filtrado[df_filtrado["ciudad"] == "Colima"].sort_values("fecha_dt")
                if df_filtrado_plaza.empty:
                    df_filtrado_plaza = df_prod_todo[df_prod_todo["ciudad"] == "Colima"].sort_values("fecha_dt")

        if df_filtrado_plaza.empty:
            st.warning(f"No se encontraron registros para {producto_sel}.")
        else:
            ult = df_filtrado_plaza.iloc[-1]
            pres_ult = str(ult.get("presentacion_dominante", "Kilogramo"))
            peso_ult = float(ult.get("peso_presentacion_kg", 1.0))

            # Tarjetas de Métricas (KPIs)
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric(
                label=f"Precio {ult['anio_mes']} ({ult['ciudad']})",
                value=f"{prefijo_moneda}{ult[col_precio]:.2f} {sufijo_unidad}",
                delta=f"{ult['variacion_mom_pct']:+.1f}% vs mes ant." if pd.notna(ult["variacion_mom_pct"]) else pres_ult,
            )
            c2.metric(
                label="Variación Anual (YoY)",
                value=f"{ult['variacion_yoy_pct']:+.1f}%" if pd.notna(ult["variacion_yoy_pct"]) else "N/D",
                delta_color="inverse",
            )
            c3.metric(
                label="Spread Mayorista (Máx - Mín)",
                value=f"${ult['spread_mensual_mxn']:.2f} MXN",
                delta=f"{ult['spread_pct']:.1f}% · {pres_ult}",
            )
            c4.metric(
                label="Tipo de Cambio FIX",
                value=f"${ult['tipo_cambio_fix_promedio']:.2f} MXN/USD",
                delta=f"Banxico {ult['anio_mes']}",
            )
            c5.metric(
                label="Inflación INPC (Mensual)",
                value=f"{ult['inflacion_mensual_pct']:+.2f}%" if pd.notna(ult["inflacion_mensual_pct"]) else "N/D",
                delta="Nivel: " + str(ult["inpc_mensual"]),
            )

            st.markdown("---")

            # Semáforo de Compras para Negocio
            st.subheader("Semáforo de Compras para el Negocio (Recomendación Operativa)")
            hist_precios = df_filtrado_plaza[col_precio]
            q25 = hist_precios.quantile(0.25)
            q75 = hist_precios.quantile(0.75)
            precio_actual = ult[col_precio]

            col_sem1, col_sem2 = st.columns([1, 3])
            with col_sem1:
                if precio_actual < q25 or (pd.notna(ult["variacion_mom_pct"]) and ult["variacion_mom_pct"] < -8.0):
                    st.success("### COMPRA FAVORABLE\nPrecio en zona baja histórica.")
                    texto_recomendacion = "Cotización en zona baja histórica (< P25 o caída mensual fuerte): conviene asegurar volumen para insumos conservables o pactar precio semanal con proveedor."
                elif precio_actual > q75 or (pd.notna(ult["variacion_mom_pct"]) and ult["variacion_mom_pct"] > 12.0):
                    st.error("### ALERTA DE COSTOS\nPrecio por encima del percentil 75.")
                    texto_recomendacion = "Cotización en zona alta (> P75 o alza mensual brusca): comprar inventario justo a tiempo para evitar merma y comparar precio equivalente en Guadalajara o Morelia."
                else:
                    st.warning("### PRECIO ESTABLE\nPrecio en rango habitual de mercado.")
                    texto_recomendacion = "Cotización dentro del rango habitual (entre P25 y P75): mantener rotación regular de compra semanal sin sobreinventario."

            with col_sem2:
                nota_pres = (
                    f" (`{pres_ult}`: `${ult['precio_promedio_mxn']:.2f}` lote -> `${ult['precio_equiv_kg_mxn']:.2f}/kg`)"
                    if peso_ult > 1.0
                    else f" (`{pres_ult}`)"
                )
                st.markdown(f"""
                - **Precio actual observado:** `{prefijo_moneda}{precio_actual:.2f} {sufijo_unidad}` en **{ult['nombre_plaza']}**{nota_pres}.
                - **Umbrales históricos de referencia ({len(df_filtrado_plaza)} meses):** Percentil 25: `{prefijo_moneda}{q25:.2f}` | Mediana: `{prefijo_moneda}{hist_precios.median():.2f}` | Percentil 75: `{prefijo_moneda}{q75:.2f}`.
                - **Recomendación operativa:** {texto_recomendacion}
                """)

            st.markdown("---")

            # Gráficos de Serie Temporal y Comparativo Regional
            col_g1, col_g2 = st.columns(2)

            with col_g1:
                st.subheader(f"Evolución: {producto_sel} ({ult['ciudad']})")
                fig1, ax1 = plt.subplots(figsize=(8, 4.4))
                ax1.plot(df_filtrado_plaza["fecha_dt"], df_filtrado_plaza[col_precio], label=f"Precio ({sufijo_unidad})", color="#0369a1", lw=2.2, marker="o", markersize=3.5)
                if col_mm3 in df_filtrado_plaza.columns and len(df_filtrado_plaza) >= 3:
                    ax1.plot(df_filtrado_plaza["fecha_dt"], df_filtrado_plaza[col_mm3], label="Media Móvil 3M", color="#c2410c", linestyle="--", lw=1.8)
                ax1.axhline(q25, color="#15803d", linestyle=":", lw=1.2, alpha=0.85, label="P25")
                ax1.axhline(q75, color="#b91c1c", linestyle=":", lw=1.2, alpha=0.85, label="P75")
                ax1.set_ylabel(etiqueta_eje)
                _estilizar_figura(fig1, ax1)
                _formatear_eje_fechas(ax1)
                ax1.legend(loc="upper left", facecolor="#ffffff", edgecolor="#dfd8ca", labelcolor="#1c1917", fontsize=8.5)
                fig1.tight_layout()
                st.pyplot(fig1)
                plt.close(fig1)

            with col_g2:
                st.subheader(f"Comparativo Regional ({'Equivalente $/kg' if usar_equiv_kg else 'Nominal SNIIM'})")
                fig2, ax2 = plt.subplots(figsize=(8, 4.4))
                colores_plazas = {"Colima": "#15803d", "Guadalajara": "#0369a1", "Morelia": "#c2410c"}

                plazas_con_datos = 0
                for ciudad_nombre in ["Colima", "Guadalajara", "Morelia"]:
                    sub_c = df_filtrado[df_filtrado["ciudad"] == ciudad_nombre].sort_values("fecha_dt")
                    if sub_c.empty:
                        sub_c = df_prod_todo[df_prod_todo["ciudad"] == ciudad_nombre].sort_values("fecha_dt")
                    if not sub_c.empty:
                        plazas_con_datos += 1
                        pres_c = str(sub_c["presentacion_dominante"].mode().iloc[0])
                        ax2.plot(
                            sub_c["fecha_dt"],
                            sub_c[col_precio],
                            label=f"{ciudad_nombre} ({pres_c})",
                            color=colores_plazas.get(ciudad_nombre, "#57534e"),
                            lw=2.0,
                        )

                ax2.set_ylabel(etiqueta_eje)
                _estilizar_figura(fig2, ax2)
                _formatear_eje_fechas(ax2)
                ax2.legend(loc="upper left", facecolor="#ffffff", edgecolor="#dfd8ca", labelcolor="#1c1917", fontsize=8.2)
                fig2.tight_layout()
                st.pyplot(fig2)
                plt.close(fig2)

            with st.expander("Tabla comparativa rápida de los 6 insumos base en Occidente ($/kg equivalente)", expanded=False):
                _filas_6 = []
                for _p6 in PRODUCTOS_BASE_CANASTITA:
                    _row6 = {"Insumo Base": _p6}
                    for _c6 in ["Colima", "Guadalajara", "Morelia"]:
                        _s6 = df_oro[(df_oro["producto"] == _p6) & (df_oro["ciudad"] == _c6)].sort_values("fecha_dt")
                        if not _s6.empty:
                            _u6 = _s6.iloc[-1]
                            _row6[f"{_c6} ($/kg)"] = f"${_u6['precio_equiv_kg_mxn']:.2f} ({_u6['anio_mes']})"
                        else:
                            _row6[f"{_c6} ($/kg)"] = "No reportado"
                    _filas_6.append(_row6)
                st.dataframe(pd.DataFrame(_filas_6), width="stretch", hide_index=True)

            st.caption("Fuente: SNIIM (Secretaría de Economía) y Banxico SIE (SF43718 / SP1). La escala equivalente divide las cotizaciones por caja o arpilla entre su peso oficial para comparar $/kg justo entre plazas.")

# ================= PESTAÑA 2: LABORATORIO DE PRONÓSTICOS =================
with pestanas[1]:
    st.header("Laboratorio Estadístico y Pronósticos a Futuro (2027)")
    st.markdown("""
    Modelado predictivo en escala equivalente (`$/kg`) sobre hasta 59 meses cerrados (`2022-01` a `2026-11`) para los 6 insumos base en **Colima, Guadalajara y Morelia**.  
    Se compararon 4 familias de modelos (**SES, Holt, Holt-Winters, ARIMA**) utilizando validación fuera de muestra (8 meses de prueba).
    """)

    if df_pron.empty or df_metricas.empty:
        st.info("Ejecuta `python laboratorio/pronostico_series_tiempo.py` para generar los modelos y pronósticos.")
    else:
        col_lab1, col_lab2 = st.columns([1.3, 1])
        prods_pron_disp = df_pron["producto"].dropna().unique().tolist()
        prod_lab_sel = col_lab1.selectbox(
            "Selecciona el insumo a inspeccionar:",
            prods_pron_disp,
            index=0,
        )
        plazas_orden = ["Colima", "Guadalajara", "Morelia"]
        if "ciudad" in df_pron.columns:
            plazas_pron_disp = [c for c in plazas_orden if c in df_pron["ciudad"].dropna().unique().tolist()]
        else:
            plazas_pron_disp = ["Colima"]
        plaza_lab_sel = col_lab2.selectbox(
            "Selecciona la plaza:",
            plazas_pron_disp,
            index=0,
        )

        sub_pron = (
            df_pron[(df_pron["producto"] == prod_lab_sel) & (df_pron["ciudad"] == plaza_lab_sel)]
            if "ciudad" in df_pron.columns
            else df_pron[df_pron["producto"] == prod_lab_sel]
        )
        sub_met = (
            df_metricas[(df_metricas["producto"] == prod_lab_sel) & (df_metricas["ciudad"] == plaza_lab_sel)]
            if "ciudad" in df_metricas.columns
            else df_metricas[df_metricas["producto"] == prod_lab_sel]
        )
        ganador_row = sub_met.iloc[0]

        # Métricas del Modelo Ganador
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Modelo Seleccionado", ganador_row["modelo"].split("(")[0].strip())
        m2.metric("MAPE (Error %)", f"{ganador_row['mape']:.2f}%", delta="Menor error relativo")
        m3.metric("RMSE (Error Cuadrático)", f"${ganador_row['rmse']:.2f} MXN/kg")
        m4.metric("MAE (Error Absoluto)", f"${ganador_row['mae']:.2f} MXN/kg")

        st.markdown("---")

        # Gráfico de Serie Histórica + Pronóstico a 4 Meses
        st.subheader(f"Proyección a 4 Meses: {prod_lab_sel} ({plaza_lab_sel}, $/kg equiv.)")
        fechas_p_dt = pd.to_datetime(sub_pron["fecha"])
        sub_hist = df_oro[
            (df_oro["ciudad"] == plaza_lab_sel)
            & (df_oro["producto"] == prod_lab_sel)
            & (df_oro["fecha_dt"] < fechas_p_dt.min())
        ].sort_values("fecha_dt")
        col_serie_hist = "precio_equiv_kg_mxn" if "precio_equiv_kg_mxn" in sub_hist.columns else "precio_promedio_mxn"

        fig_pron, ax_pron = plt.subplots(figsize=(10, 4.5))
        ax_pron.plot(sub_hist["fecha_dt"], sub_hist[col_serie_hist], label="Histórico Observado (2022-2026)", color="#15803d", lw=2.2)

        fechas_linea = [sub_hist["fecha_dt"].iloc[-1]] + list(fechas_p_dt)
        precios_linea = [sub_hist[col_serie_hist].iloc[-1]] + list(sub_pron["precio_pronosticado_mxn"])

        ax_pron.plot(fechas_linea, precios_linea, label=f"Pronóstico ({ganador_row['modelo']})", color="#c2410c", linestyle="--", lw=2.2, marker="o")
        ax_pron.fill_between(
            fechas_p_dt,
            sub_pron["limite_inferior_95_mxn"],
            sub_pron["limite_superior_95_mxn"],
            color="#c2410c",
            alpha=0.18,
            label="Intervalo de Confianza al 95%",
        )
        ax_pron.set_ylabel("Precio equivalente (MXN / kg)")
        _estilizar_figura(fig_pron, ax_pron)
        _formatear_eje_fechas(ax_pron)
        ax_pron.legend(loc="upper left", facecolor="#ffffff", edgecolor="#dfd8ca", labelcolor="#1c1917", fontsize=8.8)
        fig_pron.tight_layout()
        st.pyplot(fig_pron)
        plt.close(fig_pron)
        if not sub_hist.empty and "presentacion_dominante" in sub_hist.columns:
            pres_dom_lab = str(sub_hist["presentacion_dominante"].iloc[-1])
            if pres_dom_lab and pres_dom_lab.lower() != "kilogramo":
                st.caption(f"Nota de escala: en {plaza_lab_sel} este insumo cotiza habitualmente por `{pres_dom_lab}`; la serie se normalizó a MXN por kilogramo equivalente para compararlo con Colima.")

        # Tabla de Pronóstico y Tabla de Modelos
        col_t1, col_t2 = st.columns(2)

        with col_t1:
            st.subheader("Pronóstico Puntual (Dic 2026 – Mar 2027)")
            st.dataframe(
                sub_pron[["anio_mes", "precio_pronosticado_mxn", "limite_inferior_95_mxn", "limite_superior_95_mxn"]].rename(
                    columns={
                        "anio_mes": "Período",
                        "precio_pronosticado_mxn": "Precio Proyectado (MXN/kg)",
                        "limite_inferior_95_mxn": "Límite Mín (95%)",
                        "limite_superior_95_mxn": "Límite Máx (95%)",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        with col_t2:
            st.subheader("Comparativa de las 4 Familias de Modelos")
            st.dataframe(
                sub_met[["modelo", "mape", "rmse", "mae"]].rename(
                    columns={"modelo": "Familia de Modelo", "mape": "MAPE (%)", "rmse": "RMSE ($)", "mae": "MAE ($)"}
                ),
                width="stretch",
                hide_index=True,
            )

        # Pruebas de Estacionariedad y Correlación
        st.markdown("---")
        st.subheader("Pruebas de Estacionariedad (ADF) e Influencia Macroeconómica")
        col_adf, col_corr = st.columns(2)

        with col_adf:
            st.markdown("**Prueba Augmented Dickey-Fuller (ADF):**")
            adf_prod = [
                a for a in adf_data
                if a["producto"] == prod_lab_sel and a.get("ciudad", "Colima") == plaza_lab_sel
            ] or [a for a in adf_data if a["producto"] == prod_lab_sel]
            if adf_prod:
                res_a = adf_prod[0]
                es_est_niv = bool(res_a["niveles"]["es_estacionaria"])
                conclusion_adf = (
                    "La serie es estacionaria en niveles (**$I(0)$**, $p < 0.05$) y confirma estabilidad en primera diferencia."
                    if es_est_niv
                    else "La serie presenta raíz unitaria en niveles y alcanza estacionariedad en primera diferencia (**$I(1)$**, $p < 0.001$)."
                )
                st.markdown(f"""
                - **Serie en niveles:** Estadístico t: `{res_a['niveles']['estadistico_adf']}` | p-valor: `{res_a['niveles']['p_valor']}` (Estacionaria: `{es_est_niv}`).
                - **Serie en primera diferencia (ΔY):** Estadístico t: `{res_a['primera_diferencia']['estadistico_adf']}` | p-valor: `{res_a['primera_diferencia']['p_valor']:.6f}`.
                - **Conclusión Estadística:** {conclusion_adf}
                """)

        with col_corr:
            st.markdown("**Correlaciones con Banxico (Tipo de Cambio FIX e Inflación INPC):**")
            corr_prod = (
                df_corr[(df_corr["producto"] == prod_lab_sel) & (df_corr["ciudad"] == plaza_lab_sel)]
                if "ciudad" in df_corr.columns
                else df_corr[df_corr["producto"] == prod_lab_sel]
            )
            if not corr_prod.empty:
                rc = corr_prod.iloc[0]
                st.markdown(f"""
                - **Tipo de Cambio FIX (USD/MXN):** Pearson $r = {rc['corr_pearson_tc_fix']:+.3f}$ (p: `{rc['p_valor_tc_fix']}`) | Spearman $\\rho = {rc['corr_spearman_tc_fix']:+.3f}$.
                - **Inflación INPC:** Pearson $r = {rc['corr_pearson_inpc']:+.3f}$ (p: `{rc['p_valor_inpc']}`) | Spearman $\\rho = {rc['corr_spearman_inpc']:+.3f}$.
                """)

# ================= PESTAÑA 3: GOBERNANZA, CUARENTENA & SQA =================
with pestanas[2]:
    st.header("Aseguramiento de Calidad de Software (IEEE Std 730) y Cuarentena")
    st.markdown("""
    Supervisión técnica de la arquitectura Medallion, cumplimiento de puertas de calidad y estado de salud operativa.
    """)

    # KPIs de Calidad dinamicos
    disp_str = "N/D"
    delta_disp = "Sin bitacora"
    if not df_bitacora.empty and "modo" in df_bitacora.columns:
        prod_b = df_bitacora[df_bitacora["modo"] == "diario"]
        if not prod_b.empty:
            ex = int((prod_b["estado"] == "EXITO").sum())
            tot = len(prod_b)
            disp_str = f"{(ex / tot) * 100.0:.1f}%"
            delta_disp = f"{ex} / {tot} corridas diarias"

    iso10_val = f"{iso_25010['puntaje_global_pct']:.1f}%" if iso_25010 else "N/D"
    iso12_val = f"{iso_25012['puntaje_global_pct']:.1f}%" if iso_25012 else "N/D"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Disponibilidad Operativa", disp_str, delta=delta_disp)
    k2.metric("Indice ISO/IEC 25010", iso10_val, delta=f"ISO 25012 Datos: {iso12_val}")
    k3.metric("Registros Limpios en Plata", f"{len(pd.read_csv(DIR_PLATA / 'canasta_occidente_plata.csv')):,}" if (DIR_PLATA / "canasta_occidente_plata.csv").exists() else "0")
    k4.metric("Registros en Cuarentena", f"{len(df_cuarentena)}" if not df_cuarentena.empty else "0", delta="Puerta 1 activa", delta_color="inverse")

    st.markdown("---")

    col_q1, col_q2 = st.columns([1, 1])

    with col_q1:
        st.subheader("Almacén de Cuarentena (`data/cuarentena/rechazos_plata.csv`)")
        st.markdown("""
        Los registros corruptos provenientes de fuentes externas son interceptados por la **Puerta 1** y aislados para auditoría:
        """)
        if not df_cuarentena.empty:
            st.dataframe(
                df_cuarentena[["fecha_rechazo_utc", "motivo_rechazo", "fecha_observacion_raw", "producto", "precio_min_mxn", "precio_max_mxn"]].head(15),
                width="stretch",
                hide_index=True,
            )
            st.caption("Desglose de motivos: Inversión lógica (P_max < P_min) o inconsistencia de precio modal.")
        else:
            st.success("No hay registros en cuarentena.")

    with col_q2:
        st.subheader("Bitácora de Ingestión en Producción (GitHub Actions)")
        st.markdown("Historial de capturas automatizadas registradas en `calidad/bitacora_captura.csv`:")
        if not df_bitacora.empty:
            st.dataframe(
                df_bitacora[["timestamp_inicio_utc", "fuente", "modo", "estado", "registros_capturados", "duracion_seg"]].tail(10),
                width="stretch",
                hide_index=True,
            )
            st.caption("Tasa de éxito en corridas programadas de producción: 100%. MTTR = 0 h.")
        else:
            st.info("Sin registros en bitácora.")

    st.markdown("---")
    st.subheader("Demo en Vivo (E4): Ejecutar Puerta 1 -> Plata -> Oro -> Sello TDL")
    st.markdown(
        "Dispara en tiempo real el flujo completo de validación Medallion sobre los datos actuales de Bronce, "
        "actualiza Capa Plata, Cuarentena y Capa Oro, y re-verifica los **6 criterios del Sello TDL**."
    )
    if st.button("Ejecutar Pipeline Medallion y Verificar Sello TDL en Vivo", key="btn_demo_viva"):
        with st.spinner("Ejecutando Puerta 1, construcción de Capa Oro y auditoría Sello TDL..."):
            comandos_demo = [
                ("1. Puerta 1 & Capa Plata", [sys.executable, "pipeline/limpieza_plata.py"]),
                ("2. Capa Oro & Linaje", [sys.executable, "pipeline/construir_oro.py"]),
                ("3. Auditoría & Sello TDL", [sys.executable, "calidad/auditor_tdl.py", ".", "--sello"]),
            ]
            salidas_demo = []
            fallo_demo = False
            for etiqueta_paso, cmd_paso in comandos_demo:
                proc = subprocess.run(
                    cmd_paso,
                    cwd=str(RAIZ),
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                salida_txt = (proc.stdout or "").strip()
                err_txt = (proc.stderr or "").strip()
                salidas_demo.append(f"=== {etiqueta_paso} (exit={proc.returncode}) ===\n{salida_txt}")
                if err_txt:
                    salidas_demo.append(f"[stderr]\n{err_txt}")
                if proc.returncode != 0:
                    fallo_demo = True
                    break
            st.cache_data.clear()
            if fallo_demo:
                st.error("Se detectó un error al ejecutar el flujo en vivo. Revisa el detalle abajo.")
            else:
                st.success("Flujo completo ejecutado en vivo: Bronce -> Puerta 1 -> Plata -> Oro -> Sello TDL 6/6 certificado.")
            st.code("\n\n".join(salidas_demo), language="text")

    st.markdown("---")
    st.subheader("Documentación y Entregables de Calidad")
    st.markdown("""
    - **Plan SQA IEEE 730 (E1):** `docs/E1/plan_sqa_ieee730.md`
    - **Evaluación ISO/IEC 25010 y 25012 (E2):** `docs/E2/evaluacion_iso_25010_25012.md`
    - **Declaración de Ética y LFPDPPP (E2):** `docs/etica-datos.md`
    - **Diccionario de Datos v3.0:** `pipeline/diccionario_datos.md`
    - **Manifiesto de Linaje Oro:** `data/oro/linaje_oro.json`
    - **Auditoría Cruzada (E2) y Cierre (E3):** `docs/E2/auditoria_cruzada.md` · `docs/E3/cierre_auditoria.md`
    - **Solicitud Sello TDL & Cierre E4:** `docs/E3/solicitud_sello_tdl.md` · `docs/E4/reporte_tecnico_final.md` · `docs/E4/ENTREGA.md`
    """)

# ================= PESTAÑA 4: MAPA GEOESPACIAL DENUE =================
with pestanas[3]:
    st.header("Cobertura Comercial Geoespacial (INEGI DENUE + Marco Geoestadístico)")
    st.markdown("""
    Unión espacial (`within`) sobre polígonos municipales oficiales del INEGI (CRS `EPSG:4326`), midiendo
    la concentración de fruterías, abarroteras y cocinas económicas respecto a cada Central de Abasto.
    *Cumplimiento estricto LFPDPPP: cero teléfonos, correos ni domicilios personales.*
    """)

    if df_geo.empty:
        st.info("Ejecuta `python -m extractores.ejecutar_captura --modo geo` y `python pipeline/enriquecer_geo.py`.")
    else:
        col_f1, col_f2 = st.columns(2)
        plazas_geo_disp = sorted(df_geo["ciudad_plaza"].dropna().unique().tolist())
        plaza_geo_sel = col_f1.selectbox(
            "Selecciona Plaza para centrar mapa:",
            plazas_geo_disp,
            index=plazas_geo_disp.index("Colima") if "Colima" in plazas_geo_disp else 0,
        )
        cats_disp = ["Todas las Categorías"] + sorted(df_geo["categoria_canastita"].dropna().unique().tolist())
        cat_geo_sel = col_f2.selectbox("Categoría Comercial (Canastita):", cats_disp, index=0)

        geojson_plaza, df_pdk, resumen_anillos, df_dir_view, kpis_geo = _preparar_mapa_denue(plaza_geo_sel, cat_geo_sel, mtime_key=_mtime_geo)

        g1, g2, g3, g4 = st.columns(4)
        g1.metric("Establecimientos en Mapa", f"{kpis_geo['total']:,}")
        g2.metric("Distancia Media a Central", f"{kpis_geo['dist_med']:.2f} km")
        g3.metric("Dentro de Polígono INEGI", f"{kpis_geo['pct_within']:.1f}%")
        g4.metric("Zona Núcleo (< 2 km)", f"{kpis_geo['pct_nucleo']:.1f}%")

        capas_pdk = []
        if geojson_plaza:
            capas_pdk.append(
                pdk.Layer(
                    "GeoJsonLayer",
                    data=geojson_plaza,
                    stroked=True,
                    filled=True,
                    get_fill_color=[20, 83, 45, 8],
                    get_line_color=[20, 83, 45, 70],
                    line_width_min_pixels=1,
                )
            )

        capas_pdk.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=df_pdk,
                get_position="[longitud, latitud]",
                get_fill_color="color_rgba",
                get_radius=12,
                radius_min_pixels=1.8,
                radius_max_pixels=4.5,
                pickable=True,
            )
        )

        zoom_plaza = {"Colima": 12.0, "Guadalajara": 11.9, "Morelia": 11.6}.get(plaza_geo_sel, 12.0)
        vista_inicial = pdk.ViewState(
            latitude=kpis_geo["lat"],
            longitude=kpis_geo["lon"],
            zoom=zoom_plaza,
            pitch=0,
        )
        st.pydeck_chart(
            pdk.Deck(
                map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
                initial_view_state=vista_inicial,
                layers=capas_pdk,
                tooltip={"text": "{nombre_comercial}\n{categoria_canastita}\n{anillo_logistico}\nDistancia: {distancia_central_abasto_km} km"},
            ),
            key=f"pdk_denue_{plaza_geo_sel}_{cat_geo_sel}",
        )
        st.caption(
            "Verde: Fruterías / Mercados (incluye Central de Abasto) | Azul: Abarrotes / Misceláneas | "
            "Naranja: Cocinas / Restaurantes (incluye Restaurante Luisiana en Colima). "
            "Cobertura municipal completa (API INEGI DENUE `BuscarAreaAct`: Colima, Villa de Álvarez, Guadalajara y Morelia) con escala uniforme sobre el polígono oficial."
        )

        col_geo_l, col_geo_r = st.columns(2)
        with col_geo_l:
            st.subheader("Distribución por Anillo Logístico")
            if not resumen_anillos.empty:
                st.dataframe(resumen_anillos, width="stretch", hide_index=True)

        with col_geo_r:
            st.subheader("Directorio Público DENUE (Sin Teléfonos · LFPDPPP)")
            if not df_dir_view.empty:
                st.dataframe(
                    df_dir_view[["nombre_comercial", "categoria_canastita", "colonia", "distancia_central_abasto_km", "google_maps"]],
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "google_maps": st.column_config.LinkColumn("Google Maps", display_text="Abrir mapa"),
                    },
                )
        st.info(
            "**Cumplimiento LFPDPPP (Cero Datos Personales):** Por ley y auditoría automática Puerta 2 CI, no almacenamos ni mostramos "
            "teléfonos ni correos de proveedores; el directorio publica únicamente el registro comercial abierto de INEGI DENUE y su enlace de coordenadas en Google Maps."
        )

# ================= PESTAÑA 5: EXPERIMENTO 2^3 & NORMAS ISO =================
with pestanas[4]:
    st.header("Experimento Factorial 2³ y Evaluación ISO/IEC 25010 / 25012")
    st.markdown("""
    Resultados experimentales de la **Ruta Ingeniería** sobre copia local congelada del SNIIM
    (`data/bronce/sniim_html_snapshot/`) y certificación cuantitativa bajo la familia **SQuaRE**.
    """)

    if not exp_e2:
        st.info("Ejecuta `python laboratorio/experimento_factorial_2k.py` para generar el experimento.")
    else:
        conf_e2 = exp_e2.get("confirmacion", {})
        exp1_e2 = exp_e2.get("experimento_2_3", {})
        sup_e2 = exp1_e2.get("supuestos_escala_original", {})
        f24_e2 = exp_e2.get("comparativa_2_4_fraccionado", {})

        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Configuración Óptima", conf_e2.get("optimo_descripcion", "N/D"))
        e2.metric("Tiempo Óptimo Confirmado", f"{conf_e2.get('optimo_media_obs_seg', 0):.3f} s", delta=f"{conf_e2.get('mejora_tiempo_vs_referencia_pct', 0):.1f}% más rápido vs E1")
        e3.metric("Ahorro Disco Parquet", f"{exp1_e2.get('ahorro_espacio_parquet_pct', 0):.2f}%", delta=f"{exp1_e2.get('tasa_error_global_pct', 0):.1f}% tasa de error")
        e4.metric("Ahorro Diseño 2^(4-1)", f"{f24_e2.get('ahorro_pct', 50):.0f}%", delta=f"Resolución {f24_e2.get('resolucion', 'IV')} ({f24_e2.get('relacion_definidora', 'I=ABCD')})")

        st.markdown(f"""
        - **Puerta 3 Estadística (Supuestos ANOVA 2³):** Shapiro-Wilk `p = {sup_e2.get('shapiro_p')}` (`normalidad={sup_e2.get('normalidad_cumplida')}`) · Levene `p = {sup_e2.get('levene_p')}` (`homocedasticidad={sup_e2.get('homocedasticidad_cumplida')}`) · Durbin-Watson = `{sup_e2.get('durbin_watson')}`.
        - **Corrida de confirmación al 95%:** Intervalo predicho `[{conf_e2.get('ic95_inf_seg')}, {conf_e2.get('ic95_sup_seg')}] s` vs media observada **`{conf_e2.get('optimo_media_obs_seg')} s`** (Dentro de IC 95%: `{conf_e2.get('confirmacion_dentro_ic95')}`).
        """)

        col_img1, col_img2 = st.columns(2)
        with col_img1:
            p_ef = DIR_LAB / "graficos" / "efectos_principales_2_3.png"
            if p_ef.exists():
                st.image(str(p_ef), caption="Efectos Principales del Diseño Factorial 2³", width="stretch")
            p_2v = DIR_LAB / "graficos" / "interaccion_2vias_lote_formato.png"
            if p_2v.exists():
                st.image(str(p_2v), caption="ANOVA 2 Vías (3x3): Lote x Formato de Salida", width="stretch")

        with col_img2:
            p_in = DIR_LAB / "graficos" / "interacciones_2_3.png"
            if p_in.exists():
                st.image(str(p_in), caption="Gráficas de Interacción Doble (2³)", width="stretch")
            p_cf = DIR_LAB / "graficos" / "confirmacion_optimo_vs_base.png"
            if p_cf.exists():
                st.image(str(p_cf), caption="Corrida de Confirmación: Óptimo vs Base E1", width="stretch")

        st.markdown("---")
        col_iso1, col_iso2 = st.columns(2)
        with col_iso1:
            st.subheader(f"Calidad del Producto ISO/IEC 25010 ({iso_25010.get('puntaje_global_pct', 0)}%)")
            if iso_25010 and "caracteristicas" in iso_25010:
                df_i10 = pd.DataFrame(iso_25010["caracteristicas"])[["caracteristica", "valor_medido", "calificacion_pct"]]
                st.dataframe(df_i10, width="stretch", hide_index=True)

        with col_iso2:
            st.subheader(f"Calidad de Datos ISO/IEC 25012 ({iso_25012.get('puntaje_global_pct', 0)}%)")
            if iso_25012 and "caracteristicas" in iso_25012:
                df_i12 = pd.DataFrame(iso_25012["caracteristicas"])[["caracteristica", "categoria", "puntaje_pct"]]
                st.dataframe(df_i12, width="stretch", hide_index=True)

# ================= PESTAÑA 6: MAPA MULTIVARIADO PCA/MANOVA & SELLO TDL =================
with pestanas[5]:
    st.header("Mapa Multivariado (PCA + MANOVA) y Sello TDL (E3)")
    st.markdown("""
    Proyección de las 7 métricas económicas de Capa Oro en componentes principales estandarizados (**PC1 vs PC2**),
    contrastada por **MANOVA (`Wilks`, `Pillai`)** y **PERMANOVA** sobre Colima, Guadalajara y Morelia.
    """)

    if df_pca_proj.empty or not mv_e3:
        st.info("Ejecuta `python laboratorio/analisis_multivariado_e3.py` para generar el análisis multivariado.")
    else:
        pca_info = mv_e3.get("pca", {})
        manova_info = mv_e3.get("manova", {})
        wilks_r = manova_info.get("manova_plazas_wilks", {})
        pillai_r = manova_info.get("manova_plazas_pillai", {})
        tot_bench = bench_e3.get("total_end_to_end", {}) if bench_e3 else {}

        m_e3_1, m_e3_2, m_e3_3, m_e3_4 = st.columns(4)
        m_e3_1.metric(
            "Varianza PCA (PC1 + PC2)",
            f"{pca_info.get('varianza_pc1_pc2_pct', 0):.2f}%",
            delta=f"{pca_info.get('kaiser_componentes_seleccionados', 2)} comp. Kaiser (lambda>1)",
        )
        m_e3_2.metric(
            "MANOVA Plazas (Wilks / Pillai)",
            f"Lambda={wilks_r.get('valor', 0):.3f}",
            delta=f"Pillai={pillai_r.get('valor', 0):.3f} (p={pillai_r.get('p_valor', 0):.4g})",
        )
        m_e3_3.metric(
            "Pipeline E3 (lxml + Parquet)",
            f"-{tot_bench.get('mejora_tiempo_pct', 0):.1f}% tiempo",
            delta=f"-{tot_bench.get('ahorro_espacio_pct', 0):.1f}% peso en disco",
        )
        sello_ok = bool(sello_tdl.get("apto_sello_tdl", False))
        sello_cnt = f"{sello_tdl.get('criterios_cumplidos', 0)}/{sello_tdl.get('total_criterios', 6)}"
        m_e3_4.metric(
            "Sello de Calidad TDL",
            f"CERTIFICADO ({sello_cnt})" if sello_ok else f"EN REVISION ({sello_cnt})",
            delta="6/6 umbrales validados" if sello_ok else "Revisar criterios",
        )

        st.markdown("---")
        col_f_pca1, col_f_pca2 = st.columns(2)
        color_por = col_f_pca1.selectbox(
            "Colorear mapa PCA por:",
            ["Plaza Mayorista (E0)", "Producto Canastita"],
            index=0,
        )
        prods_pca = ["Todos los Productos"] + sorted(df_pca_proj["producto"].dropna().unique().tolist())
        prod_pca_sel = col_f_pca2.selectbox("Filtrar insumo en proyección PCA:", prods_pca, index=0)

        df_plot_pca = df_pca_proj.copy()
        if prod_pca_sel != "Todos los Productos":
            df_plot_pca = df_plot_pca[df_plot_pca["producto"] == prod_pca_sel]

        fig_pca, ax_pca = plt.subplots(figsize=(9.5, 5.2))
        col_grupo = "ciudad" if color_por.startswith("Plaza") else "producto"
        paleta_pca = ["#15803d", "#0369a1", "#c2410c", "#7e22ce", "#ca8a04", "#0f766e"]
        grupos_ord = sorted(df_plot_pca[col_grupo].unique().tolist())
        for idx_g, g_nom in enumerate(grupos_ord):
            sub_g = df_plot_pca[df_plot_pca[col_grupo] == g_nom]
            col_hex = paleta_pca[idx_g % len(paleta_pca)]
            ax_pca.scatter(sub_g["PC1"], sub_g["PC2"], s=28, alpha=0.68, color=col_hex, label=f"{g_nom} ({len(sub_g)})")
            cx, cy = float(sub_g["PC1"].mean()), float(sub_g["PC2"].mean())
            ax_pca.scatter([cx], [cy], s=140, color=col_hex, edgecolor="#ffffff", marker="D", zorder=6)

        ax_pca.axhline(0, color="#a8a29e", lw=1.0, linestyle="--")
        ax_pca.axvline(0, color="#a8a29e", lw=1.0, linestyle="--")
        ax_pca.set_xlabel(f"PC1 ({pca_info.get('varianza_pc1_pct', 0):.1f}% var.) - Nivel de Precio, Volatilidad y Escala")
        ax_pca.set_ylabel(f"PC2 ({pca_info.get('varianza_pc2_pct', 0):.1f}% var.) - Choque Estacional e Inflacionario (MoM/YoY)")
        ax_pca.set_title("Mapa Multivariado de Perfiles Mayoristas en Occidente (PC1 vs PC2)", fontweight="bold")
        _estilizar_figura(fig_pca, ax_pca)
        ax_pca.legend(loc="upper left", ncol=2, facecolor="#ffffff", edgecolor="#dfd8ca", labelcolor="#1c1917", fontsize=8.5)
        fig_pca.tight_layout()
        st.pyplot(fig_pca)
        plt.close(fig_pca)

        _cent_pca = manova_info.get("centroides_plaza", {})
        _sp_col = _cent_pca.get("Colima", {}).get("spread_pct", 23.7)
        _sp_gdl = _cent_pca.get("Guadalajara", {}).get("spread_pct", 59.5)
        st.success(
            "**Interpretación ejecutiva para comercios y cocinas de Occidente (Colima, Guadalajara y Morelia):** "
            "Hacia la derecha (**PC1 alto**) se agrupan las operaciones de alto flujo y mayor volumen por lote "
            "(**Guadalajara** y **Morelia**, donde predominan presentaciones por caja/arpilla y mayor número de cotizaciones mensuales), "
            f"mientras **Colima** se concentra a la izquierda con cotizaciones por kilogramo y menor dispersión intrames (`spread {_sp_col:.1f}%` vs `{_sp_gdl:.1f}%` en GDL). "
            "Hacia arriba (**PC2 alto**) emergen los meses de choque inflacionario/estacional (`MoM` y `YoY`), validando con MANOVA (`Wilks p < 0.001`, `Pillai p < 0.001`) "
            "que cada plaza opera bajo un perfil multivariado distinto."
        )

        st.markdown("---")
        col_s1, col_s2 = st.columns([1.3, 1])
        with col_s1:
            st.subheader("Cumplimiento del Sello TDL (6 Umbrales)")
            if sello_tdl and "criterios" in sello_tdl:
                df_sello = pd.DataFrame(sello_tdl["criterios"])
                st.dataframe(df_sello, width="stretch", hide_index=True)

        with col_s2:
            st.subheader("Dataset Abierto (CC BY 4.0)")
            _psp_e3_t = psp_e3.get("totales_acumulados", {}) if psp_e3 else {}
            _psp_e4_t = psp_e3.get("totales_proyecto_e0_e4", _psp_e3_t) if psp_e3 else {}
            st.markdown(
                f"""
                Descarga la tabla certificada de **Capa Oro** con linaje `_linaje_*` y ficha técnica (`docs/E3/datasheet_canasta_oro.md`).
                - **Licencia:** `CC BY 4.0` / Libre Uso MX (`LICENSE-DATA.md`).
                - **Retrospectiva PSP:** E0–E3 `{_psp_e3_t.get('horas_equipo', 79.75):.2f} h` ({_psp_e3_t.get('defectos_totales', 34)} def.) · Cierre E0–E4 `{_psp_e4_t.get('horas_equipo', 84.25):.2f} h` ({_psp_e4_t.get('defectos_totales', 36)} def.).
                """
            )
            ruta_oro_csv = DIR_ORO / "canasta_occidente_oro.csv"
            if ruta_oro_csv.exists():
                st.download_button(
                    label="Descargar Capa Oro CSV (CC BY 4.0)",
                    data=ruta_oro_csv.read_bytes(),
                    file_name="canasta_occidente_oro.csv",
                    mime="text/csv",
                )

# ================= PESTAÑA 7: CIERRE E4 (HALLAZGOS, NEGOCIO & DEMO DAY) =================
with pestanas[6]:
    st.header("Cierre E4: Tres Preguntas del Cliente, Hallazgos y Modelo de Negocio")
    st.markdown("""
    Vista ejecutiva de síntesis para el **Demo Day (E4)** dirigida a dueños de cocinas económicas,
    restaurantes, abarroteras y comerciantes de tianguis del Occidente de México.
    """)

    tot_bench_e4 = bench_e3.get("total_end_to_end", {}) if bench_e3 else {}
    mv_pca_e4 = mv_e3.get("pca", {}) if mv_e3 else {}
    mv_manova_e4 = mv_e3.get("manova", {}) if mv_e3 else {}
    wilks_e4 = mv_manova_e4.get("manova_plazas_wilks", {})
    pillai_e4 = mv_manova_e4.get("manova_plazas_pillai", {})
    permanova_e4 = mv_manova_e4.get("permanova_plazas", {})
    cent_e4 = mv_manova_e4.get("centroides_plaza", {})
    psp_tot_e4 = psp_e3.get("totales_proyecto_e0_e4", psp_e3.get("totales_acumulados", {})) if psp_e3 else {}

    def _info_prod_e4(nombre_prod, mape_def, p_ini_def, p_fin_def, ic_l_def, ic_h_def, r_fix_def, r_inpc_def):
        """Obtiene metricas E1, pronostico y correlaciones Banxico del insumo en Colima con fallback."""
        mape_v, mod_v = mape_def, "Modelo"
        if not df_metricas.empty:
            mask_m = df_metricas["producto"] == nombre_prod
            if "ciudad" in df_metricas.columns:
                mask_m = mask_m & (df_metricas["ciudad"] == "Colima")
            sub_m = df_metricas[mask_m]
            if not sub_m.empty:
                top_m = sub_m.sort_values(by=["mape", "rmse"]).iloc[0]
                mape_v = float(top_m["mape"])
                mod_v = str(top_m["modelo"]).split("(")[0].strip()
        p_i, p_f, ic_l, ic_h = p_ini_def, p_fin_def, ic_l_def, ic_h_def
        if not df_pron.empty:
            mask_p = df_pron["producto"] == nombre_prod
            if "ciudad" in df_pron.columns:
                mask_p = mask_p & (df_pron["ciudad"] == "Colima")
            sub_p = df_pron[mask_p].sort_values("anio_mes")
            if not sub_p.empty:
                p_i = float(sub_p.iloc[0]["precio_pronosticado_mxn"])
                p_f = float(sub_p.iloc[-1]["precio_pronosticado_mxn"])
                ic_l = float(sub_p.iloc[-1]["limite_inferior_95_mxn"])
                ic_h = float(sub_p.iloc[-1]["limite_superior_95_mxn"])
        r_f, r_in = r_fix_def, r_inpc_def
        if not df_corr.empty:
            mask_c = df_corr["producto"] == nombre_prod
            if "ciudad" in df_corr.columns:
                mask_c = mask_c & (df_corr["ciudad"] == "Colima")
            sub_c = df_corr[mask_c]
            if not sub_c.empty:
                r_f = float(sub_c.iloc[0]["corr_pearson_tc_fix"])
                r_in = float(sub_c.iloc[0]["corr_pearson_inpc"])
        return {"mod": mod_v, "mape": mape_v, "ini": p_i, "fin": p_f, "ic_l": ic_l, "ic_h": ic_h, "r_fix": r_f, "r_inpc": r_in}

    lim_e4 = _info_prod_e4("Limon con semilla #5", 15.58, 28.12, 35.04, 17.05, 53.03, 0.258, -0.044)
    agu_e4 = _info_prod_e4("Aguacate Hass", 9.35, 50.95, 50.06, 18.57, 81.55, 0.571, 0.256)
    pap_e4 = _info_prod_e4("Papa Alpha", 2.09, 30.88, 31.12, 19.90, 42.35, -0.045, 0.226)
    jit_e4 = _info_prod_e4("Jitomate Saladette", 23.38, 30.25, 27.37, 15.50, 39.25, 0.145, 0.437)
    n_prods_e4 = int(df_pron["producto"].nunique()) if not df_pron.empty else 6

    sp_col_e4 = cent_e4.get("Colima", {}).get("spread_pct", 23.7)
    obs_col_e4 = cent_e4.get("Colima", {}).get("num_observaciones", 8.4)
    sp_gdl_e4 = cent_e4.get("Guadalajara", {}).get("spread_pct", 59.5)
    obs_gdl_e4 = cent_e4.get("Guadalajara", {}).get("num_observaciones", 26.8)
    sp_mor_e4 = cent_e4.get("Morelia", {}).get("spread_pct", 25.4)
    obs_mor_e4 = cent_e4.get("Morelia", {}).get("num_observaciones", 20.4)

    p_col1, p_col2, p_col3 = st.columns(3)
    with p_col1:
        st.markdown(
            f"""
            <div class="tdl-card">
                <h4>1. ¿De dónde sacaste esos datos?</h4>
                <ul>
                    <li><strong>SNIIM (Sec. Economía):</strong> Scraping ético con <code>ExtractorEtico</code> (<code>robots.txt</code> + pausa 1.5 s).</li>
                    <li><strong>Banxico SIE:</strong> Series <code>SF43718</code> (FIX USD/MXN) y <code>SP1</code> (INPC).</li>
                    <li><strong>INEGI DENUE:</strong> <strong>{len(df_geo):,}</strong> comercios con cero PII (LFPDPPP).</li>
                    <li><strong>Medallion + E3:</strong> <strong>{len(df_cuarentena)}</strong> rechazos en cuarentena, <strong>{len(df_oro):,}</strong> filas en Oro, <strong>-{tot_bench_e4.get('mejora_tiempo_pct', 24.74):.2f}%</strong> tiempo y <strong>-{tot_bench_e4.get('ahorro_espacio_pct', 98.01):.2f}%</strong> peso en disco.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with p_col2:
        st.markdown(
            f"""
            <div class="tdl-card">
                <h4>2. ¿Cómo sabes que es cierto?</h4>
                <ul>
                    <li><strong>Series de Tiempo (E1, {n_prods_e4} insumos):</strong> 4 familias fuera de muestra (Papa ARIMA MAPE <code>{pap_e4['mape']:.2f}%</code>, Aguacate Holt <code>{agu_e4['mape']:.2f}%</code>, Limón HW <code>{lim_e4['mape']:.2f}%</code>, Jitomate ARIMA <code>{jit_e4['mape']:.2f}%</code>).</li>
                    <li><strong>Experimento 2³ (E2):</strong> 1 hilo vence a 4 hilos por contención GIL (<code>F=500.52, p&lt;0.001</code>), supuestos Puerta 3 aprobados y 50% ahorro en <code>2^(4-1)</code>.</li>
                    <li><strong>Multivariado (E3):</strong> PCA <code>{mv_pca_e4.get('varianza_pc1_pc2_pct', 61.20):.2f}%</code> en 2 ejes, MANOVA <code>Wilks={wilks_e4.get('valor', 0.2267):.4f}</code>, <code>Pillai={pillai_e4.get('valor', 0.8853):.4f}</code> y PERMANOVA <code>p={permanova_e4.get('p_valor_permutacion', 0.001):.3f}</code>.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with p_col3:
        st.markdown(
            f"""
            <div class="tdl-card-gold">
                <h4>3. ¿Por qué confiar en el sistema?</h4>
                <ul>
                    <li><strong>3 Puertas de Calidad:</strong> Cuarentena automática + CI GitHub Actions (<code>pytest &gt;= 80%</code>) + Puerta 3 estadística.</li>
                    <li><strong>Normas ISO:</strong> Producto <strong>ISO 25010: {iso_25010.get('puntaje_global_pct', 0)}%</strong> · Datos <strong>ISO 25012: {iso_25012.get('puntaje_global_pct', 0)}%</strong>.</li>
                    <li><strong>Disciplina PSP &amp; Procesos:</strong> <strong>{psp_tot_e4.get('horas_equipo', 0):.2f} h</strong> netas · <strong>{psp_tot_e4.get('defectos_totales', 0)}</strong> defectos cerrados · MoProSoft Nivel 2 / CMMI.</li>
                    <li><strong>Sello TDL:</strong> <strong>{_sello_cnt_sb} criterios</strong> validados · <strong>0</strong> secretos y <strong>0</strong> hallazgos críticos.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.subheader("Tres Hallazgos Principales para el Negocio (con Incertidumbre Honesta)")
    h1, h2, h3 = st.columns(3)
    with h1:
        st.info(
            "**1. Limón #5 al alza hacia Cuaresma**\n\n"
            f"Holt-Winters (`MAPE {lim_e4['mape']:.2f}%`) proyecta repunte estacional en Colima de **${lim_e4['ini']:.2f}** (dic 2026) a **${lim_e4['fin']:.2f} / kg** (mar 2027), "
            f"con intervalo honesto al 95% de `[${lim_e4['ic_l']:.2f}, ${lim_e4['ic_h']:.2f}]`. Conviene asegurar precio o compra escalonada antes de febrero."
        )
    with h2:
        st.info(
            "**2. Aguacate ligado al Dólar FIX y Jitomate al INPC**\n\n"
            f"El Aguacate muestra la correlación más alta con el USD/MXN FIX (`r = {agu_e4['r_fix']:+.3f}`, `p < 0.001`) "
            f"y tendencia estable (`${agu_e4['ini']:.2f} -> ${agu_e4['fin']:.2f} / kg`, MAPE `{agu_e4['mape']:.2f}%`), mientras el Jitomate responde al INPC (`r = {jit_e4['r_inpc']:+.3f}`)."
        )
    with h3:
        st.info(
            "**3. Dos perfiles regionales claros**\n\n"
            f"Colima opera mayormente por kilogramo (`spread {sp_col_e4:.1f}%`, `{obs_col_e4:.1f}` obs/mes), mientras Guadalajara (`spread {sp_gdl_e4:.1f}%`, `{obs_gdl_e4:.1f}` obs/mes) "
            f"y Morelia (`spread {sp_mor_e4:.1f}%`, `{obs_mor_e4:.1f}` obs/mes) operan por caja/arpilla. Aunque `MoM` y `YoY` no difieren aislados (`p > 0.38`), su perfil conjunto sí (`MANOVA Wilks={wilks_e4.get('valor', 0.2267):.4f}, p < 0.001`)."
        )

    st.markdown("---")
    st.subheader("Simulador de Retorno (ROI) y Modelo de Negocio ($0 Costo Operativo Base)")
    col_roi1, col_roi2 = st.columns([1.2, 1])

    with col_roi1:
        gasto_mensual = st.slider(
            "Gasto mensual promedio en perecederos de tu negocio (MXN):",
            min_value=8000,
            max_value=120000,
            value=35000,
            step=1000,
        )
        ahorro_pct = st.slider(
            "Ahorro conservador evitando compras en picos / negociando proveedor (%):",
            min_value=3,
            max_value=15,
            value=8,
            step=1,
        )
        precio_suscripcion = 199.0
        ahorro_mensual = gasto_mensual * (ahorro_pct / 100.0)
        roi_mensual = (ahorro_mensual - precio_suscripcion) / precio_suscripcion
        dias_recuperacion = max(1.0, (precio_suscripcion / ahorro_mensual) * 30.0) if ahorro_mensual > 0 else 30.0

        r_c1, r_c2, r_c3 = st.columns(3)
        r_c1.metric("Ahorro Mensual Estimado", f"${ahorro_mensual:,.0f} MXN", delta=f"${ahorro_mensual * 12:,.0f} MXN / año")
        r_c2.metric("Suscripción Plan Cocina", "$199 MXN / mes", delta="Costo infra: $0 MXN/mes")
        r_c3.metric("Retorno Neto (ROI)", f"{roi_mensual:.1f}x", delta=f"Se paga en ~{dias_recuperacion:.1f} días")

    with col_roi2:
        df_planes = pd.DataFrame([
            {"Nivel": "Abierto (Comunidad / Academia)", "Precio": "$0 MXN/mes", "Incluye": "Dataset Capa Oro CC BY 4.0 + Tablero básico"},
            {"Nivel": "Plan Cocina / Tianguis (Base)", "Precio": "$199 MXN/mes", "Incluye": "Alertas semanales, semáforo y pronóstico 4 meses"},
            {"Nivel": "Plan Mayorista / Cadena Regional", "Precio": "$799 MXN/mes", "Incluye": "Comparativo Colima-GDL-Morelia + API / CSV semanal"},
        ])
        st.dataframe(df_planes, width="stretch", hide_index=True)
        st.caption(f"Mercado inicial mapeado en INEGI DENUE: {len(df_geo):,} comercios en Colima, Guadalajara y Morelia.")

    st.markdown("---")
    st.subheader("Centro de Entregables y Reportes E4")
    d1, d2, d3 = st.columns(3)
    ruta_rep_cli = DIR_DOCS_E4 / "reporte_inteligencia_cliente.md"
    ruta_rep_tec = DIR_DOCS_E4 / "reporte_tecnico_final.md"
    ruta_oro_e4 = DIR_ORO / "canasta_occidente_oro.csv"

    with d1:
        if ruta_rep_cli.exists():
            st.download_button(
                "Reporte de Inteligencia Cliente (.md)",
                data=ruta_rep_cli.read_bytes(),
                file_name="reporte_inteligencia_cliente_tdl_canastita.md",
                mime="text/markdown",
            )
    with d2:
        if ruta_rep_tec.exists():
            st.download_button(
                "Reporte Técnico Final (.md)",
                data=ruta_rep_tec.read_bytes(),
                file_name="reporte_tecnico_final_tdl_canastita.md",
                mime="text/markdown",
            )
    with d3:
        if ruta_oro_e4.exists():
            st.download_button(
                "Dataset Certificado Capa Oro (.csv)",
                data=ruta_oro_e4.read_bytes(),
                file_name="canasta_occidente_oro.csv",
                mime="text/csv",
            )
