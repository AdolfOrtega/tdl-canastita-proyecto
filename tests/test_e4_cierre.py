"""
tests/test_e4_cierre.py
Suite de verificacion automatizada para Entrega E4 (Cierre Final y Demo Day):
- Existencia y contenido no vacio de entregables E4, presentacion HTML y relatoria final.
- Referencias validas de graficas en presentacion_demo_day.html.
- Enlaces locales Markdown validos sin rutas absolutas locales en README.md y docs/.
"""

import json
import re
from pathlib import Path

from pipeline.exportar_web_observatorio import exportar_observatorio_web

RAIZ = Path(__file__).resolve().parent.parent


def test_entregables_e4_completos_y_reflexiones_individuales():
    """Verifica que todos los entregables obligatorios de E4 existan con contenido valido."""
    requeridos = [
        RAIZ / "docs" / "E4" / "ENTREGA.md",
        RAIZ / "docs" / "E4" / "reporte_inteligencia_cliente.md",
        RAIZ / "docs" / "E4" / "reporte_tecnico_final.md",
        RAIZ / "docs" / "E4" / "modelo_negocio.md",
        RAIZ / "docs" / "E4" / "guion_video_portafolio_2min.md",
        RAIZ / "docs" / "E4" / "presentacion_demo_day.html",
        RAIZ / "docs" / "relatoria-final-E4.md",
    ]
    for ruta in requeridos:
        assert ruta.exists(), f"Falta entregable obligatorio E4: {ruta}"
        assert len(ruta.read_text(encoding="utf-8").strip()) > 300

    relatoria = (RAIZ / "docs" / "relatoria-final-E4.md").read_text(encoding="utf-8")
    assert "Reflexión Individual: Adolfo Rodríguez" in relatoria
    assert "Reflexión Individual: Andrea Tairi Velázquez Gallardo" in relatoria


def test_presentacion_demo_day_referencia_graficas_existentes():
    """Valida que presentacion_demo_day.html incluya sus 7 slides y graficas existentes."""
    html_path = RAIZ / "docs" / "E4" / "presentacion_demo_day.html"
    html = html_path.read_text(encoding="utf-8")
    assert html.count('<section class="slide') == 7

    imgs = re.findall(r'src="([^"]+\.png)"', html)
    assert len(imgs) >= 6
    for rel_src in imgs:
        objetivo = (html_path.parent / rel_src).resolve()
        assert objetivo.exists(), f"Imagen faltante en presentacion HTML: {rel_src}"


def test_enlaces_markdown_readme_y_docs_validos():
    """Comprueba que todos los enlaces relativos Markdown en README y docs resuelvan."""
    archivos_md = [RAIZ / "README.md"] + sorted((RAIZ / "docs").rglob("*.md"))
    patron = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
    rotos = []
    for md_path in archivos_md:
        texto = md_path.read_text(encoding="utf-8")
        for href in patron.findall(texto):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            target = (md_path.parent / href).resolve()
            if not target.exists():
                rotos.append(f"{md_path.relative_to(RAIZ)} -> {href}")
    assert not rotos, f"Enlaces Markdown rotos detectados: {rotos}"


def test_portal_web_observatorio_datos_validos():
    """Verifica el portal web HTML/JS y la integridad JSON sin NaN del exportador."""
    html_web = RAIZ / "observatorio" / "index.html"
    js_datos = RAIZ / "observatorio" / "datos_observatorio.js"
    assert html_web.exists() and len(html_web.read_text(encoding="utf-8")) > 5000
    assert js_datos.exists()

    crudo = js_datos.read_text(encoding="utf-8").strip()
    assert crudo.startswith("window.TDL_DATA = ") and crudo.endswith(";")
    assert "NaN" not in crudo
    objeto = json.loads(crudo[len("window.TDL_DATA = "):-1])
    assert objeto["oro"]["total_filas_oro"] >= 900
    primero = objeto["oro"]["registros"][0]
    assert {"pres", "kg", "mxn_kg", "usd_kg"}.issubset(primero.keys())
    assert {"bronce", "cuarentena", "plata", "oro"}.issubset(objeto["capas"].keys())
    for capa_k in ("bronce", "cuarentena", "plata", "oro"):
        assert len(objeto["capas"][capa_k]["muestras"]) >= 1
    assert any("LUISIANA" in p["nom"].upper() for p in objeto["geo"]["muestras"]["Colima"])
    for plaza_g in ("Colima", "Guadalajara", "Morelia"):
        assert any("ABASTO" in p["nom"].upper() for p in objeto["geo"]["muestras"][plaza_g])
    assert len(objeto["e3_mv"]["puntos"]) >= 600
    assert objeto["geo"]["total_comercios"] >= 9000

    res = exportar_observatorio_web(RAIZ, guardar=False)
    assert res["calidad"]["sello_tdl"]["apto_sello_tdl"] is True
