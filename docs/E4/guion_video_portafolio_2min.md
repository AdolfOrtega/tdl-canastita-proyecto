# Guion del Video de Portafolio (2 Minutos) y Guía Rápida Demo Day

**Producto:** TDL Canastita (Occidente) - Observatorio Certificado de Precios Mayoristas  
**Duración exacta del video de portafolio:** **2:00 minutos (120 segundos)** — Ver archivo compilado: [video_portafolio_2min.mp4](video_portafolio_2min.mp4)  
**Video Plan B (Flujo Completo en Vivo):** [video_plan_b_demo_flujo.mp4](video_plan_b_demo_flujo.mp4) (`2:15 min`)  
**Herramienta recomendada:** OBS Studio / Xbox Game Bar o compilación automatizada `1080p` con captura en Microsoft Edge, terminal real y narración dual.

---

## Storyboard y Guion Hablado del Video de 2 Minutos (`0:00 - 2:00`)

| Segmento | Qué aparece en pantalla | Quién habla y texto exacto |
| :--- | :--- | :--- |
| **0:00 - 0:20** (20 s) | Portada de la presentación (`presentacion_demo_day.html` Slide 1) -> transición al **Tablero Pestaña 1 (Semáforo de Compras)**. | **Adolfo:** *"En Colima, restaurantes como Luisiana, abarroteras y comerciantes de tianguis pierden entre \$2,500 y \$6,000 pesos al mes surtiendo verdura sin saber cuándo viene un pico de precios o cuánto cuesta en Guadalajara o Morelia. Creamos **TDL Canastita**, un observatorio de precios certificado de costo cero."* |
| **0:20 - 0:45** (25 s) | **Pestaña 3 (Cuarentena + Bitácora)** y menú lateral Medallion (Bronce / Plata / Oro) con ejecución del botón en vivo. | **Adolfo:** *"¿De dónde salen los datos? Capturamos diario precios del SNIIM con scraping ético que valida `robots.txt`, indicadores macro de Banxico y 17,562 comercios de INEGI DENUE sin datos personales. Todo cruza nuestra Puerta 1 que aísla anomalías en cuarentena, y al adoptar `1 hilo + lxml + Parquet` redujimos 24.74% el tiempo y 98% el peso en disco."* |
| **0:45 - 1:15** (30 s) | **Pestaña 2 (Pronósticos 2027)** recorriendo los 6 insumos base, y luego **Pestaña 6 (Mapa Multivariado PCA/MANOVA)**. | **Andrea:** *"¿Cómo sabemos que es cierto? Evaluamos cuatro modelos fuera de muestra para los 6 insumos base: Holt-Winters anticipa alza estacional de limón hasta \$35.04/kg con margen 95% honesto, papa alpha logra 2.09% de error con ARIMA y el aguacate muestra correlación significativa con el dólar (`r = +0.571`). Con PCA (`61.20%`) y MANOVA (`Wilks = 0.2267, p < 0.001`) sobre 856 observaciones separamos el perfil de Colima frente a Guadalajara y Morelia."* |
| **1:15 - 1:45** (30 s) | **Pestaña 5 (ISO 25010/25012)** y **Pestaña 6 (Tabla Sello TDL 6/6)** + badge verde de CI en GitHub Actions. | **Andrea:** *"¿Por qué confiar en el sistema? Cumplimos 6 de 6 criterios del Sello TDL: 98.22% en ISO 25010, 99.67% en ISO 25012, 39 de 39 pruebas en `pytest` con más de 81% de cobertura en GitHub Actions, 0 secretos expuestos, disciplina PSP de E0 a E4 y licencia abierta `CC BY 4.0`."* |
| **1:45 - 2:00** (15 s) | **Pestaña 7 (Cierre E4 + Simulador ROI)** moviendo el slider a `\$35,000 MXN` y mostrando `$2,800/mes` de ahorro vs `$199/mes`. | **Adolfo:** *"Con infraestructura de \$0 pesos y suscripción desde \$199 al mes, un restaurante recupera la inversión en solo dos días. **TDL Canastita**: menos rumores, decisiones con datos certificados."* |

---

## Nota para el Demo Day (Miércoles 2 de diciembre — 7 minutos + 5 preguntas)
- El **Plan B obligatorio** se graba siguiendo la misma secuencia en vivo pero dedicando `60–90 s` completos a mostrar en Terminal la ejecución `limpieza_plata.py -> construir_oro.py -> auditor_tdl.py . --sello` y las pestañas `1, 2, 3, 6 y 7` en `http://localhost:8501`.
- Presentación visual lista para abrir en cualquier navegador: `docs/E4/presentacion_demo_day.html` (avanzar con flechas `←` / `→` o `Espacio`, pantalla completa con `F`).
