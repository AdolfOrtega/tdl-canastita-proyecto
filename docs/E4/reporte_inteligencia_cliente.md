# Reporte de Inteligencia de Mercado - TDL Canastita (Occidente)

**Para:** Encargados de compras de cocinas económicas y restaurantes (piloto en *Restaurante Luisiana*), abarroteras y comerciantes de tianguis del Occidente (**Colima, Guadalajara y Morelia**)  
**Elaborado por:** Adolfo Rodríguez y Andrea Tairi Velázquez Gallardo (TecNM Campus Colima)  
**Vigencia de datos:** Enero 2022 - Diciembre 2026 (`1,284` registros mensuales certificados, Sello TDL `6/6`)

---

## Resumen Ejecutivo
En nuestras entrevistas iniciales en cocina y comercios locales detectamos que surtir perecederos sin comparar plazas ni anticipar ciclos estacionales genera sobrecostos y merma de entre **\$2,500 y \$6,000 MXN mensuales**. Con datos oficiales del **SNIIM (Secretaría de Economía)**, **Banco de México** e **INEGI DENUE** (`17,562` negocios mapeados en cobertura municipal completa), identificamos **tres hallazgos concretos con incertidumbre honesta** y el tablero de pronósticos para los **6 insumos base** en el invierno 2026–2027.

---

## Hallazgo 1: El Limón con semilla #5 entra en subida estacional fuerte hacia Cuaresma
- **Qué vimos:** Históricamente el limón #5 en la Central de Abasto de Colima cae en agosto–octubre (corte pico en Tecomán) y repunta cada inicio de año entre febrero y abril.
- **Qué proyecta el observatorio:** Nuestro mejor modelo estacional (**Holt-Winters**, error medio de prueba **15.58%** o **\$6.24 MXN/kg**) anticipa un alza progresiva desde **\$28.12/kg** (diciembre 2026) y **\$29.19/kg** (enero 2027) hasta **\$31.62/kg** (febrero) y **\$35.04/kg** (marzo 2027).
- **Incertidumbre honesta (margen de riesgo):** Al ser un cultivo muy sensible a lluvias y floración, el intervalo de confianza al **95%** para marzo de 2027 va de **\$17.05** (escenario benigno con buena oferta) a **\$53.03 / kg** (escenario de escasez).
- **Decisión recomendada:** Evitar compromisos largos de menú con precio fijo en febrero–marzo; aprovechar ventanas de compra por debajo de `\$30/kg` en diciembre–enero para insumos conservables y revisar semanalmente el **Semáforo de Compras** en el tablero.

---

## Hallazgo 2: El Aguacate Hass responde al Dólar FIX, mientras el Jitomate sigue al INPC
- **Qué vimos:** Al cruzar 59 meses cerrados en Colima (`<= 2026-11`) contra indicadores de Banco de México, el **Aguacate Hass** es el producto con mayor vínculo estadístico positivo con el **Tipo de Cambio FIX (USD/MXN)**: **`r = +0.571` (`p < 0.0001`)**. Por su parte, el **Jitomate Saladette** lidera la correlación positiva con la inflación acumulada **INPC (`r = +0.437`, `p = 0.0005`)**.
- **Qué proyecta el observatorio para los 6 insumos base (Dic 2026 – Mar 2027 en Colima):**

| Insumo Base | Modelo Ganador | MAPE (%) | Proyección Dic 2026 -> Mar 2027 | IC 95% Mar 2027 |
| :--- | :--- | :---: | :---: | :---: |
| **Papa Alpha** | `ARIMA (1,1,1)` | `2.09%` | `$30.88 -> $31.12 / kg` | `[$19.90, $42.35]` |
| **Aguacate Hass** | `Modelo de Holt` | `9.35%` | `$50.95 -> $50.06 / kg` | `[$18.57, $81.55]` |
| **Chile Serrano** | `SES` | `9.73%` | `$48.50 -> $48.50 / kg` | `[$10.69, $86.31]` |
| **Limón con semilla #5** | `Holt-Winters` | `15.58%` | `$28.12 -> $35.04 / kg` | `[$17.05, $53.03]` |
| **Cebolla Bola** | `SES` | `16.91%` | `$32.00 -> $32.00 / kg` | `[$12.58, $51.42]` |
| **Jitomate Saladette** | `ARIMA (1,1,1)` | `23.38%` | `$30.25 -> $27.37 / kg` | `[$15.50, $39.25]` |

- **Decisión recomendada:** Antes de aceptar un aumento brusco en aguacate en Colima, revisar si el dólar FIX (`SF43718` en Pestaña 1) subió esa semana. En papa alpha (`MAPE 2.09%`) y cebolla bola, la estabilidad facilita planeación quincenal; en jitomate y chile serrano conviene compra escalonada para evitar merma.

---

## Hallazgo 3: Colima, Guadalajara y Morelia operan como dos mercados estructuralmente distintos
- **Qué vimos:** Aunque en tasas porcentuales mensuales (`MoM`, `p = 0.382`) y anuales (`YoY`, `p = 0.575`) las tres plazas suben o bajan casi al mismo ritmo, al analizar juntas las 7 variables económicas sobre `N = 856` observaciones el análisis multivariado confirma diferencias reales (**MANOVA Wilks = 0.2267, Pillai = 0.8853, `p < 0.001`**):
  - **Colima:** Cotizaciones principalmente por **kilogramo**, menor dispersión entre bodegas (`spread = 23.7%`) y `8.4` registros mensuales promedio. Ideal para compra ágil de reposición diaria.
  - **Guadalajara y Morelia:** Alta frecuencia (`26.8` y `20.4` obs/mes) y presentaciones por **caja o arpilla de mayor volumen**, con mayor amplitud de precios en Guadalajara (`spread = 59.5%`, frente a `25.4%` en Morelia).
- **Decisión recomendada:** Para insumos estables con alto volumen semanal (cebolla bola, papa alpha y jitomate saladette), consolidar pedidos desde Guadalajara o Morelia solo cuando el diferencial equivalente `$/kg` en Pestaña 1 supere el costo de traslado; para compra fina diaria, negociar en Colima usando la mediana histórica del observatorio.

---

## Cómo Usar el Observatorio en 60 Segundos cada Semana
1. Abrir la **Pestaña 1 (`Precios`)**: si el Semáforo marca **Verde** (debajo del percentil 25), adelantar surtido de insumos poco perecederos a 2–3 semanas; si marca **Rojo** (encima del percentil 75), comprar **justo a tiempo** para reducir merma.
2. Revisar la **Pestaña 2 (`Pronósticos`)** antes de planear costos de eventos o menús del mes siguiente para cualquiera de los 6 insumos base.
3. Verificar las **Pestañas 3 y 6 (`Calidad y Demo` / `PCA y Sello TDL 6/6`)**: garantiza que ninguna cotización invertida o corrupta contaminó el cálculo (`26` anomalías únicas bloqueadas automáticamente en cuarentena y `0` secretos o datos personales expuestos).
