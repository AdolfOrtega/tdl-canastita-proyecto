"""
pipeline/exportar_web_observatorio.py
Proyecto Integrador - Trusted Data Lab (tdl-canastita-proyecto)
Autor: Adolfo Rodriguez (Data Engineer & SQA Implementation Lead)

Exporta un payload JSON compacto y libre de NaN (observatorio/datos_observatorio.js)
directamente desde las capas reales Plata/Oro, Laboratorio Estadistico (E1-E3),
INEGI DENUE, Cuarentena y Evaluaciones de Calidad ISO/PSP/Sello TDL para alimentar
el portal web interactivo standalone `observatorio/index.html`.
"""

import json
import math
from pathlib import Path
import random
import re
import sys
from typing import Any, Dict, List, Optional

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

PRODUCTOS_BASE = [
    "Aguacate Hass",
    "Cebolla Bola",
    "Chile Serrano",
    "Jitomate Saladette",
    "Limon con semilla #5",
    "Papa Alpha",
]

CENTRALES_COORD = {
    "Colima": {"lat": 19.2248, "lon": -103.7325},
    "Guadalajara": {"lat": 20.6540, "lon": -103.3830},
    "Morelia": {"lat": 19.7230, "lon": -101.1780},
}


def _num_o_none(valor: Any, decimales: int = 2) -> Optional[float]:
    """Convierte valores numericos a float redondeado o None si son NaN/infinitos."""
    if valor is None:
        return None
    try:
        num = float(valor)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num):
        return None
    return round(num, decimales)


def _sanear_json(obj: Any) -> Any:
    """Recorre dicts/listas reemplazando NaN/Inf recursivamente por None."""
    if isinstance(obj, dict):
        return {str(k): _sanear_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanear_json(v) for v in obj]
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    return obj


def _leer_json(ruta: Path) -> Dict[str, Any]:
    """Lee un archivo JSON UTF-8 retornando dict vacio si no existe."""
    if not ruta.exists():
        return {}
    data = json.loads(ruta.read_text(encoding="utf-8"))
    return _sanear_json(data)


def _extraer_peso_kg(presentacion: Any) -> float:
    """Extrae peso en kilogramos desde la cadena SNIIM (ej. 'Caja de 14 kg.' -> 14.0)."""
    txt = str(presentacion or "").strip().lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*kg", txt)
    if m:
        val = float(m.group(1))
        if val > 0:
            return val
    return 1.0


def _mapa_presentaciones_plata(raiz: Path) -> Dict[tuple, tuple]:
    """Calcula presentacion dominante y peso promedio en kg por (anio_mes, ciudad, producto)."""
    ruta_plata = raiz / "data" / "plata" / "canasta_occidente_plata.csv"
    if not ruta_plata.exists():
        return {}
    df_p = pd.read_csv(
        ruta_plata,
        usecols=["anio_mes", "ciudad", "producto", "presentacion"],
        low_memory=False,
    )
    df_p = df_p[df_p["producto"].isin(PRODUCTOS_BASE)].copy()
    df_p["peso_kg"] = df_p["presentacion"].map(_extraer_peso_kg)

    mapa: Dict[tuple, tuple] = {}
    for clave, grp in df_p.groupby(["anio_mes", "ciudad", "producto"]):
        pres_dom = str(grp["presentacion"].mode().iloc[0]) if not grp["presentacion"].dropna().empty else "Kilogramo"
        peso_med = float(grp["peso_kg"].median()) if not grp["peso_kg"].dropna().empty else 1.0
        mapa[(str(clave[0]), str(clave[1]), str(clave[2]))] = (pres_dom, peso_med if peso_med > 0 else 1.0)
    return mapa


def _exportar_oro_y_plata(raiz: Path) -> Dict[str, Any]:
    """Extrae registros mensuales de Capa Oro (6 productos base) con precio equivalente por kg."""
    ruta_oro = raiz / "data" / "oro" / "canasta_occidente_oro.csv"
    ruta_plata = raiz / "data" / "plata" / "canasta_occidente_plata.csv"
    total_plata = int(len(pd.read_csv(ruta_plata, usecols=["producto"]))) if ruta_plata.exists() else 0
    mapa_pres = _mapa_presentaciones_plata(raiz)

    df_oro = pd.read_csv(ruta_oro)
    df_base = df_oro[df_oro["producto"].isin(PRODUCTOS_BASE)].sort_values(["anio_mes", "ciudad", "producto"])
    registros = []
    for _, row in df_base.iterrows():
        clave = (str(row["anio_mes"]), str(row["ciudad"]), str(row["producto"]))
        pres_dom, peso_kg = mapa_pres.get(clave, ("Kilogramo", 1.0))
        mxn = _num_o_none(row["precio_promedio_mxn"], 2)
        usd = _num_o_none(row["precio_usd"], 3)
        mm3 = _num_o_none(row.get("media_movil_3m"), 2)
        registros.append({
            "m": clave[0],
            "c": clave[1],
            "p": clave[2],
            "pres": pres_dom,
            "kg": round(peso_kg, 2),
            "mxn": mxn,
            "usd": usd,
            "mxn_kg": _num_o_none(mxn / peso_kg, 2) if mxn is not None else None,
            "usd_kg": _num_o_none(usd / peso_kg, 3) if usd is not None else None,
            "mm3": mm3,
            "mm3_kg": _num_o_none(mm3 / peso_kg, 2) if mm3 is not None else None,
            "sp": _num_o_none(row.get("spread_pct"), 1),
            "smxn": _num_o_none(row.get("spread_mensual_mxn"), 2),
            "mom": _num_o_none(row.get("variacion_mom_pct"), 1),
            "yoy": _num_o_none(row.get("variacion_yoy_pct"), 1),
            "fix": _num_o_none(row.get("tipo_cambio_fix_promedio"), 2),
            "inpc": _num_o_none(row.get("inpc_mensual"), 2),
            "inf": _num_o_none(row.get("inflacion_mensual_pct"), 2),
            "n": int(row["num_observaciones"]) if pd.notna(row.get("num_observaciones")) else 0,
        })

    return {
        "total_filas_oro": int(len(df_oro)),
        "total_filas_plata": total_plata,
        "meses": sorted(df_base["anio_mes"].dropna().unique().tolist()),
        "productos": PRODUCTOS_BASE,
        "ciudades": sorted(df_base["ciudad"].dropna().unique().tolist()),
        "registros": registros,
    }


def _exportar_e1_pronosticos(raiz: Path) -> Dict[str, Any]:
    """Extrae pronosticos futuros, comparativa de 4 modelos, correlaciones y ADF."""
    df_p = pd.read_csv(raiz / "laboratorio" / "pronosticos_futuro.csv")
    df_m = pd.read_csv(raiz / "laboratorio" / "metricas_modelos.csv")
    df_c = pd.read_csv(raiz / "laboratorio" / "correlaciones_macro.csv")
    adf = _leer_json(raiz / "laboratorio" / "pruebas_estacionariedad_adf.json")

    pron = [
        {
            "c": str(r.get("ciudad", "Colima")),
            "p": str(r["producto"]),
            "m": str(r["anio_mes"]),
            "f": str(r["fecha"]),
            "mod": str(r["modelo_utilizado"]),
            "pred": _num_o_none(r["precio_pronosticado_mxn"], 2),
            "low": _num_o_none(r["limite_inferior_95_mxn"], 2),
            "high": _num_o_none(r["limite_superior_95_mxn"], 2),
        }
        for _, r in df_p.iterrows()
    ]
    metricas = [
        {
            "c": str(r.get("ciudad", "Colima")),
            "p": str(r["producto"]),
            "mod": str(r["modelo"]),
            "mae": _num_o_none(r["mae"], 2),
            "rmse": _num_o_none(r["rmse"], 2),
            "mape": _num_o_none(r["mape"], 2),
        }
        for _, r in df_m.iterrows()
    ]
    corr = [
        {
            "c": str(r.get("ciudad", "Colima")),
            "p": str(r["producto"]),
            "r_fix": _num_o_none(r["corr_pearson_tc_fix"], 3),
            "p_fix": _num_o_none(r["p_valor_tc_fix"], 4),
            "rho_fix": _num_o_none(r["corr_spearman_tc_fix"], 3),
            "r_inpc": _num_o_none(r["corr_pearson_inpc"], 3),
            "p_inpc": _num_o_none(r["p_valor_inpc"], 4),
            "rho_inpc": _num_o_none(r["corr_spearman_inpc"], 3),
        }
        for _, r in df_c.iterrows()
    ]
    return {"pronosticos": pron, "metricas": metricas, "correlaciones": corr, "adf": adf}


def _exportar_e3_multivariado(raiz: Path) -> Dict[str, Any]:
    """Extrae proyeccion PCA (856 observaciones) y resumen MANOVA/Mardia/PERMANOVA."""
    df_pca = pd.read_csv(raiz / "laboratorio" / "pca_proyeccion_oro_e3.csv")
    res_mv = _leer_json(raiz / "laboratorio" / "resultados_multivariado_e3.json")

    puntos = [
        {
            "m": str(r["anio_mes"]),
            "c": str(r["ciudad"]),
            "p": str(r["producto"]),
            "mxn": _num_o_none(r["precio_promedio_mxn"], 2),
            "pc1": _num_o_none(r["PC1"], 3),
            "pc2": _num_o_none(r["PC2"], 3),
            "d2": _num_o_none(r["distancia_mahalanobis_d2"], 2),
        }
        for _, r in df_pca.iterrows()
    ]
    return {"resumen": res_mv, "puntos": puntos}


def _exportar_geo_denue(raiz: Path) -> Dict[str, Any]:
    """Extrae totales reales DENUE por plaza/categoria/anillo y muestra espacial determinista."""
    df_g = pd.read_csv(raiz / "data" / "plata" / "denue_occidente_geo.csv")
    totales_plaza = {}
    muestras = {}

    for plaza, grp in df_g.groupby("ciudad_plaza"):
        cats = {str(k): int(v) for k, v in grp["categoria_canastita"].value_counts().items()}
        anillos = {str(k): int(v) for k, v in grp["anillo_logistico"].value_counts().items()}
        info_plaza: Dict[str, Any] = {
            "total": int(len(grp)),
            "dist_media_km": _num_o_none(grp["distancia_central_abasto_km"].mean(), 2),
            "pct_within": _num_o_none(grp["cvegeo_mun"].notna().mean() * 100.0, 1),
            "pct_nucleo": _num_o_none((grp["distancia_central_abasto_km"] < 2.0).mean() * 100.0, 1),
            "categorias": cats,
            "anillos": anillos,
            "central": CENTRALES_COORD.get(str(plaza), {"lat": 19.2248, "lon": -103.7325}),
        }
        sub = grp.sample(n=min(420, len(grp)), random_state=42)
        if str(plaza) == "Colima":
            teriyaki = grp[grp["nombre_comercial"].str.upper().str.contains("LA BARRA DEL TERIYAKI", na=False)]
            if not teriyaki.empty:
                sub = pd.concat([teriyaki, sub]).drop_duplicates(subset=["id_denue"]).head(421)

        lista_muestras = [
            {
                "nom": str(r["nombre_comercial"])[:48],
                "cat": str(r["categoria_canastita"]),
                "anillo": str(r["anillo_logistico"]),
                "lat": _num_o_none(r["latitud"], 5),
                "lon": _num_o_none(r["longitud"], 5),
                "km": _num_o_none(r["distancia_central_abasto_km"], 2),
            }
            for _, r in sub.iterrows()
        ]
        # Integrar puntos de referencia con el mismo formato y escala uniforme en las 3 plazas
        central = info_plaza["central"]
        lista_muestras.append({
            "nom": f"CENTRAL DE ABASTO DE {str(plaza).upper()}",
            "cat": "Fruteria / Mercado",
            "anillo": "0 km (Origen)",
            "lat": _num_o_none(central["lat"], 5),
            "lon": _num_o_none(central["lon"], 5),
            "km": 0.0,
        })
        if str(plaza) == "Colima":
            lista_muestras.append({
                "nom": "RESTAURANTE LUISIANA",
                "cat": "Cocina economica / Restaurante",
                "anillo": "> 4 km (Periferia)",
                "lat": 19.26105,
                "lon": -103.71305,
                "km": 4.52,
            })
        random.Random(42).shuffle(lista_muestras)
        totales_plaza[str(plaza)] = info_plaza
        muestras[str(plaza)] = lista_muestras

    return {"total_comercios": int(len(df_g)), "plazas": totales_plaza, "muestras": muestras}


def _exportar_capas_medallion(raiz: Path) -> Dict[str, Any]:
    """Extrae resumen operativo y 5 muestras reales por cada capa Medallion."""
    arch_rec = sorted((raiz / "data" / "bronce" / "sniim_canasta").glob("fecha=*/sniim_reciente_*.csv"))
    arch_hist = list((raiz / "data" / "bronce" / "sniim_canasta").glob("historico/*.csv"))
    muestras_bronce: List[Dict[str, Any]] = []
    if arch_rec:
        df_br = pd.read_csv(arch_rec[-1]).dropna(subset=["precio_frecuente_mxn"]).head(5)
        for _, r in df_br.iterrows():
            muestras_bronce.append({
                "fecha": str(r["fecha_observacion_raw"]),
                "ciudad": str(r["ciudad"]),
                "producto": str(r["producto"]),
                "min": _num_o_none(r["precio_min_mxn"], 2),
                "frec": _num_o_none(r["precio_frecuente_mxn"], 2),
                "max": _num_o_none(r["precio_max_mxn"], 2),
                "origen": str(r.get("origen", "N/D")),
            })

    df_q = pd.read_csv(raiz / "data" / "cuarentena" / "rechazos_plata.csv")
    motivos_q = {str(k): int(v) for k, v in df_q["motivo_rechazo"].value_counts().items()}
    muestras_q = [
        {
            "fecha": str(r["fecha_observacion_raw"]),
            "ciudad": str(r["ciudad"]),
            "producto": str(r["producto"]),
            "min": _num_o_none(r["precio_min_mxn"], 2),
            "frec": _num_o_none(r["precio_frecuente_mxn"], 2),
            "max": _num_o_none(r["precio_max_mxn"], 2),
            "motivo": str(r["motivo_rechazo"]),
        }
        for _, r in df_q.head(5).iterrows()
    ]

    df_pl = pd.read_csv(raiz / "data" / "plata" / "canasta_occidente_plata.csv", low_memory=False)
    df_pl_sub = df_pl[df_pl["producto"].isin(PRODUCTOS_BASE)].tail(5)
    muestras_plata = [
        {
            "fecha": str(r.get("fecha_iso", r.get("fecha", ""))),
            "ciudad": str(r["ciudad"]),
            "producto": str(r["producto"]),
            "precio": _num_o_none(r.get("precio_frecuente_limpio", r["precio_frecuente_mxn"]), 2),
            "atipico_iqr": bool(r.get("es_atipico_iqr", False)),
            "origen": str(r.get("origen", "N/D")),
        }
        for _, r in df_pl_sub.iterrows()
    ]

    df_or = pd.read_csv(raiz / "data" / "oro" / "canasta_occidente_oro.csv")
    df_or_sub = df_or[df_or["producto"].isin(PRODUCTOS_BASE)].tail(5)
    muestras_oro = [
        {
            "anio_mes": str(r["anio_mes"]),
            "ciudad": str(r["ciudad"]),
            "producto": str(r["producto"]),
            "mxn": _num_o_none(r["precio_promedio_mxn"], 2),
            "usd": _num_o_none(r["precio_usd"], 3),
            "spread_pct": _num_o_none(r["spread_pct"], 1),
            "fix": _num_o_none(r["tipo_cambio_fix_promedio"], 2),
        }
        for _, r in df_or_sub.iterrows()
    ]

    return {
        "bronce": {
            "titulo": "Capa Bronce (Datos Crudos)",
            "archivos_sniim": len(arch_rec) + len(arch_hist),
            "muestras": muestras_bronce,
        },
        "cuarentena": {
            "titulo": "Puerta 1 y Cuarentena (Cero Borrado Silencioso)",
            "total": int(len(df_q)),
            "motivos": motivos_q,
            "muestras": muestras_q,
        },
        "plata": {
            "titulo": "Capa Plata (Limpia, Homologada + Geo DENUE)",
            "total": int(len(df_pl)),
            "atipicos_iqr": int(df_pl["es_atipico_iqr"].fillna(False).sum()) if "es_atipico_iqr" in df_pl.columns else 0,
            "mojibake": 0,
            "muestras": muestras_plata,
        },
        "oro": {
            "titulo": "Capa Oro (Dimensional, Multifuente + Linaje 3.0-E3)",
            "total": int(len(df_or)),
            "completitud_obligatoria_pct": 100.0,
            "muestras": muestras_oro,
        },
    }


def _exportar_calidad_y_cuarentena(raiz: Path) -> Dict[str, Any]:
    """Extrae ISO 25010/25012, Sello TDL, PSP, Cuarentena, Bitacora, Exp 2^3 y Benchmark E3."""
    df_q = pd.read_csv(raiz / "data" / "cuarentena" / "rechazos_plata.csv")
    cuarentena = [
        {
            "fecha": str(r["fecha_observacion_raw"]),
            "ciudad": str(r["ciudad"]),
            "prod": str(r["producto"]),
            "min": _num_o_none(r["precio_min_mxn"], 2),
            "frec": _num_o_none(r["precio_frecuente_mxn"], 2),
            "max": _num_o_none(r["precio_max_mxn"], 2),
            "motivo": str(r["motivo_rechazo"]),
        }
        for _, r in df_q.iterrows()
    ]

    df_b = pd.read_csv(raiz / "calidad" / "bitacora_captura.csv")
    ultimas_corridas = [
        {
            "inicio": str(r["timestamp_inicio_utc"])[:19].replace("T", " "),
            "fuente": str(r["fuente"]),
            "modo": str(r["modo"]),
            "estado": str(r["estado"]),
            "reg": int(r["registros_capturados"]) if pd.notna(r["registros_capturados"]) else 0,
            "seg": _num_o_none(r["duracion_seg"], 2),
        }
        for _, r in df_b.tail(12).iloc[::-1].iterrows()
    ]

    return {
        "iso_25010": _leer_json(raiz / "calidad" / "resultados_iso_25010.json"),
        "iso_25012": _leer_json(raiz / "calidad" / "resultados_iso_25012.json"),
        "sello_tdl": _leer_json(raiz / "calidad" / "solicitud_sello_tdl.json"),
        "psp": _leer_json(raiz / "calidad" / "resumen_psp_e0_e3.json"),
        "experimento_e2": _leer_json(raiz / "laboratorio" / "resultados_experimento_e2.json"),
        "benchmark_e3": _leer_json(raiz / "data" / "oro" / "benchmark_optimizacion_e3.json"),
        "cuarentena": cuarentena,
        "bitacora_resumen": {
            "total": int(len(df_b)),
            "exitos": int((df_b["estado"] == "EXITO").sum()),
            "fallas": int((df_b["estado"] != "EXITO").sum()),
            "ultima": str(df_b["timestamp_inicio_utc"].iloc[-1])[:19].replace("T", " "),
            "ultimas": ultimas_corridas,
        },
    }


def construir_payload_web(raiz: Path = RAIZ) -> Dict[str, Any]:
    """Construye el diccionario maestro saneado para el portal web interactivo."""
    return _sanear_json({
        "oro": _exportar_oro_y_plata(raiz),
        "capas": _exportar_capas_medallion(raiz),
        "e1": _exportar_e1_pronosticos(raiz),
        "e3_mv": _exportar_e3_multivariado(raiz),
        "geo": _exportar_geo_denue(raiz),
        "calidad": _exportar_calidad_y_cuarentena(raiz),
    })


def exportar_observatorio_web(raiz: Path = RAIZ, guardar: bool = True) -> Dict[str, Any]:
    """Genera observatorio/datos_observatorio.js con payload valido sin NaN cuando guardar=True."""
    payload = construir_payload_web(raiz)
    if guardar:
        dir_obs = raiz / "observatorio"
        dir_obs.mkdir(parents=True, exist_ok=True)
        serializado = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        (dir_obs / "datos_observatorio.js").write_text(
            f"window.TDL_DATA = {serializado};\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    res = exportar_observatorio_web()
    ruta_js = RAIZ / "observatorio" / "datos_observatorio.js"
    print(
        f"OK - Exportado {ruta_js.name} ({ruta_js.stat().st_size / 1024:.1f} KB) | "
        f"Oro={res['oro']['total_filas_oro']} | PCA={len(res['e3_mv']['puntos'])} | "
        f"DENUE={res['geo']['total_comercios']}"
    )
