# Reporte de Inteligencia de Mercado - TDL Canastita (Occidente)

**Para:** Encargados de compras de cocinas económicas y restaurantes (*Restaurante Luisiana*), abarroteras y comerciantes de tianguis en Colima  
**Elaborado por:** Adolfo Rodríguez y Andrea Tairi Velázquez Gallardo (TecNM Campus Colima)  
**Vigencia de datos:** Enero 2022 - Diciembre 2026 (`1,284` registros mensuales certificados, Sello TDL `6/6`)

---

## Resumen Ejecutivo
En nuestras entrevistas iniciales en cocina y comercios locales de Colima detectamos que surtir perecederos sin comparar plazas ni anticipar ciclos estacionales genera sobrecostos y merma de entre **\$2,500 y \$6,000 MXN mensuales**. Con datos oficiales del **SNIIM (Secretaría de Economía)**, **Banco de México** e **INEGI DENUE** (`17,562` negocios mapeados en cobertura municipal completa), identificamos **tres hallazgos concretos con incertidumbre honesta** para tomar mejores decisiones de compra en el invierno 2026–2027.

---

## Hallazgo 1: El Limón con semilla #5 entra en subida estacional fuerte hacia Cuaresma
- **Qué vimos:** Históricamente el limón #5 en la Central de Abasto de Colima cae en agosto–octubre (corte pico en Tecomán) y repunta cada inicio de año entre febrero y abril.
- **Qué proyecta el observatorio:** Nuestro mejor modelo estacional (**Holt-Winters**, error medio de prueba **11.39%** o **\$5.13 MXN/kg**) anticipa un alza progresiva desde **\$37.37/kg** (diciembre 2026) y **\$38.44/kg** (enero 2027) hasta **\$40.87/kg** (febrero) y **\$44.29/kg** (marzo 2027).
- **Incertidumbre honesta (margen de riesgo):** Al ser un cultivo muy sensible a lluvias y floración, el intervalo de confianza al **95%** para marzo de 2027 va de **\$26.68** (escenario benigno con buena oferta) a **\$61.91 / kg** (escenario de escasez).
- **Decisión recomendada:** Evitar compromisos largos de menú con precio fijo en febrero–marzo; aprovechar ventanas de compra por debajo de `\$38/kg` en diciembre–enero para insumos conservables (jugo congelado o rotación rápida) y revisar semanalmente el **Semáforo de Compras** en el tablero.

---

## Hallazgo 2: El Aguacate Hass responde más al Dólar FIX que a la especulación local
- **Qué vimos:** Al cruzar 59 meses de precios en Colima contra indicadores de Banco de México, el **Aguacate Hass** es el producto con mayor vínculo estadístico con el **Tipo de Cambio FIX (USD/MXN)**: correlación lineal positiva **`r = +0.570` (`p < 0.001`)**.
- **Qué proyecta el observatorio:** El modelo ganador (**Holt**, error promedio fuera de muestra **9.69%** o **\$4.98 MXN/kg**) proyecta estabilidad alrededor de **\$49.68/kg** en diciembre de 2026 hacia **\$48.72/kg** en marzo de 2027, aunque con banda ancha al 95% (`\$17.24` a `\$80.21/kg` a cuatro meses) si ocurren choques cambiarios o de exportación.
- **Decisión recomendada:** Antes de aceptar un aumento brusco del proveedor en Colima, revisar si el dólar FIX subió esa semana. Si el tipo de cambio está estable (`SP1` / `SF43718` en la Pestaña 1), el cliente cuenta con argumento numérico real para negociar precio justo o dividir el pedido.

---

## Hallazgo 3: Colima, Guadalajara y Morelia operan como dos mercados estructuralmente distintos
- **Qué vimos:** Aunque en tasas porcentuales mensuales (`MoM`, `p = 0.623`) y anuales (`YoY`, `p = 0.512`) las tres plazas suben o bajan casi al mismo ritmo, al analizar juntas las 7 variables económicas (precio, volatilidad, dispersión mayorista y liquidez mensual) el análisis multivariado confirma diferencias reales (**MANOVA Wilks = 0.1339, Pillai = 1.0301, `p < 0.001`**):
  - **Colima:** Cotizaciones principalmente por **kilogramo**, menor dispersión entre bodegas (`spread = 24.1%`) y `8.6` registros mensuales promedio. Ideal para compra ágil de reposición diaria.
  - **Guadalajara y Morelia:** Alta frecuencia (`23.1` y `20.6` obs/mes) y presentaciones por **caja o arpilla de mayor volumen**, con mayor amplitud de precios (`spread = 58.9%` en Guadalajara).
- **Decisión recomendada:** Para insumos estables con alto volumen semanal (cebolla bola, papa alpha y jitomate saladette, este último proyectado por **ARIMA** entre **\$20.64** y **\$23.29/kg** con margen **\$11.57–\$35.02**), consolidar pedidos con flete desde Guadalajara solo cuando el diferencial de caja supere el costo de traslado; para compra fina diaria, negociar en Colima usando la mediana histórica del observatorio.

---

## Cómo Usar el Observatorio en 60 Segundos cada Semana
1. Abrir la **Pestaña 1 (Visor de Precios y Semáforo)**: si marca **Verde** (debajo del percentil 25), adelantar surtido de productos no perecederos a 2–3 semanas; si marca **Rojo** (encima del percentil 75), comprar **justo a tiempo** para reducir merma.
2. Revisar la **Pestaña 2 (Pronósticos 2027)** antes de planear costos de eventos o menús del mes siguiente.
3. Verificar la **Pestaña 3 y 6 (Sello TDL `6/6`)**: garantiza que ninguna cotización invertida o corrupta contaminó el cálculo (`18` anomalías bloqueadas automáticamente en cuarentena y `0` secretos o datos personales expuestos).
