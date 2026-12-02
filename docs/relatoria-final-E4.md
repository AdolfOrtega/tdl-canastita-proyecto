# Relatoría Final Integrada del Proyecto (E0 a E4) - TDL Canastita

**Proyecto Integrador:** Trusted Data Lab — *TDL Canastita (Occidente)*  
**Equipo:** Adolfo Rodríguez (`23460528@colima.tecnm.mx`) y Andrea Tairi Velázquez Gallardo (`23460539@colima.tecnm.mx`)  
**Periodo Completo:** 2 de noviembre de 2026 al 4 de diciembre de 2026 (`E0`, `E1`, `E2`, `E3` y `E4`)

---

## 1. Historia Integrada del Observatorio (E0 -> E4)

| Etapa | Periodo | Horas Reales PSP (Adolfo / Andrea) | Logro Central y Evidencia |
| :---: | :---: | :---: | :--- |
| **E0** | 2 – 6 nov 2026 | `17.33 h` (`9.42 h` / `7.92 h`) | Propuesta validada con entrevista real en *Restaurante Luisiana*, abarrotera y tianguis de Colima; captura ética automatizada SNIIM + Banxico con `59` meses históricos en Bronce (`tag: e0`). |
| **E1** | 7 – 13 nov 2026 | `21.75 h` (`11.25 h` / `10.50 h`) | Arquitectura Medallion con Puerta 1 hacia Cuarentena, Plan SQA IEEE 730, CI Puerta 2, disponibilidad medida (`>= 95%`) y laboratorio de 4 modelos predictivos en Colima (`tag: e1`). |
| **E2** | 17 – 23 nov 2026 | `20.25 h` (`10.50 h` / `9.75 h`) | Integración geoespacial inicial INEGI DENUE (`9,650` comercios en radio piloto, `0` PII), linaje por fila en Oro, experimento factorial `2^3` + ANOVA 2 vías + `2^(4-1)` Resolución IV, evaluación ISO 25010/25012 y auditoría cruzada (`tag: e2`). |
| **E3** | 25 – 30 nov 2026 | `20.42 h` (`9.33 h` / `11.08 h`) | Adopción en producción de `1 hilo + lxml + Parquet` (`-24.74%` tiempo, `-98.01%` disco), dataset `CC BY 4.0`, primer corte multivariado `7x7` (`N=619`), Mardia/HZ + Pillai/PERMANOVA, PCA (`63.19%`), MANOVA (`Wilks=0.1339`), MoProSoft/CMMI, retrospectiva PSP y Sello TDL `6/6` (`tag: e3`). |
| **E4** | 1 – 4 dic 2026 | `4.50 h` (`2.00 h` / `2.50 h`) | Expansión completa verificada sin truncamiento SNIIM (`20,217` hist., `22,062` Plata, `26` rechazos únicos en Cuarentena, `1,284` filas Oro en `60` meses con Cebolla Bola ID `182`), cobertura DENUE municipal completa (`17,562` comercios), los `6` insumos base pronosticados, multivariado actualizado (`N=856`, PCA `61.20%`, MANOVA `Wilks=0.2267`), tablero de `7` pestañas + menú lateral Medallion, portal web `observatorio/index.html`, simulador ROI, reporte al cliente, reporte técnico, modelo de negocio, presentación de Demo Day y cierre PSP (`tag: e4`). |

- **Totales reales PSP (E0–E3):** `79.75 horas netas` (`40.50 h` Adolfo, `39.25 h` Andrea), `34` defectos, exactitud media de estimación `93.52%`, *Review Yield* E3 de `57.14%`.
- **Totales acumulados completos del proyecto (E0–E4):** **`84.25 horas netas`** (`42 sesiones`: **Adolfo `42.50 h`**, **Andrea `41.75 h`**), **`36` defectos gestionados y cerrados** (`20` Adolfo, `16` Andrea; `500 min` de retrabajo total), **`100.0%` de Review Yield en E4** (`27.78%` global).

---

## 2. Decisiones Arquitectónicas y Estadísticas Decisivas
1. **Rechazar fuentes que bloquean scraping en `robots.txt` (`ExtractorEtico`):** Al iniciar E0 bloqueamos automáticamente `archive-api.open-meteo.com` por su `Disallow: /` y migramos a Banxico SIE (`SF43718` y `SP1`).
2. **Aislamiento auditable en Cuarentena vs. borrado silencioso:** Todo precio invertido o inconsistente en SNIIM se envía con su motivo a `data/cuarentena/rechazos_plata.csv` (**`26` rechazos únicos retenidos** al cierre E4 tras backfill 2022–2026: `25` por `precio_max_menor_min` y `1` por `precio_frecuente_inconsistente`), protegiendo la integridad de las 3 etapas estadísticas posteriores.
3. **Eliminación de truncamiento de paginación SNIIM y expansión municipal DENUE (E4):** Al detectar tope de `1,000` filas en consultas multianuales del SNIIM y cobertura parcial radial de DENUE, particionamos el backfill por año (`2022..2026`) incluyendo *Cebolla Bola grande (`182`)* y escalamos DENUE a cobertura municipal completa (`BuscarAreaAct`: `17,562` comercios en Colima, Villa de Álvarez, Guadalajara y Morelia), llevando los pronósticos E1 de 3 a los **6 insumos base** y el análisis multivariado E3 de `N=619` a **`N=856`** observaciones.
4. **Respaldar cada prueba paramétrica con Puerta 3:** Desde el experimento `2^3` (donde `1 hilo` superó a `4 hilos` por contención GIL) hasta el multivariado (`Pillai` + `PERMANOVA` ante `55` picos agrícolas reales en Q-Q de Mahalanobis), ninguna conclusión se publicó sin comprobar supuestos o alternativa no paramétrica.
5. **Corregir *mojibake* y desincronización de benchmark en CI (`Adolfo #19`, `Adolfo #20`, `Andrea #15`, `Andrea #16`):** Los hallazgos post-auditoría quedaron corregidos en código (`reparar_mojibake`, `guardar=False` en pruebas CI, etiqueta ADF dinámica en Tab 2 y clave `SF43718`) con pruebas unitarias (`39/39 pytest`) y registro formal PSP.

---

## 3. Reflexiones Individuales sobre las Tres Materias

### Reflexión Individual: Adolfo Rodríguez (`23460528@colima.tecnm.mx`)
- **Ingeniería de Datos:** Aprendí que un pipeline profesional no se mide por un script aislado que corre en mi computadora, sino por su trazabilidad completa bajo una arquitectura Medallion reproducible. Implementar `ExtractorEtico`, aislar registros anómalos en cuarentena, escalar la cobertura DENUE de `9,650` puntos iniciales a `17,562` comercios municipales con `0` datos personales, resolver el tope de paginación del SNIIM para los 6 insumos en Colima, Guadalajara y Morelia, y medir en producción el salto a `1 hilo + lxml + Parquet` (`-24.74%` en tiempo y `-98.01%` en peso) me demostró el impacto real de decidir cambios de infraestructura con evidencia.
- **Análisis Estadístico:** Venir del perfil de ingeniería me llevó a comprender por qué no se puede modelar sobre datos sucios ni usar estadística "a ciegas". Ver cómo el experimento `2^3` de Andrea reveló la contención del GIL en Python y cómo MANOVA evita el `30.17%` de falso positivo acumulado frente a 7 ANOVAs separados me dio dominio práctico para interpretar series de tiempo, PCA y supuestos estadísticos.
- **Calidad en los Sistemas de Información:** Llevar mis `20` defectos y `42.50 horas` en bitácoras PSP me obligó a medir dónde inyectaba errores reales (codificación `latin-1`/UTF-8, compatibilidad de DLL en Windows, pruebas que sobrescribían archivos de benchmark en CI). Integrar Puerta 2 en GitHub Actions y cerrar cada hallazgo con evidencia me enseñó que la calidad medible es lo que da respaldo comercial al observatorio.

### Reflexión Individual: Andrea Tairi Velázquez Gallardo (`23460539@colima.tecnm.mx`)
- **Ingeniería de Datos:** Trabajar en roles cruzados sobre el código de extracción, cuarentena, diccionario de datos y unión espacial me permitió entender de primera mano todo el esfuerzo previo detrás de una tabla analítica confiable. Al auditar la codificación de productos secundarios y homologar claves de Banxico (`SF43718`), comprobé que un solo descuido en el esquema o la codificación cambia por completo los grupos de un análisis estadístico.
- **Análisis Estadístico:** Aplicar en datos reales de tres plazas de abasto el ciclo completo desde ADF/ARIMA/Holt-Winters (E1), el diseño factorial `2^3` y fraccionado `2^(4-1)` (E2), hasta Mardia, Henze-Zirkler, Mahalanobis, PCA y MANOVA/PERMANOVA (E3) consolidó la importancia de la Puerta 3: respetar cuando los datos rompen normalidad por choques agrícolas reales y saber usar métodos robustos con sentido de negocio para el cliente.
- **Calidad en los Sistemas de Información:** Asumir revisiones como *Quality Lead*, evaluar el producto con ISO/IEC 25010 (`>98%`) e ISO/IEC 25012 (`>99%`), autoevaluar nuestro equipo frente a MoProSoft y CMMI, y ver subir nuestro *Review Yield* temprano de `0.0%` en E2 a `57.14%` en E3 (y `100%` en E4) demostró con datos propios (`41.75 h`, `16` defectos) que las listas de comprobación tempranas ahorran retrabajo real.

---

## 4. Evidencias Consolidadas y Declaración de IA Generativa
- **Entregables por etapa:** [E0](E0/ENTREGA.md) · [E1](E1/ENTREGA.md) · [E2](E2/ENTREGA.md) · [E3](E3/ENTREGA.md) · [E4](E4/ENTREGA.md).
- **Relatorías de etapa:** [relatoria-E1.md](relatoria-E1.md) · [relatoria-E2.md](relatoria-E2.md) · [relatoria-E3.md](relatoria-E3.md).
- **Reportes finales E4:** [Reporte de Inteligencia](E4/reporte_inteligencia_cliente.md) · [Reporte Técnico Final](E4/reporte_tecnico_final.md) · [Modelo de Negocio](E4/modelo_negocio.md) · [Presentación Demo Day](E4/presentacion_demo_day.html) · [Guion Video 2 min](E4/guion_video_portafolio_2min.md).
- **Bitácoras y auditoría:** [defectos-adolfo.csv](../calidad/defectos-adolfo.csv) · [defectos-andrea.csv](../calidad/defectos-andrea.csv) · [tiempo-adolfo.csv](../calidad/tiempo-adolfo.csv) · [tiempo-andrea.csv](../calidad/tiempo-andrea.csv) · [solicitud_sello_tdl.md](E3/solicitud_sello_tdl.md).
- **Uso de IA generativa:** Durante el proyecto E0–E4 empleamos asistentes de código dentro del editor únicamente como apoyo para estructurar pruebas `pytest`, funciones vectorizadas estadísticas y componentes visuales en Streamlit/HTML; todas las corridas sobre datos reales, validaciones estadísticas, interpretaciones de negocio y auditorías ISO/Sello TDL fueron ejecutadas, revisadas y defendidas directamente por ambos integrantes.
