# Entrega E4 (Cierre Final y Demo Day) - TDL Canastita (Occidente)

**Equipo:** Adolfo Rodríguez (`23460528@colima.tecnm.mx`) y Andrea Tairi Velázquez Gallardo (`23460539@colima.tecnm.mx`)  
**Etiqueta:** `e4` (Rama `main`)  
**Portal web interactivo:** [observatorio/index.html](../../observatorio/index.html) (alimentado por [pipeline/exportar_web_observatorio.py](../../pipeline/exportar_web_observatorio.py))  
**Tablero interactivo:** [tablero/app.py](../../tablero/app.py) (`streamlit run tablero/app.py` — 7 pestañas incluyendo Cierre E4 y ejecución en vivo)  
**Presentación Demo Day:** [docs/E4/presentacion_demo_day.html](presentacion_demo_day.html) (`7` diapositivas listas para exponer)

---

## Resumen en tres líneas
En **E4** cerramos el observatorio *TDL Canastita* integrando de punta a punta la ingeniería de datos, la inferencia estadística (E1–E3) y la certificación de calidad bajo el **Sello TDL (`6/6`)**. Incorporamos la **Pestaña 7 (`Cierre E4: Hallazgos, Negocio & Demo Day`)** y un **disparador en vivo** del flujo `Puerta 1 -> Plata -> Oro -> Sello TDL` en el tablero Streamlit, junto con la presentación ejecutiva, el reporte de inteligencia para *Restaurante Luisiana*, el reporte técnico reproducible y el modelo de negocio sostenible con costo operativo base de `$0 MXN`. Completamos la disciplina PSP de E0 a E4 con la relatoría final integrada y reflexiones individuales de ambos autores.

---

## Matriz Única de Evaluación E4 (Común para las Tres Materias)

| Criterio de la rúbrica E4 | Puntos | Evidencia (enlace) | Nota del equipo |
| :--- | :---: | :--- | :--- |
| **Pitch (3 preguntas del cliente)** | `20` | [docs/E4/presentacion_demo_day.html](presentacion_demo_day.html) · [tablero/app.py](../../tablero/app.py) | Presentación visual de 7 diapositivas organizada en *Obtener, Demostrar y Certificar* dentro de los 7 minutos exactos. |
| **Demo en vivo (+ Plan B)** | `20` | [tablero/app.py](../../tablero/app.py) · [docs/E4/video_plan_b_demo_flujo.mp4](video_plan_b_demo_flujo.mp4) · [docs/E4/guion_video_portafolio_2min.md](guion_video_portafolio_2min.md) | Ejecución en vivo desde terminal o botón en Pestaña 3 (`Bronce -> Puerta 1 -> Plata -> Oro -> Sello TDL 6/6`) + respaldo Plan B en video HD. |
| **Reporte de inteligencia (2 págs.)** | `20` | [docs/E4/reporte_inteligencia_cliente.md](reporte_inteligencia_cliente.md) | 3 hallazgos principales y tabla de 6 insumos con incertidumbre honesta (`IC 95%`, `MAPE`, `r=+0.571`, `MANOVA Wilks=0.2267, p<0.001`) en lenguaje claro para cocina/tianguis. |
| **Reporte técnico y relatoría final** | `20` | [docs/reporte-final.pdf](../reporte-final.pdf) · [docs/E4/reporte_tecnico_final.md](reporte_tecnico_final.md) · [docs/relatoria-final-E4.md](../relatoria-final-E4.md) | Arquitectura, supuestos, SQA/ISO/PSP, guía reproducible desde cero, historia E0–E4 y reflexiones individuales. |
| **Preguntas cruzadas** | `10` | [docs/E4/reporte_tecnico_final.md](reporte_tecnico_final.md) · [docs/E3/ENTREGA.md](../E3/ENTREGA.md) | Ambos integrantes dominan captura/limpieza Medallion, series/factorial/PCA-MANOVA y auditoría ISO/PSP. |
| **Modelo de negocio** | `10` | [docs/E4/modelo_negocio.md](modelo_negocio.md) · [tablero/app.py](../../tablero/app.py) (Pestaña 7) | Planes (`$0`, `$199` y `$799 MXN/mes`), mercado DENUE (`17,562` negocios en cobertura municipal completa), costo `$0/mes` y simulador de ROI interactivo. |
| **Video de portafolio (2 min)** | — | [docs/E4/video_portafolio_2min.mp4](video_portafolio_2min.mp4) · [docs/E4/guion_video_portafolio_2min.md](guion_video_portafolio_2min.md) | Video HD de 2:00 minutos exactos narrado sobre el observatorio en vivo y guion cronometrado por segundo. |
| **Bono: Sello TDL obtenido** | `+5` | [docs/E3/solicitud_sello_tdl.md](../E3/solicitud_sello_tdl.md) · [calidad/solicitud_sello_tdl.json](../../calidad/solicitud_sello_tdl.json) | **`6 / 6` umbrales verificados** en código (`apto_sello_tdl = true`, `0` secretos, `0` críticos, cobertura `>= 80%`). |
| **Bono: Cliente real** | `+5` | [docs/E0/propuesta.md](../E0/propuesta.md) · [docs/E4/reporte_inteligencia_cliente.md](reporte_inteligencia_cliente.md) | Validación en operación real con compras de *Restaurante Luisiana* y comercios locales de Colima (carta/video anexado en evaluación presencial). |

---

## Relatoría Final y Trazabilidad Completa
* **Relatoría final integrada E0–E4 y reflexiones individuales:** [docs/relatoria-final-E4.md](../relatoria-final-E4.md).
* **Entregas anteriores verificadas:** [E0](../E0/ENTREGA.md) · [E1](../E1/ENTREGA.md) · [E2](../E2/ENTREGA.md) · [E3](../E3/ENTREGA.md).
* **Issues en GitHub:** `0` issues abiertos ni pendientes al cierre de E4 (`open_issues_count = 0`).
