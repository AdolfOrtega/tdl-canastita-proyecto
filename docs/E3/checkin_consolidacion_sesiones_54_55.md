# Check-In de Consolidación Técnica — Sesiones #54 y #55 (Ingeniería de Datos)

**Proyecto Integrador:** Trusted Data Lab — *TDL Canastita (Occidente: Colima, Guadalajara y Morelia)*  
**Carrera:** Ingeniería en Informática (TecNM Campus Colima · Grupo LCNT)  
**Integrantes:** Adolfo Rodríguez (`23460528@colima.tecnm.mx`) y Andrea Tairi Velázquez Gallardo (`23460539@colima.tecnm.mx`)  
**Fecha de consolidación:** Miércoles 2 de diciembre de 2026  
**Repositorio:** `https://github.com/AdolfOrtega/tdl-canastita-proyecto`  

---

## Bloque 1: Blindaje del Caso de Negocio, Demo en Vivo y Dominio Cruzado

### 1.1 Defensa de la pregunta de Ingeniería de Datos: *¿De dónde sacaste esos datos?*
1. **Tres fuentes oficiales públicas de costo `$0`:**
   - **SNIIM (Secretaría de Economía):** Scraping HTML diario (`extractores/sniim_canasta.py`) mediante `ExtractorEtico` (`extractores/base.py`), que consulta `urllib.robotparser`, declara `User-Agent` institucional y respeta pausa `>= 1.5 s`. Precedente real: al detectar `Disallow: /` en `archive-api.open-meteo.com`, el propio extractor bloqueó la fuente sin evadir `robots.txt`.
   - **Banco de México (API SIE):** Consulta autenticada REST JSON (`extractores/macro_api.py`, token en `.env` y GitHub Secrets) de las series `SF43718` (Tipo de Cambio FIX diario) y `SP1` (INPC mensual nacional).
   - **INEGI DENUE v1 + Marco Geoestadístico (`WSCatGeo`):** Captura municipal completa (`BuscarAreaAct` en claves `06002`, `06010`, `14039`, `16053` = `17,562` unidades económicas) sanitizada antes de escribir en Bronce (`0` teléfonos, `0` correos, `0` calles personales).
2. **Flujo Medallion con trazabilidad y cero borrado silencioso (`Bronce -> Plata -> Oro`):**
   - **Capa Bronce (`data/bronce/`):** Conserva los crudos diarios y el histórico particionado año por año (`2022..2026`, `20,217` filas SNIIM sin truncamiento de `1,000` filas) con `.meta.json` e integridad `SHA-256`.
   - **Puerta 1 y Cuarentena (`pipeline/limpieza_plata.py`):** Valida positividad, coherencia lógica ($P_{\min} \le P_{\text{frec}} \le P_{\max}$), fechas válidas y reparación UTF-8 (`reparar_mojibake`); todo registro corrupto se aísla con motivo explícito en [rechazos_plata.csv](../../data/cuarentena/rechazos_plata.csv) (`26` rechazos únicos auditados). Entrega **`22,062+`** filas limpias en Plata y **`17,562`** comercios unidos espacialmente (`within`, `EPSG:4326`, `100.0%`).
   - **Capa Oro (`pipeline/construir_oro.py`):** Agrega `anio_mes x plaza_id x producto` (**`1,289`** filas en `60` meses `2022-01` a `2026-12`), cruza dólar FIX e INPC, normaliza presentaciones (`9` a `50 kg`) a equivalente `$/kg`, y sella columnas `_linaje_*` + [linaje_oro.json](../../data/oro/linaje_oro.json).

### 1.2 Plan B Técnico en Caso de Límite de Peticiones o Indisponibilidad de APIs
El detalle completo vive en [docs/etica-datos.md](../etica-datos.md) (Sección 6) y [docs/E3/datasheet_canasta_oro.md](datasheet_canasta_oro.md) (Sección 3b):
- **Nivel 1 (SNIIM):** Si `economia-sniim.gob.mx` cae o responde lento, el pipeline `limpieza_plata.py -> construir_oro.py -> auditor_tdl.py . --sello` se ejecuta localmente en `~3–4 s` sobre `data/bronce/` y la copia HTML congelada en `data/bronce/sniim_html_snapshot/`.
- **Nivel 2 (Banxico SIE):** Respaldo automático en `extractores/macro_api.py` hacia API abierta alternativa o lectura local en `data/bronce/macro_api/` con imputación causal `ffill`.
- **Nivel 3 (INEGI DENUE):** Pausa `>= 4.0 s` + backoff exponencial ante HTTP `429` y respaldo geoespacial completo en `data/bronce/denue_inegi/denue_occidente_raw.csv` + `municipios_occidente.geojson`.
- **Nivel 4 (Tablero Dual):** Además de Streamlit (`tablero/app.py`), el portal autónomo [observatorio/index.html](../../observatorio/index.html) funciona offline con `datos_observatorio.js`.

### 1.3 Verificación de Dominio Cruzado (Preguntas Cruzadas Adolfo <-> Andrea)

| Tema Técnico | Qué Debe Explicar **Andrea (Statistician)** | Qué Debe Explicar **Adolfo (Data Engineer)** | Código / Evidencia |
| :--- | :--- | :--- | :--- |
| **Extracción ética y rate limits** | Cómo `ExtractorEtico` valida `robots.txt`, pausa `1.5 s` (`4.0 s` en DENUE) y bloqueó `open-meteo.com`. | Cómo `sniim_canasta.py` evita el límite de `1,000` filas de ASP.NET particionando por año e ID `182`. | [extractores/base.py](../../extractores/base.py) · [extractores/sniim_canasta.py](../../extractores/sniim_canasta.py) |
| **Limpieza, Mojibake y Puerta 1** | Por qué $P_{\max} < P_{\min}$ o mojibake distorsionan grupos estadísticos y cómo Puerta 1 aísla sin borrar. | Implementación de `reparar_mojibake()`, marcado `es_atipico_iqr` sin alterar el crudo y cuarentena auditable. | [pipeline/limpieza_plata.py](../../pipeline/limpieza_plata.py) |
| **Privacidad LFPDPPP (`0` PII)** | Que los análisis multivariados y geo usan agregados municipales sin atributos de personas físicas. | Lista exacta de columnas excluidas antes de Bronce (`Telefono`, `Correo_e`, `Calle`, `Num_Exterior`, `CP`, `Razon_social`). | [extractores/denue_geo.py](../../extractores/denue_geo.py) · [docs/etica-datos.md](../etica-datos.md) |
| **Optimización E3 (`-24.74%` t / `-98.01%` disco)** | Que el factorial `2^3` demostró contención GIL en `4 hilos` (`F = 500.52, p < 0.001`) favor de `1 hilo + lxml`. | Adopción en producción con fallback `html.parser`/CSV y benchmark reproducible de `8` repeticiones. | [docs/E3/optimizacion_pipeline_e3.md](optimizacion_pipeline_e3.md) |

---

## Bloque 2: Datasheet, Licencia Abierta, Privacidad y Optimización Medida

### 2.1 Dataset Publicado, Licencia y Limitaciones
- **Licencia abierta visible:** Creative Commons Atribución 4.0 Internacional (`CC BY 4.0`), compatible con Libre Uso MX, declarada en [LICENSE-DATA.md](../../LICENSE-DATA.md) y enlazada con botón de descarga directa en el tablero.
- **Ficha técnica (*Datasheet*):** [docs/E3/datasheet_canasta_oro.md](datasheet_canasta_oro.md) (motivación, composición de `1,289` filas en Oro y `17,562` unidades DENUE, captura, Puerta 1, limitaciones reales por fuente, usos recomendados y no recomendados).
- **Diccionario de datos (v3.1):** [pipeline/diccionario_datos.md](../../pipeline/diccionario_datos.md) (`100%` de columnas documentadas en Plata, Oro, DENUE Geo, Linaje JSON y Cuarentena).
- **Seguridad y privacidad (`Puerta 2 CI`):** `0` campos PII (`Telefono`, `Correo_e`, `Calle`, `Num_Exterior`, `CP`, `Razon_social` excluidos de origen), `0` secretos y `0` rutas locales filtradas.

### 2.2 Evidencia de Optimización Medida (Antes vs. Después)

| Métrica Medida | Antes (E1 / Piloto E2) | Después (E3 / Consolidado E4) | Impacto Cuantitativo |
| :--- | :---: | :---: | :---: |
| **Tiempo completo de flujo** (`Scraping + Medallion I/O`, `8` réplicas) | `1.2970 s` | **`0.9761 s`** | **`-24.74%` tiempo** |
| **Peso total en disco** (`Bronce + Plata + Oro`) | `10,610.00 KB` | **`210.86 KB`** (`Parquet`) | **`-98.01%` almacenamiento** |
| **Tasa de error de parseo / paridad de filas** | `0.0%` (`4,846` filas) | **`0.0%`** (`4,846` == `4,846`) | **`100%` integridad** |
| **Errores de texto (`mojibake` UTF-8/latin-1)** | `19` productos corruptos | **`0` corruptos** | **`-100%` errores de texto** |
| **Completitud histórica SNIIM (`2022–2026`)** | `13,647` filas (tope `1,000` / consulta) | **`20,217` hist. + `22,062+` Plata** | **`+48.1%` cobertura histórica** |
| **Cobertura comercial DENUE (`0` PII)** | `9,650` (radio `2.5 km`) | **`17,562`** (`BuscarAreaAct` 4 municipios, `100% within`) | **`+82.0%` cobertura regional** |
| **Calidad de datos ISO/IEC 25012 & ISO/IEC 25010** | Baseline E1 sin auditor automatizado | **`99.67%`** (`25012`) · **`98.23%`** (`25010`) | **Sello TDL `6/6` (`Apto=True`)** |

---

## Pre-Auditoría Cruzada Express: Observaciones Detectadas y Corregidas

1. **Tope oculto de `1,000` filas en SNIIM y pérdida de `Cebolla Bola grande (182)`:** Al auditar huecos temporales en Guadalajara/Morelia, se implementó partición anual (`2022..2026`) e inclusión del ID `182` en `extractores/sniim_canasta.py` y `pipeline/limpieza_plata.py`, habilitando los `6` insumos continuos y `18` series pronosticadas (`3 plazas x 6 insumos`).
2. **Desfase numérico entre cobertura real y documentación de *Datasheet* / Diccionario:** Se actualizaron [docs/E3/datasheet_canasta_oro.md](datasheet_canasta_oro.md), [pipeline/diccionario_datos.md](../../pipeline/diccionario_datos.md) y [LICENSE-DATA.md](../../LICENSE-DATA.md) para reflejar los `1,289` registros mensuales de Oro, los `17,562` comercios municipales DENUE (`BuscarAreaAct`), las `26` anomalías únicas en cuarentena y las limitaciones reales + Plan B por fuente.
3. **Trazabilidad explícita de commits en Relatoría E3:** Se agregaron enlaces HTTPS directos a cada commit clave en [docs/relatoria-E3.md](../relatoria-E3.md) y el detalle de optimización de calidad en [docs/E3/optimizacion_pipeline_e3.md](optimizacion_pipeline_e3.md).
