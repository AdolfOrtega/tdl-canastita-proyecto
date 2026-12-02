"""
tests/test_tablero_e2e.py
Pruebas funcionales End-to-End (E2E) del tablero interactivo Streamlit usando AppTest.
Valida renderizado sin excepciones de las 7 pestanas, filtros de mercado, pronosticos,
mapa geoespacial DENUE-INEGI, mapa PCA/MANOVA y simulador de ROI E4.
"""

from pathlib import Path
from streamlit.testing.v1 import AppTest

RUTA_APP = Path(__file__).resolve().parent.parent / "tablero" / "app.py"


def test_tablero_renderiza_7_pestanas_sin_excepciones():
    """Verifica que el tablero cargue sus 7 vistas, KPIs y selectores sin errores."""
    at = AppTest.from_file(str(RUTA_APP), default_timeout=30)
    at.run()

    assert len(at.exception) == 0, f"Excepciones en renderizado inicial: {at.exception}"
    assert len(at.tabs) == 7
    assert len(at.metric) >= 28
    assert len(at.sidebar.selectbox[1].options) == 6


def test_tablero_interaccion_filtros_mapa_y_pca():
    """Prueba cambios interactivos de moneda, plazas, productos, DENUE, PCA E3 y simulador E4."""
    at = AppTest.from_file(str(RUTA_APP), default_timeout=30)
    at.run()

    # Cambiar moneda a USD y verificar estabilidad
    at.sidebar.radio[0].set_value("Dólares Americanos (USD)").run()
    assert len(at.exception) == 0

    # Probar escala Nominal SNIIM vs Equivalente por kg
    at.sidebar.radio[1].set_value("Nominal SNIIM (por caja / arpilla / kg)").run()
    assert len(at.exception) == 0
    at.sidebar.radio[1].set_value("Equivalente por Kilogramo ($/kg)").run()
    assert len(at.exception) == 0

    # Probar combinacion critica Morelia/Guadalajara + Cebolla Bola sin pantallas vacias
    at.sidebar.selectbox[1].set_value("Cebolla Bola").run()
    for plaza in ["Morelia", "Guadalajara", "Todas las Plazas (Comparativo)", "Colima"]:
        at.sidebar.selectbox[0].set_value(plaza).run()
        assert len(at.exception) == 0

    # Probar los 6 insumos y las 3 plazas en Laboratorio de Pronosticos (Pestana 2)
    assert len(at.selectbox[0].options) == 6
    assert set(at.selectbox[1].options) == {"Colima", "Guadalajara", "Morelia"}
    for prod in ["Jitomate Saladette", "Limon con semilla #5", "Aguacate Hass", "Cebolla Bola", "Chile Serrano", "Papa Alpha"]:
        at.selectbox[0].set_value(prod).run()
        assert len(at.exception) == 0
    for plaza_p in ["Colima", "Guadalajara", "Morelia"]:
        at.selectbox[1].set_value(plaza_p).run()
        assert len(at.exception) == 0

    # Probar ciudades y categorias en Mapa Geoespacial DENUE (Pestana 4)
    for ciudad_geo in ["Colima", "Guadalajara", "Morelia"]:
        at.selectbox[2].set_value(ciudad_geo).run()
        assert len(at.exception) == 0
        for cat in at.selectbox[3].options[:2]:
            at.selectbox[3].set_value(cat).run()
            assert len(at.exception) == 0

    # Probar selectores del Mapa Multivariado PCA (Pestana 6)
    at.selectbox[4].set_value("Producto Canastita").run()
    assert len(at.exception) == 0
    at.selectbox[5].set_value("Aguacate Hass").run()
    assert len(at.exception) == 0

    # Probar sliders del Simulador ROI (Pestana 7) y boton demo presente
    assert len(at.slider) >= 2
    at.slider[0].set_value(50000).run()
    assert len(at.exception) == 0
    assert any("Ejecutar Pipeline Medallion" in b.label for b in at.button)

    # Verificar que al activar catalogo secundario SNIIM aparezcan los demas productos
    at.sidebar.checkbox[0].set_value(True).run()
    assert len(at.exception) == 0
    assert len(at.sidebar.selectbox[1].options) > 6


def test_tablero_menu_lateral_capas_medallion():
    """Valida el menu lateral dedicado para Capa Bronce, Capa Plata y Capa Oro."""
    at = AppTest.from_file(str(RUTA_APP), default_timeout=30)
    at.run()
    assert len(at.sidebar.radio) >= 3

    for opcion in at.sidebar.radio[2].options:
        at.sidebar.radio[2].set_value(opcion).run()
        assert len(at.exception) == 0, f"Excepcion al abrir {opcion}: {at.exception}"
