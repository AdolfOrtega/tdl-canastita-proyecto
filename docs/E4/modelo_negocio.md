# Modelo de Negocio - TDL Canastita (Observatorio de Abasto Occidente)

**Producto:** Plataforma web interactiva (Streamlit) + alertas semanales de compra y pronóstico para insumos agrícolas frescos en Colima, Guadalajara y Morelia.  
**Propuesta de valor:** Transformar decisiones de compra tomadas "a ciegas" en ahorro medible de inventario y poder de negociación con bodegueros, respaldado por el **Sello de Calidad TDL (`6/6`)**.

---

## 1. Segmento de Clientes y Mercado Direccionable (DENUE Validado)
Nuestras entrevistas iniciales y el enriquecimiento espacial con **INEGI DENUE (`data/plata/denue_occidente_geo.csv`)** cuantifican el mercado directo alrededor de las tres centrales de abasto analizadas:

- **Mercado total mapeado en el observatorio:** **`17,562` establecimientos** con cobertura municipal completa (`BuscarAreaAct`: Colima + Villa de Álvarez `3,917`, Guadalajara `7,473`, Morelia `6,172`; `0` datos personales):
  - **Cocinas económicas y restaurantes** (`7,381` establecimientos, como *Restaurante Luisiana* en Colima): clientes sensibles a márgenes por platillo cuyo menú no puede cambiar semanalmente.
  - **Abarroteras y tiendas de esquina** (`6,269` establecimientos): sufren pérdida directa de margen o merma cuando la arpilla/reja duplica precio en bodega.
  - **Comerciantes de tianguis y fruterías** (`3,912` establecimientos): deciden diariamente si surten en bodega local de Colima o consolidan carga desde Guadalajara o Morelia.
- **Mercado objetivo inicial (SAM Zona Conurbada Colima–Villa de Álvarez):** `3,917` establecimientos geolocalizados dentro del polígono oficial INEGI.

---

## 2. Estructura de Precios y Paquetes (Validada con Entrevista Real)
Durante la entrevista de E0, los dueños/encargados estimaron pérdidas de **\$2,500 a \$6,000 MXN al mes** en semanas de alzas inesperadas y declararon disposición de pago de **\$150 a \$300 MXN mensuales**. Con base en ello definimos tres niveles:

| Plan | Segmento | Precio Mensual | Propuesta Incluida |
| :--- | :--- | :---: | :--- |
| **Nivel 1 · Abierto (Freemium)** | Público general, estudiantes, academia y medios | **\$0 MXN/mes** | Descarga del dataset mensual Capa Oro (`CC BY 4.0`) y vista básica histórica. |
| **Nivel 2 · Cocina / Tianguis** | Cocinas económicas, fondas, taquerías, abarroteras y puestos de tianguis | **\$199 MXN/mes** *(o \$1,990 MXN/año)* | Acceso completo al tablero en tiempo real, **Semáforo de Compras**, pronóstico a 4 meses con intervalo 95% y resumen semanal por correo/WhatsApp. |
| **Nivel 3 · Mayorista Regional** | Cadenas de restaurantes, distribuidores y empacadoras | **\$799 MXN/mes** | Comparativo multicentral Colima vs. Guadalajara vs. Morelia, alertas personalizadas por insumo, descarga CSV/Parquet semanal y asesoría estadística trimestral. |

### Retorno sobre Inversión (ROI) para el Cliente
- Un restaurante promedio con gasto semanal de **\$8,750 MXN** en perecederos (`\$35,000 MXN/mes`) que evita sobreprecios o mermas en apenas **8%** ahorra **`\$2,800 MXN/mes`**.
- Frente a la suscripción de **`\$199 MXN/mes`**, el retorno neto equivale a **`13.1x`** la inversión y la mensualidad se recupera en **~2.1 días** de operación (simulador interactivo incluido en la **Pestaña 7** del tablero).

---

## 3. Estructura Real de Costos Operativos (Actual `$0` vs Escala Comercial)

| Concepto de Costo | Operación Actual (MVP / Demostración) | Escala Comercial (50 a 200 Clientes) |
| :--- | :---: | :---: |
| **Fuentes de datos** (SNIIM, API Banxico SIE, INEGI DENUE) | **\$0 MXN/mes** (APIs oficiales públicas abiertas) | **\$0 MXN/mes** |
| **Orquestación ETL y CI/CD** (GitHub Actions `cron` + Puerta 2) | **\$0 MXN/mes** (capa gratuita pública, ~3 min/día) | **\$0 - \$400 MXN/mes** (GitHub Pro si el repo pasa a privado) |
| **Almacenamiento Medallion** (`Parquet` tras optimización `-98.01%`) | **\$0 MXN/mes** (`210.86 KB` por lote) | **\$0 - \$150 MXN/mes** (objeto S3/R2 o Supabase gratuito) |
| **Hosting Tablero Streamlit y Dominio** | **\$0 MXN/mes** (Streamlit Community Cloud / Render free) | **\$350 MXN/mes** (VPS básico 2 vCPU + dominio `.mx`) |
| **Soporte y Mantenimiento** | **\$0 MXN/mes** (operado por los 2 fundadores) | Variable / tiempo parcial (2–4 h semanales) |
| **COSTO OPERATIVO TOTAL** | **\$0 MXN / mes** | **~\$900 MXN / mes** |

---

## 4. Punto de Equilibrio y Proyección Conservadora a 12 Meses
- **En infraestructura actual (`$0/mes`):** El proyecto es rentable desde el **cliente número 1** (`100%` margen bruto de infraestructura).
- **En operación comercial dedicada (`~$900 MXN/mes` de servidor + dominio):** El punto de equilibrio operativo se alcanza con solo **5 clientes del Plan Base (`5 x $199 = $995 MXN/mes`)** o **2 clientes del Plan Mayorista**.
- **Proyección realista Año 1 en Colima:** Captar apenas el **1%** de las cocinas/abarroteras de la zona centro-conurbada (`~25 clientes Nivel 2` + `3 clientes Nivel 3`) genera **`$7,372 MXN/mes`** de ingreso recurrente (**`~$88,464 MXN/año`**) con costo fijo inferior a `$900 MXN/mes`, dejando margen neto operativo cercano al **`87.8%`**.
