# 🚌 Análisis y Predicción de la Demanda de Transporte Público Urbano mediante la Integración de Fuentes de Datos Abiertos

**Trabajo Final de Máster (TFM)** — Máster Universitario en Ciencia de Datos (UOC)  
**Área:** Big Data Analytics en Sistemas de Transporte  
**Autor:** Luis Alfonso Serrano Valcárcel  
**Tutor:** Jairo Rafael Montoya Torres | **PRA:** Susana Acedo Nadal  
**Fecha:** Diciembre de 2026  

---

## 📋 Descripción del Proyecto

Este repositorio recoge el flujo de ingeniería de datos (ETL), el análisis exploratorio, la ingeniería de características y los modelos predictivos desarrollados para estimar la **demanda diaria de viajeros en la red de autobuses de la Empresa Municipal de Transportes (EMT) de Madrid**.

El proyecto integra de forma automatizada cinco portales institucionales de datos abiertos bajo un esquema de **validación temporal estricta fuera de muestra (*out-of-sample*)** sobre el ejercicio 2026 (273 días), comparando un modelo econométrico clásico (**SARIMAX**) frente a tres algoritmos de aprendizaje automático basados en árboles (**Random Forest**, **XGBoost** y **LightGBM**).

---

## 🗂️ Fuentes de Datos Abiertos Utilizadas

| Fuente Institucional | Conjunto de Datos | Variables Principales |
| :--- | :--- | :--- |
| **EMT Madrid OpenData** | Demanda diaria de viajeros en autobús | `pasajeros` (total diario agregado de la red) |
| **AEMET OpenData** | Climatología diaria (Estación Madrid-Retiro) | `precipitacion_mm`, `temp_med`, `viento_racha_kmh` |
| **Ayuntamiento de Madrid (Informo)** | Tráfico en tiempo real e histórico | `carga_trafico_pct`, `intensidad_trafico_med`, `velocidad_media_kmh` |
| **Ayuntamiento de Madrid** | Red de Calidad del Aire | `no2_media`, `pm10_media`, `protocolo_contaminacion` |
| **MITECO** | Histórico de precios diarios de carburantes | `precio_diesel_eur`, `precio_gasolina95_eur` |

---

## ⚙️ Arquitectura y Pipeline ETL

El procesamiento de datos se ejecuta de forma modular en **Python 3.12** garantizando la causalidad temporal y evitando cualquier fuga de información (*data leakage*):

1. **Ingesta y estandarización:** Normalización de esquemas y fechas en formato ISO-8601 (`AAAA-MM-DD`).
2. **Consolidación al grano diario:** Agregación de la demanda total de la red EMT y resampleo diario de las series de tráfico y calidad del aire.
3. **Imputación no prospectiva:** Tratamiento controlado de valores ausentes sin utilizar información futura.
4. **Ingeniería de características (34 variables):**
   * *Calendario normativo, escolar y tarifario:* `es_festivo`, `es_vacaciones_escolares`, `es_laborable_pleno`, `es_gratuidad_emt`, `es_semana_post_reyes` y componentes cíclicos.
   * *Variables inerciales:* Retardos autorregresivos (`t-1`, `t-7`, `t-14`, `t-28`), medias móviles (`7` y `30` días con `shift(1)`) y desviación típica móvil (`7` días).
   * *Exógenas continuas:* Congestión viaria, meteorología, contaminación y precios de carburantes.
5. **Ventana de calentamiento y partición temporal:** Descarte de los primeros días de enero de 2019 sin historial completo de retardos y exclusión del periodo pandémico (2020–2022), consolidando **2.799 observaciones diarias**.
   * **Entrenamiento:** 2019, 2023, 2024 y 2025.
   * **Test prospectivo:** Enero – Septiembre de 2026 (273 días).

---

## Resultados Principales (Test Prospectivo 2026)

Sobre una demanda media diaria de ~1,33 millones de viajeros, los cuatro modelos superan el **90 % de varianza explicada (\\(R^2 > 0,90\\))** con un error relativo (WAPE) entre el **5,3 % y el 6,3 %**:

| Modelo | RMSE (Viaj.) | MAE (Viaj.) | WAPE (%) | MdAPE (%) | \\(R^2\\) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **SARIMAX** *(Baseline Econométrico)* | **110.040** | 71.280 | 5,36 % | 3,68 % | **0,933** |
| **Random Forest** *(Bagging)* | 116.945 | **70.784** | **5,32 %** | **3,41 %** | 0,924 |
| **XGBoost** *(Gradient Boosting)* | 122.149 | 78.015 | 5,86 % | 3,82 % | 0,917 |
| **LightGBM** *(Leaf-wise Boosting)* | 129.536 | 84.286 | 6,34 % | 4,16 % | 0,907 |

### Hallazgos clave
* **Predictores dominantes:** La carga de tráfico urbano privado (`carga_trafico_pct`) y el calendario laboral (`es_laborable_pleno`, `es_festivo`) concentran el mayor peso explicativo en la demanda del autobús urbano.
* **Auditoría del desajuste de enero:** La infraestimación detectada en los laborables posteriores a Reyes se explica por una caída atípica en los registros de carga viaria de los sensores municipales en enero de 2026 junto al arrastre inercial (*Lag Carryover Effect*) de las semanas navideñas, convergiendo el modelo desde febrero (\\(R^2 > 0,95\\) entre febrero y septiembre).

---

## Stack Tecnológico

* **Lenguaje:** Python 3.12
* **Manipulación y análisis de datos:** `pandas (v2.2)`, `numpy (v1.26)`
* **Modelización econométrica y ML:** `statsmodels (v0.14)`, `scikit-learn (v1.4)`, `xgboost (v2.0)`, `lightgbm (v4.3)`
* **Visualización y BI:** `matplotlib (v3.8)`, `seaborn (v0.13)`, **Power BI**
* **Control de versiones y entorno:** Git, GitHub, VS Code / Jupyter Notebooks

---

## Estructura del Repositorio *(ejemplo adaptable)*

```text
├── data/
│   ├── raw/                  # Datos brutos descargados de portales Open Data
│   └── processed/            # Dataset unificado diario (dataset_demand_madrid_daily.csv)
├── notebooks/                # Análisis exploratorio (EDA) y prototipado
├── src/
│   ├── etl/                  # Scripts de ingesta, limpieza y feature engineering
│   └── models/               # Entrenamiento y validación (SARIMAX, RF, XGBoost, LightGBM)
├── figures/                  # Gráficos de validación 2026 e importancia de variables
├── powerbi/                  # Cuadro de mando interactivo (.pbix)
├── docs/                     # Memoria del TFM
├── requirements.txt          # Dependencias del proyecto
└── README.md
