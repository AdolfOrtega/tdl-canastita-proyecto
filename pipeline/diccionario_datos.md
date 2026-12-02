# Diccionario de Datos — Capas Plata y Oro (TDL Canastita)

**Proyecto:** Trusted Data Lab — Canastita (Occidente)  
**Institución:** Instituto Tecnológico de Colima (TecNM)  
**Equipo:** Adolfo Rodríguez (Ingeniería de Datos) y Andrea Tairi Velázquez Gallardo (Análisis Estadístico)  
**Fecha:** Diciembre 2026  
**Versión:** 3.1 (Consolidación E3/E4 — Dataset Abierto y Cobertura Municipal Completa)

---

## 1. Arquitectura Medallion del Proyecto

El observatorio sigue el patrón de arquitectura Medallion para garantizar el linaje, la auditabilidad y la confianza de los datos:

1. **Capa Bronce (`data/bronce/`):** Almacén de ingestión cruda en formatos CSV + Parquet optimizado (`lxml`, 1 hilo) con metadatos JSON y bitácora de extracción.
2. **Capa Plata (`data/plata/`):** Almacén limpio, deduplicado, tipado, estandarizado a nivel regional, con tratamiento y etiquetado de anomalías (IQR) y filtrado por Puerta 1.
3. **Capa Oro (`data/oro/`):** Tabla dimensional analítica mensual integrada con indicadores macroeconómicos de Banco de México (tipo de cambio FIX e INPC) y métricas derivadas (variaciones intermensuales MoM, anuales YoY, precios en USD y spreads).
4. **Almacén de Cuarentena (`data/cuarentena/`):** Repositorio de auditoría de registros rechazados por Puerta 1 con motivo de fallo y marca temporal.

---

## 2. Diccionario de Datos — Capa Plata

* **Archivo:** `data/plata/canasta_occidente_plata.csv` (y `.parquet` en entornos con soporte).
* **Grano:** Una cotización mayorista diaria por mercado, producto, variedad/calidad y origen.
* **Total registros:** `22,062+` observaciones limpias (periodo continuo `2022-01` a `2026-12`).

| Nombre de Columna | Tipo de Dato | Nulos Permitidos | Descripción de Negocio | Rango o Valores Válidos | Ejemplo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fecha_observacion_raw` | String | No | Fecha original registrada en la fuente SNIIM. | Formato `DD/MM/YYYY` | `"05/01/2024"` |
| `fecha` | Date / String | No | Fecha normalizada de la cotización mayorista. | `2022-01-01` a `2026-11-30` | `"2024-01-05"` |
| `fecha_iso` | String | No | Fecha en formato ISO 8601 (`YYYY-MM-DD`). | `YYYY-MM-DD` | `"2024-01-05"` |
| `anio_mes` | String | No | Período mensual de la cotización. | Formato `YYYY-MM` | `"2024-01"` |
| `plaza_id` | Integer | No | Identificador numérico oficial de la plaza según SNIIM. | 80, 140, 160 | `80` |
| `estado` | String | No | Entidad federativa donde se ubica el centro mayorista. | Colima, Jalisco, Michoacán | `"Colima"` |
| `ciudad` | String | No | Ciudad sede del mercado de abasto. | Colima, Guadalajara, Morelia | `"Colima"` |
| `nombre_plaza` | String | No | Nombre descriptivo del centro de distribución o abasto. | Texto descriptivo | `"Colima: Centros de distribucion de Colima"` |
| `producto` | String | No | Nombre homologado del producto agropecuario de la canasta. | Jitomate Saladette, Limon con semilla #5, Aguacate Hass, etc. | `"Jitomate Saladette"` |
| `calidad` | String | Sí | Clasificación de calidad comercial según el mayorista. | Primera, Segunda, S/C | `"Primera"` |
| `presentacion` | String | Sí | Unidad de comercialización mayorista. | Kilogramo, Caja, Arpilla | `"Kilogramo"` |
| `origen` | String | Sí | Estado de la República de procedencia del cultivo. | Michoacán, Sinaloa, Colima, etc. | `"Sinaloa"` |
| `precio_min_mxn` | Float | No | Precio mínimo observado por kilogramo en el día (MXN). | `> 0`, `<= precio_frecuente` | `20.0` |
| `precio_max_mxn` | Float | No | Precio máximo observado por kilogramo en el día (MXN). | `>= precio_frecuente` | `25.0` |
| `precio_frecuente_mxn` | Float | No | Precio modal o más común de transacción comercial (MXN). | `precio_min <= P <= precio_max` | `22.0` |
| `precio_frecuente_limpio` | Float | No | Precio frecuente acotado a los límites del método IQR para estabilidad en modelado estadístico. | `> 0` | `22.0` |
| `es_atipico_iqr` | Boolean | No | Bandera que indica si el precio observado se clasifica como outlier estadístico ($> Q3 + 1.5 \times IQR$ o $< Q1 - 1.5 \times IQR$). | `True`, `False` | `False` |
| `observaciones` | String | Sí | Notas adicionales registradas por el analista de mercado. | Texto libre | `""` |
| `_fuente` | String | No | Identificador del sistema de origen. | `"SNIIM_SE"` | `"SNIIM_SE"` |
| `_url_origen` | String | No | URL del portal gubernamental de donde se extrajo. | URL válida | `"http://www.economia-sniim.gob.mx/..."` |
| `_capturado_en_utc` | String | No | Marca temporal UTC en la que el observatorio extrajo el registro. | Formato ISO 8601 UTC | `"2026-11-12T20:40:28+00:00"` |

---

## 3. Diccionario de Datos — Capa Oro

* **Archivo:** `data/oro/canasta_occidente_oro.csv` (y `.parquet` en entornos con soporte).
* **Grano:** Una observación mensual agregada por mercado (`plaza_id`) y producto agropecuario (`producto`).
* **Total registros:** `1,289` registros mensuales consolidados (`2022-01` a `2026-12`, `60` meses).

| Nombre de Columna | Tipo de Dato | Nulos Permitidos | Fórmula o Método de Derivación | Descripción de Negocio | Ejemplo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `anio_mes` | String | No | Extracción de período (`YYYY-MM`). | Mes de referencia de la canasta. | `"2024-03"` |
| `plaza_id` | Integer | No | Clave oficial de la plaza. | Identificador del centro de abasto. | `80` |
| `ciudad` | String | No | Homologación regional. | Ciudad sede del mercado mayorista. | `"Colima"` |
| `nombre_plaza` | String | No | Catálogo de plazas. | Nombre oficial del centro de distribución. | `"Colima: Centros de distribucion de Colima"` |
| `producto` | String | No | Homologación regional. | Insumo agropecuario clave. | `"Limon con semilla #5"` |
| `precio_promedio_mxn` | Float | No | $\frac{1}{N} \sum P_{\text{frecuente}}$ | Precio promedio mensual observado (pesos/kg). | `28.50` |
| `precio_limpio_promedio_mxn` | Float | No | $\frac{1}{N} \sum P_{\text{limpio}}$ | Precio promedio mensual mitigando distorsiones extremas IQR. | `28.20` |
| `precio_mediana_mxn` | Float | No | $\text{Mediana}(P_{\text{frecuente}})$ | Mediana mensual de cotizaciones (pesos/kg). | `28.00` |
| `precio_min_mes` | Float | No | $\min(P_{\text{min}})$ | Precio piso observado en el mes. | `24.00` |
| `precio_max_mes` | Float | No | $\max(P_{\text{max}})$ | Precio techo observado en el mes. | `34.00` |
| `volatilidad_precio_std` | Float | No | $\sigma(P_{\text{frecuente}})$ | Desviación estándar de los precios en el mes. | `2.45` |
| `num_observaciones` | Integer | No | $\text{Count}(*)$ | Número de cotizaciones registradas en el mes. | `22` |
| `conteo_atipicos_iqr` | Integer | No | $\sum \text{es\_atipico\_iqr}$ | Cantidad de días del mes con precios atípicos. | `1` |
| `spread_mensual_mxn` | Float | No | $P_{\max} - P_{\min}$ | Amplitud o brecha de precios en el mercado local. | `10.00` |
| `spread_pct` | Float | No | $\frac{\text{spread}}{P_{\text{promedio}}} \times 100$ | Porcentaje del spread respecto al precio promedio. | `35.09` |
| `tipo_cambio_fix_promedio` | Float | No | Join mensual con Banxico (SF43718). | Tipo de cambio FIX promedio del mes (USD/MXN). | `16.8520` |
| `inpc_mensual` | Float | No | Join mensual con Banxico (SP1). | Índice Nacional de Precios al Consumidor. | `134.120` |
| `precio_usd` | Float | No | $\frac{P_{\text{promedio}}}{\text{TC\_FIX}}$ | Precio mayorista equivalente en dólares por kilogramo. | `1.6912` |
| `variacion_mom_pct` | Float | Sí (1er mes) | $\frac{P_t - P_{t-1}}{P_{t-1}} \times 100$ | Tasa de variación porcentual intermensual. | `+12.40` |
| `variacion_yoy_pct` | Float | Sí (<12 meses)| $\frac{P_t - P_{t-12}}{P_{t-12}} \times 100$ | Tasa de variación porcentual anualizada. | `-8.50` |
| `media_movil_3m` | Float | No | Rolling 3 meses de $P_{\text{promedio}}$ | Tendencia suavizada trimestral del insumo. | `26.80` |
| `inflacion_mensual_pct` | Float | Sí (1er mes) | $\frac{\text{INPC}_t - \text{INPC}_{t-1}}{\text{INPC}_{t-1}} \times 100$ | Tasa de inflación mensual general de la economía. | `+0.45` |
| `comercios_denue_radio` | Integer | No | $\text{Count}(id\_denue)$ por `plaza_id` | Total de establecimientos comerciales de la cadena agroalimentaria captados en la ciudad sede. | `3917` |
| `fruterias_mercados_cercanos` | Integer | No | Suma donde categoría = Frutería / Mercado | Puntos de abasto minorista de fruta y verdura en el municipio sede. | `217` |
| `cocinas_restaurantes_cercanos` | Integer | No | Suma donde categoría = Cocina / Restaurante | Establecimientos de comida preparada que demandan insumos frescos. | `2385` |
| `abarrotes_cercanos` | Integer | No | Suma donde categoría = Abarrotes | Misceláneas y tiendas de abarrotes de barrio en el municipio sede. | `1315` |
| `distancia_media_abasto_km` | Float | No | $\text{Media}(\text{Haversine}(lat, lon, \text{Central}))$ | Distancia promedio (km) desde los comercios hasta la Central de Abasto. | `4.23` |
| `cvegeo_sede` | String | No | Moda de `cvegeo_mun` tras unión espacial | Clave geoestadística municipal oficial del INEGI (Marco Geoestadístico). | `"06002"` |
| `_linaje_fuente_precios` | String | No | Constante de origen de cotizaciones | Identificador de la fuente oficial de precios mayoristas. | `"SNIIM_SE"` |
| `_linaje_fuente_macro` | String | No | Constante de origen macroeconómico | Series oficiales de Banco de México integradas (`SF43718`, `SP1`). | `"BANXICO_SIE_SF43718_SP1"` |
| `_linaje_fuente_geo` | String | No | Identificador de origen espacial | Fuente comercial y cartográfica oficial (`INEGI DENUE v1 + MGEM`). | `"INEGI_DENUE_v1_MGEM"` |
| `_linaje_fecha_captura_sniim` | String | No | $\max(\text{\_capturado\_en\_utc})$ del grupo | Marca temporal UTC exacta de captura del registro SNIIM más reciente del grupo. | `"2026-11-19T21:12:48+00:00"` |
| `_linaje_fecha_proceso_oro_utc` | String | No | Timestamp UTC de ejecución Oro | Fecha y hora UTC de consolidación del lote analítico en Capa Oro. | `"2026-11-27T00:00:00+00:00"` |
| `_linaje_version_pipeline` | String | No | Control de versión de esquema | Versión del pipeline Medallion que generó el registro. | `"3.0-E3"` |

---

## 3b. Capa Plata Geoespacial (`data/plata/denue_occidente_geo.csv` y `.geojson`)

* **Grano:** Un establecimiento comercial único (`id_denue`) sanitizado de datos personales (LFPDPPP) y enriquecido por unión espacial `within` con el Marco Geoestadístico Nacional INEGI (CRS `EPSG:4326`).
* **Total registros:** `17,562` unidades económicas únicas (`Colima + Villa de Álvarez`: `3,917`; `Guadalajara`: `7,473`; `Morelia`: `6,172`) con `0` PII (LFPDPPP).
* **Fuentes:** API DENUE v1 (`BuscarAreaAct` municipal completo en claves `06002`, `06010`, `14039`, `16053` por `frutas`, `abarrotes`, `restaurante`) + INEGI WSCatGeo polígonos municipales.

| Nombre de Columna | Tipo de Dato | Descripción de Negocio / Regla de Derivación | Ejemplo |
| :--- | :--- | :--- | :--- |
| `id_denue` | String | Identificador único DENUE del establecimiento comercial (deduplicado). | `"318244"` |
| `nombre_comercial` | String | Denominación comercial pública sin razón social personal. | `"FRUTERIA DELTA"` |
| `clase_actividad` | String | Clasificación SCIAN oficial del establecimiento. | `"Comercio al por menor de frutas..."` |
| `giro_consulta` | String | Palabra clave de extracción (`frutas`, `abarrotes`, `restaurante`). | `"frutas"` |
| `estrato_personal` | String | Rango censal de tamaño del negocio por personal ocupado. | `"0 a 5 personas"` |
| `plaza_id` | Integer | Plaza mayorista de referencia (`80`, `140`, `160`). | `80` |
| `ciudad_plaza` | String | Ciudad sede (`Colima`, `Guadalajara`, `Morelia`). | `"Colima"` |
| `colonia` | String | Asentamiento o colonia comercial sin calle ni número exterior/interior. | `"CENTRO"` |
| `latitud`, `longitud` | Float | Coordenadas geográficas validadas en territorio nacional (`EPSG:4326`). | `19.2414`, `-103.7223` |
| `cvegeo_mun` | String | Clave geoestadística municipal asignada mediante `sjoin` (`within`). | `"06002"` |
| `nombre_municipio_geo` | String | Nombre oficial del municipio según el Marco Geoestadístico INEGI. | `"Colima"` |
| `distancia_central_abasto_km` | Float | Distancia ortodrómica Haversine en kilómetros hasta la Central de Abasto. | `2.081` |
| `anillo_logistico` | String | Discretización logística (`< 2 km`, `2 - 4 km`, `> 4 km`). | `"2 - 4 km (Anillo intermedio)"` |
| `categoria_canastita` | String | Agrupación comercial para tablero (`Fruteria / Mercado`, `Abarrotes / Miscelanea`, `Cocina economica / Restaurante`). | `"Fruteria / Mercado"` |

---

## 3c. Manifiesto de Linaje de Datos (`data/oro/linaje_oro.json`)

Archivo JSON estructurado que documenta la trazabilidad completa de extremo a extremo (`Bronce -> Plata -> Oro`), incluyendo la ruta relativa, tamaño en bytes, firma criptográfica `sha256` y fecha de captura UTC de cada insumo crudo, las reglas aplicadas por cada script de transformación y la correspondencia con las columnas `_linaje_*` de la Capa Oro.

---

## 4. Almacén de Cuarentena (`data/cuarentena/rechazos_plata.csv`)

Los registros que no satisfacen las reglas de la Puerta 1 son desviados a cuarentena con trazabilidad completa.

| Nombre de Columna | Tipo de Dato | Motivo y Regla de Rechazo |
| :--- | :--- | :--- |
| `fecha_rechazo_utc` | String | Fecha y hora UTC en que el registro fue rechazado por el pipeline. |
| `motivo_rechazo` | String | `precio_negativo_o_cero`: Cotización menor o igual a cero.<br>`precio_max_menor_min`: Inversión lógica ($P_{\max} < P_{\min}$).<br>`precio_frecuente_inconsistente`: $P_{\text{frecuente}} < P_{\min}$ o $P_{\text{frecuente}} > P_{\max}$.<br>`fecha_invalida`: Fecha con formato corrupto.<br>`fecha_fuera_de_rango`: Fechas anteriores a 2020 o posteriores a 2027. |
| `fecha_observacion_raw` | String | Cadena original de fecha en la fuente. |
| `producto` | String | Nombre del producto en el registro corrupto. |
| `precio_min_mxn` | Float | Valor de precio mínimo detectado. |
| `precio_max_mxn` | Float | Valor de precio máximo detectado. |
| `precio_frecuente_mxn` | Float | Valor de precio frecuente detectado. |
