# Ficha Técnica del Conjunto de Datos (*Datasheet*): TDL Canastita (Occidente)

Siguiendo la metodología **Datasheets for Datasets** (Gebru et al., 2021) y la norma **ISO/IEC 25012**, esta ficha documenta la motivación, composición, recolección, limpieza, usos apropiados y distribución del dataset certificado en Capa Oro.

---

## 1. Motivación
- **¿Por qué se creó el conjunto de datos?** Para ofrecer a comercios locales, abarroteras, fondas y cocinas económicas del Occidente de México (como el caso piloto *Restaurante Luisiana* en Colima) una fuente única, limpia, auditada y actualizada diariamente de precios mayoristas agropecuarios comparados contra inflación, tipo de cambio y densidad comercial municipal.
- **Creadores y responsables:** Adolfo Rodríguez (`23460528@colima.tecnm.mx`) y Andrea Tairi Velázquez Gallardo (`23460539@colima.tecnm.mx`), laboratorio académico *Trusted Data Lab (TDL)* del TecNM Campus Colima.
- **Financiamiento:** `$0` (infraestructura 100% abierta y fuentes públicas gubernamentales).

---

## 2. Composición
- **Archivos principales:**
  - `data/oro/canasta_occidente_oro.csv` y `data/oro/canasta_occidente_oro.parquet` (**`1,289` observaciones mensuales**, grano `anio_mes x plaza_id x producto`, `34` columnas tipadas, periodo continuo `2022-01` a `2026-12`, `60` meses).
  - `data/plata/canasta_occidente_plata.csv` (**`22,062+` cotizaciones diarias limpias** de centrales de abasto) y `data/cuarentena/rechazos_plata.csv` (**`26` anomalías únicas aisladas** con motivo explícito, cero borrado silencioso).
  - `data/plata/denue_occidente_geo.csv` y `.geojson` (**`17,562` establecimientos comerciales** con cobertura municipal completa en `Colima + Villa de Álvarez` (`3,917`), `Guadalajara` (`7,473`) y `Morelia` (`6,172`), grano `id_denue`, `14` columnas).
  - `data/oro/linaje_oro.json` (grafo de trazabilidad y hashes SHA-256) y [pipeline/diccionario_datos.md](../../pipeline/diccionario_datos.md) (documentación 100% de las 34 columnas).
- **Cobertura geográfica y de productos:**
  - **Plazas mayoristas SNIIM:** Colima (`plaza_id=80`), Guadalajara (`plaza_id=140`) y Morelia (`plaza_id=160`).
  - **6 productos base continuos (2022–2026):** `Aguacate Hass`, `Cebolla Bola` (incluye `Cebolla Bola grande ID 182`), `Chile Serrano`, `Jitomate Saladette`, `Limon con semilla #5` y `Papa Alpha`, más series complementarias captadas en ventana diaria reciente.
- **Datos faltantes conocidos:**
  - Las columnas de variación temporal (`variacion_mom_pct`, `inflacion_mensual_pct`) son estructuralmente nulas en el primer mes de cada serie (`t = 1`), y `variacion_yoy_pct` es nula en los primeros 12 meses (`t = 1..12`).
  - Todas las demás columnas obligatorias presentan **`100.0%` de completitud** (medido por `ISO/IEC 25012`).
- **Privacidad (LFPDPPP):** Cero datos personales identificables (PII). No se almacenan nombres de personas físicas, teléfonos, correos ni direcciones de calle/número.

---

## 3. Proceso de Captura
- **SNIIM (Secretaría de Economía):** Scraping ético diario (`extractores/sniim_canasta.py`) mediante `ExtractorEtico` (`robots.txt` verificado, `User-Agent` institucional y pausa `>= 1.5 s`), con partición anual (`2022..2026`) y optimizado tras experimento $2^3$ a `1 hilo + parser lxml + escritura dual CSV/Parquet`.
- **Banco de México (API SIE):** Descarga automática vía REST API (`extractores/macro_api.py`) de las series `SF43718` (Tipo de cambio FIX promedio mensual) y `SP1` (INPC nacional mensual).
- **INEGI (DENUE v1 + Marco Geoestadístico WSCatGeo):** Captura geoespacial sanitizada (`extractores/denue_geo.py`) con consulta municipal completa (`BuscarAreaAct` en claves `06002`, `06010`, `14039`, `16053`) y polígonos municipales oficiales en CRS `EPSG:4326`.
- **Automatización:** Ejecución diaria programada en `.github/workflows/captura_diaria.yml` (13:00 UTC / 07:00 CST), registrando latencia y estado en `calidad/bitacora_captura.csv` (`100.0%` disponibilidad operativa).

### 3b. Justificación Técnica, Limitaciones Reales por Fuente y Plan B Técnico

| Fuente | Justificación Técnica | Limitaciones Reales (Rate Limits, Cobertura y ToS/`robots.txt`) | Plan B Técnico (Demo Day / Contingencia) |
| :--- | :--- | :--- | :--- |
| **SNIIM (Sec. Economía)** | Única serie oficial diaria y pública de cotizaciones mayoristas por plaza y presentación (`kg`, `caja`, `arpilla`) en México. | `robots.txt` restringe `/Analisis/`, `/*.xls$`; límite práctico de `1,000` filas por consulta ASP.NET y paginación alfabética en lotes recientes; retraso de `1` día hábil en fines de semana/festivos. Mitigación: partición anual `2022..2026` y pausa `>= 1.5 s`. | Re-ejecución offline del flujo `Bronce -> Puerta 1 -> Plata -> Oro` en ~3–4 s sobre `data/bronce/` y copia congelada `data/bronce/sniim_html_snapshot/` sin red. |
| **Banxico SIE (`SF43718`, `SP1`)** | Provee variables exógenas verificables (tipo de cambio USD/MXN e inflación nacional INPC) en tiempo real vía REST JSON. | Requiere `Bmx-Token` (protegido en `.env` y GitHub Secrets); límite por ventana; `SP1` tiene publicación mensual con rezago de cierre respecto a precios diarios del mes en curso. | Respaldo automático en `extractores/macro_api.py` hacia API abierta Frankfurter / World Bank, lectura de histórico local `data/bronce/macro_api/` e imputación causal `ffill` sin *data leakage*. |
| **INEGI DENUE v1 + MGEM (`EPSG:4326`)** | Cuantifica demanda comercial direccionable (`fruterías`, `abarrotes`, `cocinas`) con geometría municipal oficial bajo Libre Uso MX. | Throttling suave ante ráfagas (`pausa >= 4.0 s` + backoff exponencial ante HTTP `429`); subregistro natural del comercio ambulante informal; campos crudos incluyen PII de micronegocios familiares (`Telefono`, `Correo_e`, `Calle`, `Num_Exterior`, `CP`, `Razon_social`) suprimidos antes de guardar en Bronce (`0` PII). | Uso directo de respaldos validados locales (`data/bronce/denue_inegi/denue_occidente_raw.csv` y `municipios_occidente.geojson`) + portal web autónomo `observatorio/index.html`. |

---

## 4. Preprocesamiento, Puertas de Calidad y Linaje
1. **Puerta 1 (`pipeline/limpieza_plata.py`):** Valida formato de fechas (`2020–2027`), positividad de precios (`> 0`), coherencia lógica ($P_{\min} \le P_{\text{frecuente}} \le P_{\max}$), homologa entidades regionales (`"Tomate Saladette"` -> `"Jitomate Saladette"`) y deduplica por observación diaria. Cualquier registro inválido **se envía a `data/cuarentena/rechazos_plata.csv`** con motivo explícito (nunca borrado silencioso).
2. **Tratamiento de atípicos:** Etiquetado por rango intercuartílico (**IQR**) por grupo `(producto, plaza_id)`, generando `precio_frecuente_limpio` sin alterar el valor bruto auditado `precio_frecuente_mxn`.
3. **Unión espacial (`pipeline/enriquecer_geo.py`):** Validación geográfica dentro de México (`14°–33° N`, `86°–119° W`), `within` punto-en-polígono (`100.0%` de emparejamiento) y distancia Haversine a la Central de Abasto.
4. **Linaje por registro (`pipeline/construir_oro.py`):** Cada fila incluye `_linaje_fuente_precios`, `_linaje_fuente_macro`, `_linaje_fuente_geo`, `_linaje_fecha_captura_sniim`, `_linaje_fecha_proceso_oro_utc` y `_linaje_version_pipeline`.

---

## 5. Usos Recomendados y Usos NO Recomendados
- **Usos recomendados:**
  - Planeación de compras, cobertura de inventario y comparación regional mayorista para cocinas económicas, restaurantes, tianguis y abarroteras.
  - Modelado de series de tiempo agroalimentarias, análisis multivariado regional (PCA/MANOVA) y estudios académicos reproducibles sobre inflación alimentaria.
- **Usos NO recomendados:**
  - **No inferir precios minoristas de mostrador al consumidor final** (los datos reflejan cotizaciones **mayoristas** por caja, arpilla o kilogramo en Centrales de Abasto).
  - **No utilizar como prospección telefónica o de domicilio** (PII suprimida deliberadamente bajo LFPDPPP).
  - **No extrapolar densidad DENUE al comercio ambulante informal** (el inventario municipal de `17,562` unidades representa un piso formal censado) ni comparar en bruto productos agregados de ventana reciente frente a los 6 insumos base históricos de 60 meses (`2022–2026`).

---

## 6. Distribución y Mantenimiento
- **Licencia:** `CC BY 4.0` compatible con Libre Uso MX (ver [LICENSE-DATA.md](../../LICENSE-DATA.md)).
- **Acceso público:** Repositorio oficial en GitHub (`AdolfOrtega/tdl-canastita-proyecto`), tablero interactivo Streamlit con botón de descarga directa y scripts reproducibles con verificación `pytest` y `Puerta 2 CI`.
- **Mantenimiento:** Actualización diaria automatizada vía GitHub Actions y verificación continua de integridad ISO/IEC 25012 (`>= 95%` completitud obligatoria, `0` secretos, `0` PII).
