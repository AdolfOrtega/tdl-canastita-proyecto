# Reporte Técnico Final Reproducible - TDL Canastita (E0 a E4)

**Proyecto Integrador:** Trusted Data Lab (TecNM Campus Colima, Semestre Ago–Dic 2026)  
**Integrantes:**  
- **Adolfo Rodríguez** (`23460528@colima.tecnm.mx`) — Data Engineer & SQA Implementation Lead  
- **Andrea Tairi Velázquez Gallardo** (`23460539@colima.tecnm.mx`) — Data Statistician & Verification Lead  

---

## 1. Arquitectura General y Tres Puertas de Calidad
**TDL Canastita** sigue una arquitectura **Medallion** desacoplada (`Bronce -> Plata -> Oro`) resguardada por **tres puertas de calidad**:

1. **Puerta 1 (`pipeline/limpieza_plata.py` — Validación de Datos):** Valida esquema, tipos, rangos lógicos (`precio_min <= precio_frecuente <= precio_max`), reparación de codificación UTF-8/latin-1 (`reparar_mojibake`) y duplicados. Todo registro inválido se aísla con motivo explícito en `data/cuarentena/rechazos_plata.csv` (**26 rechazos únicos** auditados, cero borrado silencioso; entregando **`22,062` filas limpias** en Capa Plata desde `20,217` históricos + lotes recientes SNIIM).
2. **Puerta 2 (`.github/workflows/ci_calidad.yml` — Integración Continua):** Se ejecuta en cada `push` a `main`: verifica compilación (`py_compile`), ejecuta la suite completa de pruebas (`pytest --cov=pipeline --cov=calidad --cov-fail-under=60`, logrando **>= 80% de cobertura**), y corre la puerta de seguridad (`evaluar_iso_25010_25012.py --verificar-seguridad`, validando **0 secretos**, **0 PII**, **0 rutas locales** y **100% de completitud obligatoria en Oro**).
3. **Puerta 3 (`laboratorio/` — Supuestos Estadísticos):** Ningún hallazgo se publica sin validar supuestos paramétricos o conmutar a pruebas no paramétricas equivalentes (ADF/Ljung-Box en E1; Shapiro-Wilk/Levene/Durbin-Watson en E2; Mardia/Henze-Zirkler/Mahalanobis + Traza de Pillai y PERMANOVA en E3).

---

## 2. Fuentes, Limpieza, Optimización e Integración de Datos
- **SNIIM (Secretaría de Economía):** Scraper HTML ético (`extractores/base.py` -> `ExtractorEtico`) con verificación `urllib.robotparser`, `User-Agent` institucional y pausa de `1.5 s`. Bloqueó automáticamente `archive-api.open-meteo.com` al detectar `Disallow: /` en su `robots.txt`.
- **Banco de México (API SIE):** Tipo de Cambio FIX USD/MXN (`SF43718`, serie diaria 2022–2026) e INPC (`SP1`, serie mensual) mediante `extractores/macro_api.py` (con respaldo a Frankfurter / World Bank).
- **INEGI DENUE + Marco Geoestadístico:** **17,562 establecimientos** con cobertura municipal completa (`BuscarAreaAct`: Colima y Villa de Álvarez `3,917`, Guadalajara `7,473`, Morelia `6,172`) en [extractores/denue_geo.py](../../extractores/denue_geo.py) y [pipeline/enriquecer_geo.py](../../pipeline/enriquecer_geo.py), integrados por unión espacial (`within` / `EPSG:4326` + ray-casting, `100.0%` dentro de polígono) y agrupados por anillo logístico (`< 2 km`, `2–4 km`, `> 4 km`), con **0 PII** conforme a la LFPDPPP (ver [docs/etica-datos.md](../etica-datos.md)).
- **Optimización Medida (`3.0-E3`):** Se adoptó en producción la combinación ganadora del experimento factorial (`1 hilo + lxml + Parquet`). Medida en 8 repeticiones reproducibles ([pipeline/benchmark_optimizacion_e3.py](../../pipeline/benchmark_optimizacion_e3.py)):
  - **Tiempo total:** `1.2970 s` -> **`0.9761 s`** (**`-24.74%`**).
  - **Peso en disco:** `10,610.00 KB` -> **`210.86 KB`** (**`-98.01%`**).
  - **Integridad:** Paridad exacta de **`4,846` filas** y `0.0%` de error de parseo.
- **Publicación Abierta:** Capa Oro (`1,284` registros mensuales con linaje en [data/oro/linaje_oro.json](../../data/oro/linaje_oro.json)) publicada bajo licencia **`CC BY 4.0`** ([LICENSE-DATA.md](../../LICENSE-DATA.md)) con ficha técnica ([docs/E3/datasheet_canasta_oro.md](../E3/datasheet_canasta_oro.md)) y diccionario v3.0 ([pipeline/diccionario_datos.md](../../pipeline/diccionario_datos.md)).

---

## 3. Métodos Estadísticos y Verificación de Supuestos (E1, E2 y E3)

| Etapa | Técnica y Script | Supuestos y Validación (Puerta 3) | Hallazgos Numéricos Clave |
| :--- | :--- | :--- | :--- |
| **E1** | Series de tiempo sobre hasta `59` meses cerrados (`<= 2026-11`, `Train 51 / Test 8`; `6` insumos base) en [laboratorio/pronostico_series_tiempo.py](../../laboratorio/pronostico_series_tiempo.py) | ADF en niveles y 1ra diferencia (`Aguacate I(1)`, resto `I(0)`); Ljung-Box sobre residuos | Papa **ARIMA(1,1,1)** (`MAPE 2.09%`); Aguacate **Holt** (`9.35%`, FIX `r=+0.571`); Chile **SES** (`9.73%`); Limón #5 **Holt-Winters** (`15.58%`, `$28.12 -> $35.04`); Cebolla **SES** (`16.91%`); Jitomate **ARIMA** (`23.38%`, INPC `r=+0.437`). |
| **E2** | Factorial `2^3` (3 bloques, 24 corridas), ANOVA 2 vías (3x3), `2^4` vs `2^(4-1)` en [laboratorio/experimento_factorial_2k.py](../../laboratorio/experimento_factorial_2k.py) | Shapiro-Wilk `W=0.9658 (p=0.565)`, Levene `p=0.639`, `DW=2.02` | `1 hilo` vence a `4 hilos` (`F=500.52, p<0.001`) por contención del GIL; óptimo `1 hilo + lxml + Parquet` confirmado (`1.1996 s`, `-16.84%` vs base); `2^(4-1)` Resolución IV ahorra `50%` corridas. |
| **E3** | Matriz `7x7` (`N=856`, rango `7`), Mardia, HZ, Yeo-Johnson, Mahalanobis, PCA y MANOVA en [laboratorio/analisis_multivariado_e3.py](../../laboratorio/analisis_multivariado_e3.py) | Mardia/HZ detectan no normalidad (`p<0.001`, Q-Q `r=0.8137`, 55 picos agrícolas); respaldo con **Pillai** + **PERMANOVA** (`999` perm.) | PCA estandarizado retiene **`61.20%`** en `PC1+PC2`; MANOVA separa Colima, GDL y Morelia (`Wilks=0.22673`, `Pillai=0.88533`, `p<0.001`; PERMANOVA `pseudo-F=148.69, p=0.001`), evitando inflación Tipo I de `30.17%`. |

---

## 4. Sistema de Calidad (IEEE 730, ISO/IEC SQuaRE, PSP, MoProSoft y Sello TDL)
- **Plan SQA & Normas:** Plan estructurado bajo **IEEE 730** ([docs/E1/plan_sqa_ieee730.md](../E1/plan_sqa_ieee730.md)). Evaluación automatizada en [calidad/evaluar_iso_25010_25012.py](../../calidad/evaluar_iso_25010_25012.py): **ISO/IEC 25010** con 8 características medidas e **ISO/IEC 25012** sobre Capa Oro con `100.0%` de completitud en columnas obligatorias.
- **Retrospectiva PSP y Modelos de Proceso:** Bitácoras individuales `tiempo-*.csv` y `defectos-*.csv` desde E0 hasta E4 analizadas con [calidad/retrospectiva_psp.py](../../calidad/retrospectiva_psp.py). En E0–E3 se registraron `79.75 h` netas (`93.52%` exactitud media de estimación, `34` defectos cerrados, subida de *Review Yield* de `0.0%` en E2 a `57.14%` en E3), complementadas con los cierres de E4 (`20` defectos Adolfo, `16` defectos Andrea). Autoevaluación en **MoProSoft** (Nivel 2 global, Nivel 3 en `DMS`) y **CMMI** (`PLAN`, `RDM`, `TS`, `VV`, `PQA`, `CM`, `MPM`).
- **Auditoría y Sello TDL (`6 / 6`):** Verificados con `python calidad/auditor_tdl.py . --sello`: `0` hallazgos críticos/mayores/menores abiertos, `0` issues externos en GitHub, `>= 95%` disponibilidad operativa en últimos 14 días (`calidad/bitacora_captura.csv` con `93` registros acumulados y `78` corridas diarias al `100%`), `>= 95%` completitud Oro (`1,284` filas en `60` meses), `39 / 39` pruebas `pytest` (`81.4%` cobertura), `0` secretos y reproducibilidad total.

---

## 5. Guía Paso a Paso para Reproducir y Operar el Observatorio

```powershell
# 1. Clonar repositorio y preparar entorno virtual limpio
git clone https://github.com/AdolfOrtega/tdl-canastita-proyecto.git
cd tdl-canastita-proyecto
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# 2. Reconstruir capas Plata y Oro + Benchmark de optimizacion E3
python pipeline/enriquecer_geo.py
python pipeline/limpieza_plata.py
python pipeline/construir_oro.py
python pipeline/benchmark_optimizacion_e3.py

# 3. Ejecutar los 3 laboratorios estadisticos (E1, E2, E3)
python laboratorio/pronostico_series_tiempo.py
python laboratorio/experimento_factorial_2k.py
python laboratorio/analisis_multivariado_e3.py

# 4. Exportar portal web standalone y verificar ISO 25010/25012, seguridad, PSP, Sello TDL y pytest
python pipeline/exportar_web_observatorio.py
python calidad/evaluar_iso_25010_25012.py
python calidad/evaluar_iso_25010_25012.py --verificar-seguridad
python calidad/retrospectiva_psp.py
python calidad/auditor_tdl.py . --sello
python -m pytest -v --cov=pipeline --cov=calidad --cov-fail-under=60 tests/

# 5. Lanzar el observatorio interactivo (7 pestanas)
streamlit run tablero/app.py
```

*Operación autónoma diaria:* El workflow `.github/workflows/captura_diaria.yml` corre todos los días a las `13:00 UTC` (`07:00 a.m.` centro de México), captura SNIIM y Banxico, regenera Plata y Oro, ejecuta `pytest` y actualiza la bitácora en el repositorio.

---

## 6. Lecciones Aprendidas Clave
1. **Calidad antes de modelar:** Un error silencioso de codificación (*mojibake* en SNIIM) o un precio modal inconsistente distorciona clasificaciones y gráficos sin lanzar excepciones; Puerta 1 y las pruebas unitarias lo interceptan de origen.
2. **Medir vence a asumir:** En el experimento `2^3`, paralelizar con `4 hilos` empeoró el tiempo por el GIL de Python frente a `1 hilo + lxml`, decisión que ahorró CPU y `98.01%` de disco al llevarla a producción.
3. **Respaldo no paramétrico obligatorio:** En precios agropecuarios reales los choques estacionales rompen la normalidad estricta; combinar Pillai y PERMANOVA sostiene conclusiones robustas sin falsas certezas.
