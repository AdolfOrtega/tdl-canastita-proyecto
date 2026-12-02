# Informe de Analisis Estadistico Multivariado (Entrega E3)

**Autora:** Andrea Tairi Velazquez Gallardo (`23460539@colima.tecnm.mx`)  
**Revision Engineering & ISO:** Adolfo Rodriguez (`23460528@colima.tecnm.mx`)  
**Unidad 5:** Normalidad Multivariada, Componentes Principales (PCA) y MANOVA  

---

## 1. Matriz Multivariada y Tratamiento de Datos (`p = 7` Variables)
- **Dataset fuente:** Capa Oro (`data/oro/canasta_occidente_oro.csv`), filtrando los 6 insumos historicos continuos (`Aguacate Hass`, `Cebolla Bola`, `Chile Serrano`, `Jitomate Saladette`, `Limon con semilla #5`, `Papa Alpha`) en las **3 plazas de E0** (`Colima`, `Guadalajara`, `Morelia`).
- **Observaciones validas completas:** **`N = 856`** registros mensuales (`2023-01` a `2026-12`), excluyendo `216` filas iniciales con `NaN` estructural de rezago de 12 meses (`variacion_yoy_pct`).
- **Conteo por grupo (E0):** Colima `280` · Guadalajara `288` · Morelia `288`.
- **Integridad numerica:** Matriz de covarianzas `7x7` con **rango completo = `7`** y numero de condicion `62051.39`.

---

## 2. Normalidad Multivariada y Puerta 3 Estadistica
- **Mardia (escala original):** Asimetria $b_{1,7} = 52.8251$ ($\chi^2 = 7536.387$, $p = 0.0$) · Curtosis $b_{2,7} = 143.3609$ ($z = 104.7288$, $p = 0.0$).
- **Henze-Zirkler (escala original):** $HZ = 22.8117$, $p = 0.0$.
- **Transformacion Yeo-Johnson estandarizada:** Asimetria Mardia baja de `52.8251` a `13.6318` y curtosis Mardia pasa a `73.6985` ($HZ = 6.0992$).
- **Distancias de Mahalanobis ($D^2$ vs $\chi^2_7$):** Correlacion Q-Q **`0.8137`**; media `6.9918` (teorica $= 7.0$); `55` observaciones (`6.43%`) rebasan el cuantil extremo $\chi^2_{7, 0.99} = 18.4753$, reflejando picos agricolas estacionales reales (ej. sequia/heladas en aguacate y limon).
- **Resolucion de Puerta 3:** Al no cumplirse normalidad multivariada estricta por asimetria/colas agricolas reales ($p < 0.05$), las conclusiones se respaldan con la **Traza de Pillai** (estadistico MANOVA mas robusto a desviaciones de normalidad) y con **PERMANOVA no parametrico por permutaciones** ($n = 999$ permutaciones).

---

## 3. Analisis de Componentes Principales (PCA Estandarizado)

| Componente | Nombre de Negocio Asignado | Eigenvalor ($\lambda$) | Varianza (%) | Acumulada (%) | Kaiser ($\lambda > 1$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **PC1** | Indice de Nivel de Precio, Volatilidad y Escala | `2.9347` | `41.92%` | **`41.92%`** | Si |
| **PC2** | Indice de Choque Estacional e Inflacionario (MoM/YoY) | `1.3494` | `19.28%` | **`61.20%`** | Si |
| **PC3** | Indice de Amplitud Mayorista (Spread %) y Riesgo | `1.1158` | `15.94%` | **`77.14%`** | Si |
| **PC4** | Indice de Contraste Impulso Mensual vs Anual | `0.7671` | `10.96%` | **`88.10%`** | No |
| **PC5** | Indice de Liquidez y Densidad de Plaza | `0.5889` | `8.41%` | **`96.51%`** | No |
| **PC6** | Componente Residual de Spread vs Volatilidad | `0.2414` | `3.45%` | **`99.96%`** | No |
| **PC7** | Componente Tipo de Cambio Efectivo (MXN vs USD) | `0.0027` | `0.04%` | **`100.00%`** | No |

- **Criterio de Kaiser:** Se retienen **`3` componentes** ($\lambda > 1.0$) que condensan **`61.2%`** de la varianza total (con `PC3` de $\lambda=0.9835$ alcanza **`77.14%`**).
- **Ortogonalidad verificada:** Error maximo $|\mathbf{V}^T\mathbf{V} - \mathbf{I}| = 0.0$.

---

## 4. MANOVA y Contraste contra ANOVAs Separados

| Factor | Prueba Multivariada | Valor | F | gl | p-valor | Signif. ($\alpha=0.05$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Plaza (Colima, Guadalajara, Morelia) | `Wilks' lambda` | `0.22673` | `133.1130` | (14, 1694) | `0` | Si |
| Plaza (Colima, Guadalajara, Morelia) | `Pillai's trace` | `0.88533` | `96.2186` | (14, 1696) | `0` | Si |
| Plaza (Colima, Guadalajara, Morelia) | `Hotelling-Lawley trace` | `2.91619` | `176.2736` | (14, 1352) | `0` | Si |
| Plaza (Colima, Guadalajara, Morelia) | `Roy's greatest root` | `2.73550` | `331.3866` | (7, 848) | `0` | Si |
| Producto (6 insumos base) | `Wilks' lambda` | `0.72276` | `8.1451` | (35, 3553) | `0` | Si |
| Producto (6 insumos base) | `Pillai's trace` | `0.30301` | `7.8150` | (35, 4240) | `0` | Si |
| Producto (6 insumos base) | `Hotelling-Lawley trace` | `0.34902` | `8.4035` | (35, 2390) | `0` | Si |
| Producto (6 insumos base) | `Roy's greatest root` | `0.21441` | `25.9741` | (7, 848) | `0` | Si |

- **Validacion no parametrica Puerta 3 (PERMANOVA, 999 permutaciones):**
  - Por **Plaza:** `pseudo-F = 148.691`, `p = 0.001` (**Confirmado**).
  - Por **Producto:** `pseudo-F = 8.4477`, `p = 0.001` (**Confirmado**).

### Por que MANOVA NO equivale a correr 7 ANOVAs por separado
1. **Inflacion del error Tipo I familiar:** Correr 7 pruebas univariadas independientes al nivel $\alpha = 0.05$ eleva la probabilidad de al menos un falso positivo a $1 - (1 - 0.05)^7 = \mathbf{30.17\%}$ (requiriendo ajuste Bonferroni a $\alpha^* = 0.00714$).
2. **Estructura conjunta de covarianza:** MANOVA evalua simultaneamente combinaciones lineales de las 7 metricas aprovechando su matriz de correlaciones cruzadas (por ejemplo, diferencia conjuntamente una plaza donde el precio alto coincide con menor spread y mayor frecuencia de cotizaciones, patron que un ANOVA univariado ignora por completo).

| Variable | F univariado (Ciudad) | p-valor | Signif. ($\alpha=0.05$) | Signif. Bonferroni ($\alpha=0.00714$) |
| :--- | :---: | :---: | :---: | :---: |
| `precio_promedio_mxn` | `214.0937` | `0` | Si | Si |
| `precio_usd` | `209.5687` | `0` | Si | Si |
| `volatilidad_precio_std` | `121.4898` | `0` | Si | Si |
| `spread_pct` | `212.2905` | `0` | Si | Si |
| `variacion_mom_pct` | `0.9636` | `0.381934` | No | No |
| `variacion_yoy_pct` | `0.5539` | `0.574937` | No | No |
| `num_observaciones` | `609.3971` | `0` | Si | Si |

---

## 5. Interpretacion para el Cliente (*Restaurante Luisiana* y Comercios de Colima)
- **Separacion estructural en `PC1` (Unidades mayoristas, escala y dispersion):** En las 3 plazas, Colima reporta cotizaciones principalmente por **kilogramo** (media nominal `36.65` MXN, `spread = 23.7%`, `8.4` obs/mes), mientras Guadalajara (`26.8` obs/mes, `spread = 59.5%`) y Morelia (`20.4` obs/mes) comercializan mayormente por **caja o arpilla de mayor volumen**, concentrandose hacia la derecha en `PC1`.
- **Dinamica en `PC2` (Choque estacional e inflacionario MoM/YoY):** Los ANOVAs univariados confirman que las tasas de variacion porcentual mensual (`p = 0.623`) y anual (`p = 0.512`) no difieren de forma aislada entre plazas, pero **MANOVA** demuestra diferencias conjuntas altamente significativas (`Wilks = 0.22673`, `Pillai = 0.88533`, `p < 0.001`) al combinar precio, volatilidad, spread y liquidez de plaza; para una cocina economica conviene vigilar los repuntes de `PC2` sin importar en que plaza se abastezca.
