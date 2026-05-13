# Determinantes de la productividad laboral en el sector manufacturero colombiano 2018-2022

**Maestría en Analítica e Inteligencia de Negocios — Universidad de La Salle**

Diego Samir Hoyos Gómez | Laura Viviana Chávez Piraján

---

## Descripción del proyecto

Este proyecto analiza el efecto de la orientación exportadora sobre la productividad laboral
en los establecimientos del sector manufacturero colombiano durante el período 2018–2022,
usando microdatos de la Encuesta Anual Manufacturera (EAM) del DANE.

## Estructura del proyecto

```
proyecto_eam/
├── data/
│   ├── raw/          Archivos originales descargados del DANE y BanRep (no se modifican)
│   ├── interim/      Datos intermedios procesados
│   └── processed/    Panel final consolidado (output principal)
├── src/              Módulos Python reutilizables
├── notebooks/        Jupyter Notebooks con el análisis
├── outputs/
│   ├── figures/      Gráficas exportadas
│   └── tables/       Tablas de resultados
├── requirements.txt  Dependencias del proyecto
└── README.md         Este archivo
```

## Cómo reproducir el análisis

1. Crear un entorno virtual de Python 3.10:
   ```bash
   python -m venv venv
   source venv/bin/activate    # Linux/Mac
   venv\Scripts\activate       # Windows
   ```

2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Colocar los archivos de microdatos de la EAM 2018–2022 en `data/raw/`:
   - `EAM_2018.csv`
   - `EAM_2019.csv`
   - `EAM_2020.csv`
   - `EAM_ANONIMIZADA_2021.csv`
   - `EAM_ANONIMIZADA_2022.xlsx`
   - `IPP_2018_2022.xlsx` (IPP Industria Manufacturera del Banco de la República)

4. Ejecutar los notebooks en orden:
   - `01_construccion_panel.ipynb` — construye el panel consolidado
   - `02_OE1_descriptivo.ipynb` — análisis descriptivo
   - `03_OE2_pca_kmeans.ipynb` — PCA y clustering

## Fuentes de datos

- **EAM (Encuesta Anual Manufacturera)** — DANE
  https://microdatos.dane.gov.co
- **IPP Industria Manufacturera** — Banco de la República
  https://www.banrep.gov.co/es/estadisticas/indice-precios-productor-ipp

## Variables clave del panel

| Variable    | Descripción                                          |
|-------------|------------------------------------------------------|
| nordest     | Identificador del establecimiento                    |
| periodo     | Año (2018-2022)                                      |
| dpto        | Departamento                                         |
| ciiu4       | Clasificación CIIU Rev. 4                            |
| PORCVT      | Valor ventas al exterior (miles de pesos corrientes) |
| VALORVEN    | Ventas totales (miles de pesos corrientes)           |
| VALAGRI     | Valor agregado (miles de pesos corrientes)           |
| personal    | Personal ocupado total (variable derivada)           |
| pl_real     | Productividad laboral real (variable derivada)       |
| exportador  | Dummy: 1 si PORCVT > 0, 0 si no                      |
