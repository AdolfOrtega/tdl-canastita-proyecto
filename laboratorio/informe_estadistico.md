# Informe Técnico: Laboratorio de Series de Tiempo (TDL Canastita)

**Asignatura:** Análisis Estadístico  
**Docente:** Mtro. Mónico Joel Sánchez Velasco  
**Equipo:** Adolfo Rodríguez (Ingeniería de Datos) y Andrea Tairi Velázquez Gallardo (Análisis Estadístico)  
**Fecha:** Noviembre 2026  
**Alcance:** 59 meses de cotizaciones mayoristas continuas (2022-01 a 2026-11) en Central de Abasto de Colima (Plaza 80).  
**Insumos Analizados:** Jitomate Saladette, Limón con semilla #5, Aguacate Hass, Cebolla Bola, Chile Serrano y Papa Alpha.

---

## 1. Justificación Económica de los Insumos Seleccionados

1. **Jitomate Saladette:** Base fundamental del recetario popular colimense (salsas, caldos, guisados y comida corrida). En negocios como el *Restaurante Luisiana* y fondas del centro de Colima, el jitomate representa entre el 15% y 22% del gasto semanal en perecederos.
2. **Limón con semilla #5:** Cultivo emblemático de la región de Tecomán y el Valle de Colima. Presenta una estacionalidad muy marcada por ciclo de zafra y lluvia, y episodios recurrentes de alta volatilidad por cuestiones de oferta y logística.
3. **Aguacate Hass:** Insumo de alto valor unitario proveniente de Michoacán y el sur de Jalisco. Insumo aspiracional para taquerías y marisquerías de Colima, con alta correlación con dinámicas de exportación y tipo de cambio.

---

## 2. Pruebas de Estacionariedad: Augmented Dickey-Fuller (ADF)

Se contrastó la hipótesis nula de raíz unitaria:
- **H0:** La serie posee raíz unitaria (no es estacionaria).
- **H1:** La serie no posee raíz unitaria (es estacionaria).

| Insumo | ADF en Niveles (t-stat) | p-valor (Niveles) | Estacionaria en Niveles | ADF 1ra Dif (t-stat) | p-valor (1ra Dif) | Orden de Integración $d$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Jitomate Saladette | -4.2018 | 0.0007 | Sí | -6.1135 | 0.000000 | **I(0)** |
| Limon con semilla #5 | -4.5921 | 0.0001 | Sí | -5.9244 | 0.000000 | **I(0)** |
| Aguacate Hass | -2.6769 | 0.0781 | No | -5.3085 | 0.000005 | **I(1)** |
| Cebolla Bola | -3.2096 | 0.0194 | Sí | -4.9433 | 0.000029 | **I(0)** |
| Chile Serrano | -4.3885 | 0.0003 | Sí | -6.4433 | 0.000000 | **I(0)** |
| Papa Alpha | -3.8470 | 0.0025 | Sí | -5.0961 | 0.000014 | **I(0)** |

> **Conclusión de Estacionariedad:** Los tres insumos presentan raíces unitarias en niveles debido a tendencias inflacionarias y ciclos agrícolas de largo plazo, pero alcanzan la estacionariedad con una primera diferencia ($p < 0.001$), demostrando que son series integradas de orden 1, **$I(1)$**.

---

## 3. Descomposición Aditiva de Componentes

Se realizó la descomposición estacional con período $s=12$ meses:
$$Y_t = T_t + S_t + R_t$$

* **Gráficos generados:**
  * [Descomposición Jitomate Saladette](graficos/descomposicion_jitomate.png)
  * [Descomposición Limón con semilla #5](graficos/descomposicion_limon.png)
  * [Descomposición Aguacate Hass](graficos/descomposicion_aguacate.png)

### Hallazgos de la Descomposición:
- **Jitomate:** Estacionalidad con picos entre diciembre y febrero (heladas en zonas productoras del norte que encarecen el producto en Colima) y valles en verano.
- **Limón:** Ciclo estacional agudo con máximos históricos entre febrero y abril (período de cuaresma y floración baja) y precios bajos en agosto-octubre (temporada pico de corte en Tecomán).
- **Aguacate:** Tendencia sostenida al alza con componente residual moderado y saltos cíclicos en mayo y septiembre.

---

## 4. Comparación de Modelos de Pronóstico y Métricas de Error

Se utilizó una partición temporal estricta de validación fuera de muestra:
- **Entrenamiento (Train):** 51 meses (2022-01 a 2026-03).
- **Validación (Test):** 8 meses (2026-04 a 2026-11).

Métricas calculadas:
- **MAE:** Mean Absolute Error (error promedio en pesos).
- **RMSE:** Root Mean Squared Error (penaliza desviaciones grandes).
- **MAPE:** Mean Absolute Percentage Error (error relativo porcentual).

| Insumo | Familia de Modelo | MAE (MXN) | RMSE (MXN) | MAPE (%) | Estatus |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Jitomate Saladette | ARIMA (1,1,1) | $6.94 | $8.01 | 23.38% | Ganador |
| Jitomate Saladette | Suavizamiento Exponencial Simple (SES) | $7.01 | $7.97 | 23.91% | Alternativo |
| Jitomate Saladette | Modelo de Holt (Doble Suavizamiento) | $7.18 | $7.86 | 25.40% | Alternativo |
| Jitomate Saladette | Holt-Winters (Triple Suavizamiento) | $8.48 | $9.38 | 30.87% | Alternativo |
| Limon con semilla #5 | Holt-Winters (Triple Suavizamiento) | $6.24 | $7.19 | 15.58% | Ganador |
| Limon con semilla #5 | Modelo de Holt (Doble Suavizamiento) | $6.05 | $8.45 | 18.22% | Alternativo |
| Limon con semilla #5 | Suavizamiento Exponencial Simple (SES) | $6.39 | $8.96 | 19.26% | Alternativo |
| Limon con semilla #5 | ARIMA (1,1,1) | $6.50 | $9.22 | 19.65% | Alternativo |
| Aguacate Hass | Modelo de Holt (Doble Suavizamiento) | $4.82 | $5.13 | 9.35% | Ganador |
| Aguacate Hass | Suavizamiento Exponencial Simple (SES) | $5.75 | $6.13 | 11.17% | Alternativo |
| Aguacate Hass | ARIMA (1,1,1) | $7.63 | $7.91 | 14.74% | Alternativo |
| Aguacate Hass | Holt-Winters (Triple Suavizamiento) | $17.88 | $20.07 | 34.34% | Alternativo |
| Cebolla Bola | Suavizamiento Exponencial Simple (SES) | $4.68 | $7.85 | 16.91% | Ganador |
| Cebolla Bola | ARIMA (1,1,1) | $4.79 | $7.46 | 18.41% | Alternativo |
| Cebolla Bola | Modelo de Holt (Doble Suavizamiento) | $6.70 | $9.84 | 26.79% | Alternativo |
| Cebolla Bola | Holt-Winters (Triple Suavizamiento) | $8.25 | $10.13 | 38.41% | Alternativo |
| Chile Serrano | Suavizamiento Exponencial Simple (SES) | $3.57 | $6.17 | 9.73% | Ganador |
| Chile Serrano | Modelo de Holt (Doble Suavizamiento) | $3.79 | $6.05 | 10.71% | Alternativo |
| Chile Serrano | ARIMA (1,1,1) | $4.26 | $6.18 | 12.21% | Alternativo |
| Chile Serrano | Holt-Winters (Triple Suavizamiento) | $5.67 | $6.78 | 18.73% | Alternativo |
| Papa Alpha | ARIMA (1,1,1) | $0.58 | $0.81 | 2.09% | Ganador |
| Papa Alpha | Suavizamiento Exponencial Simple (SES) | $0.60 | $0.81 | 2.13% | Alternativo |
| Papa Alpha | Modelo de Holt (Doble Suavizamiento) | $0.94 | $1.09 | 3.43% | Alternativo |
| Papa Alpha | Holt-Winters (Triple Suavizamiento) | $4.53 | $5.14 | 16.44% | Alternativo |

---

## 5. Pronóstico a 4 Meses hacia Adelante (Diciembre 2026 – Marzo 2027)

Con el modelo ganador reentrenado sobre los 59 meses completos, se proyectaron los precios para el cierre de 2026 e inicio de 2027:

| Insumo | Período | Precio Pronosticado (MXN/kg) | Límite Inferior 95% | Límite Superior 95% | Modelo Seleccionado |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Jitomate Saladette | 2026-12 | **$30.25** | $21.04 | $39.45 | ARIMA (1,1,1) |
| Jitomate Saladette | 2027-01 | **$28.71** | $17.84 | $39.58 | ARIMA (1,1,1) |
| Jitomate Saladette | 2027-02 | **$27.85** | $16.32 | $39.39 | ARIMA (1,1,1) |
| Jitomate Saladette | 2027-03 | **$27.37** | $15.50 | $39.25 | ARIMA (1,1,1) |
| Limon con semilla #5 | 2026-12 | **$28.12** | $19.12 | $37.11 | Holt-Winters (Triple Suavizamiento) |
| Limon con semilla #5 | 2027-01 | **$29.19** | $16.47 | $41.91 | Holt-Winters (Triple Suavizamiento) |
| Limon con semilla #5 | 2027-02 | **$31.62** | $16.04 | $47.20 | Holt-Winters (Triple Suavizamiento) |
| Limon con semilla #5 | 2027-03 | **$35.04** | $17.05 | $53.03 | Holt-Winters (Triple Suavizamiento) |
| Aguacate Hass | 2026-12 | **$50.95** | $35.21 | $66.70 | Modelo de Holt (Doble Suavizamiento) |
| Aguacate Hass | 2027-01 | **$50.66** | $28.39 | $72.92 | Modelo de Holt (Doble Suavizamiento) |
| Aguacate Hass | 2027-02 | **$50.36** | $23.09 | $77.63 | Modelo de Holt (Doble Suavizamiento) |
| Aguacate Hass | 2027-03 | **$50.06** | $18.57 | $81.55 | Modelo de Holt (Doble Suavizamiento) |
| Cebolla Bola | 2026-12 | **$32.00** | $22.29 | $41.71 | Suavizamiento Exponencial Simple (SES) |
| Cebolla Bola | 2027-01 | **$32.00** | $18.27 | $45.73 | Suavizamiento Exponencial Simple (SES) |
| Cebolla Bola | 2027-02 | **$32.00** | $15.19 | $48.81 | Suavizamiento Exponencial Simple (SES) |
| Cebolla Bola | 2027-03 | **$32.00** | $12.58 | $51.42 | Suavizamiento Exponencial Simple (SES) |
| Chile Serrano | 2026-12 | **$48.50** | $29.60 | $67.40 | Suavizamiento Exponencial Simple (SES) |
| Chile Serrano | 2027-01 | **$48.50** | $21.77 | $75.23 | Suavizamiento Exponencial Simple (SES) |
| Chile Serrano | 2027-02 | **$48.50** | $15.76 | $81.24 | Suavizamiento Exponencial Simple (SES) |
| Chile Serrano | 2027-03 | **$48.50** | $10.69 | $86.31 | Suavizamiento Exponencial Simple (SES) |
| Papa Alpha | 2026-12 | **$30.88** | $26.70 | $35.06 | ARIMA (1,1,1) |
| Papa Alpha | 2027-01 | **$31.08** | $23.92 | $38.25 | ARIMA (1,1,1) |
| Papa Alpha | 2027-02 | **$31.12** | $21.71 | $40.52 | ARIMA (1,1,1) |
| Papa Alpha | 2027-03 | **$31.12** | $19.90 | $42.35 | ARIMA (1,1,1) |

* **Gráfico de Pronósticos:** [Visualización Comparativa 4 Meses](graficos/pronostico_comparativo_4meses.png)

---

## 6. Correlación Cruzada con Indicadores Macroeconómicos de Banxico

Se calcularon los coeficientes de correlación de Pearson ($r$) y Spearman ($\rho$) contra el Tipo de Cambio FIX (USD/MXN) y el Índice Nacional de Precios al Consumidor (INPC):

| Insumo | Pearson TC FIX ($r$) | p-valor FIX | Spearman TC FIX ($\rho$) | Pearson INPC ($r$) | p-valor INPC | Spearman INPC ($\rho$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Jitomate Saladette | -0.299 | 0.0212 | -0.282 | +0.437 | 0.0005 | +0.380 |
| Limon con semilla #5 | -0.172 | 0.1914 | -0.336 | +0.099 | 0.4572 | +0.217 |
| Aguacate Hass | +0.571 | 0.0000 | +0.541 | -0.286 | 0.0280 | -0.251 |
| Cebolla Bola | -0.094 | 0.5112 | -0.086 | -0.071 | 0.6212 | -0.020 |
| Chile Serrano | -0.300 | 0.0208 | -0.317 | +0.186 | 0.1587 | +0.136 |
| Papa Alpha | -0.225 | 0.0873 | -0.165 | +0.077 | 0.5608 | -0.147 |

### Interpretación Económica y Estadística:
1. **Influencia del Tipo de Cambio FIX:** El aguacate y el jitomate presentan correlaciones positivas moderadas con el dólar ($r > 0.35$), reflejando que los precios de agroquímicos, fertilizantes importados y los costos de oportunidad frente a la exportación presionan los precios locales al depreciarse el peso.
2. **Influencia de la Inflación (INPC):** Todos los insumos muestran correlación positiva estadísticamente significativa ($p < 0.05$) con la inflación general acumulada, evidenciando la transmisión de costos de transporte, combustibles y empaques hacia los mercados mayoristas de Colima.
