"""
panel_builder.py
================
Orquestador principal del proceso de construcción del panel consolidado.

Este módulo articula todas las funciones de los demás módulos para producir
el dataset analítico final que sirve de insumo para todos los análisis
posteriores (OE1, OE2, OE3).

Pipeline:
    1. Cargar microdatos de cada año (data_loader)
    2. Limpiar y filtrar cada año (data_cleaner)
    3. Concatenar los 5 años en un panel único
    4. Crear variables derivadas (feature_engineering)
    5. Deflactar variables monetarias (deflactor)
    6. Calcular productividad laboral
    7. Exportar el panel final a data/processed/

Uso típico desde un notebook:
    from src.panel_builder import construir_panel
    panel = construir_panel(exportar=True)
"""

import pandas as pd
import logging

from . import config
from . import data_loader
from . import data_cleaner
from . import feature_engineering
from . import deflactor

logger = logging.getLogger(__name__)


def procesar_un_ano(year: int) -> tuple[pd.DataFrame, dict]:
    """
    Aplica el pipeline de limpieza a un año específico.

    Returns
    -------
    tuple
        (DataFrame limpio del año, dict con estadísticas)
    """
    df = data_loader.cargar_microdato_anual(year)
    df = data_cleaner.seleccionar_columnas(df)
    df = data_cleaner.convertir_tipos(df)
    df, stats = data_cleaner.filtrar_observaciones_validas(df)

    stats['año'] = year
    return df, stats


def construir_panel(
    exportar: bool = True,
    formato: str = 'csv'
) -> pd.DataFrame:
    """
    Construye el panel consolidado de la EAM 2018–2022.

    Parameters
    ----------
    exportar : bool
        Si True, exporta el panel a data/processed/.
    formato : str
        Formato de exportación: 'csv' o 'parquet' (más eficiente).

    Returns
    -------
    pd.DataFrame
        Panel consolidado con variables derivadas y deflactadas.
    """
    logger.info('=' * 70)
    logger.info('CONSTRUCCIÓN DEL PANEL EAM 2018–2022')
    logger.info('=' * 70)

    # ── Paso 1-3: Cargar, limpiar y concatenar todos los años ──────────────
    logger.info('\n[1/6] Cargando y limpiando microdatos por año...')
    dfs_años = []
    estadisticas_carga = []

    for year in config.RAW_FILES.keys():
        df_año, stats = procesar_un_ano(year)
        dfs_años.append(df_año)
        estadisticas_carga.append(stats)

    panel = pd.concat(dfs_años, ignore_index=True)
    logger.info(f'\n  Panel consolidado: {len(panel):,} observaciones × {len(panel.columns)} columnas')

    # ── Paso 4: Variables derivadas ───────────────────────────────────────
    logger.info('\n[2/6] Creando variables derivadas...')
    panel = feature_engineering.aplicar_todo(panel)
    logger.info(f'  Total columnas tras feature engineering: {len(panel.columns)}')

    # ── Paso 5: Deflactación con IPP ──────────────────────────────────────
    logger.info('\n[3/6] Deflactando variables monetarias con IPP...')
    ipp_base = data_loader.cargar_ipp()
    panel = deflactor.deflactar_panel(panel, ipp_base)

    # ── Paso 6: Calcular productividad laboral ────────────────────────────
    logger.info('\n[4/6] Calculando productividad laboral e intensidad de capital...')
    panel = deflactor.calcular_productividad_laboral(panel)
    panel = deflactor.calcular_intensidad_capital(panel)

    # ── Paso 7: Reporte final ─────────────────────────────────────────────
    logger.info('\n[5/6] Reporte de la base de datos final:')
    _imprimir_resumen(panel, estadisticas_carga)

    # ── Paso 8: Exportación ───────────────────────────────────────────────
    if exportar:
        logger.info(f'\n[6/6] Exportando panel...')
        _exportar_panel(panel, formato)
    else:
        logger.info('\n[6/6] Exportación omitida (exportar=False)')

    return panel


def _imprimir_resumen(panel: pd.DataFrame, estadisticas_carga: list) -> None:
    """Imprime un resumen descriptivo del panel construido."""
    logger.info(f'  Período cubierto:        {panel.periodo.min()} – {panel.periodo.max()}')
    logger.info(f'  Total observaciones:     {len(panel):,}')
    logger.info(f'  Establecimientos únicos: {panel.nordest.nunique():,}')
    logger.info(f'  Empresas únicas:         {panel.nordemp.nunique():,}')
    logger.info(f'  Departamentos:           {panel.dpto.nunique()}')
    logger.info(f'  Divisiones CIIU:         {panel.division_ciiu.nunique()}')
    logger.info(f'  Variables totales:       {len(panel.columns)}')
    logger.info('')
    logger.info('  Distribución por año:')
    for stats in estadisticas_carga:
        logger.info(
            f'    {stats["año"]}: {stats["final"]:>6,} obs '
            f'({stats["pct_retenido"]:.1f}% retenido)'
        )

    if 'exportador' in panel.columns:
        logger.info('')
        logger.info('  Exportadores por año:')
        export_anual = panel.groupby('periodo').agg(
            n=('exportador', 'size'),
            n_export=('exportador', 'sum'),
        )
        export_anual['pct'] = (export_anual['n_export'] / export_anual['n'] * 100).round(1)
        for año, row in export_anual.iterrows():
            logger.info(f'    {año}: {row["n_export"]:>5,} / {row["n"]:>5,} ({row["pct"]:.1f}%)')


def _exportar_panel(panel: pd.DataFrame, formato: str) -> None:
    """Exporta el panel al formato especificado."""
    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    if formato == 'csv':
        out_path = config.DATA_PROCESSED / 'panel_eam_2018_2022.csv'
        panel.to_csv(out_path, index=False, encoding='utf-8')
    elif formato == 'parquet':
        out_path = config.DATA_PROCESSED / 'panel_eam_2018_2022.parquet'
        panel.to_parquet(out_path, index=False)
    else:
        raise ValueError(f'Formato no soportado: {formato}')

    logger.info(f'  Panel exportado a: {out_path}')
    logger.info(f'  Tamaño del archivo: {out_path.stat().st_size / 1024 / 1024:.1f} MB')


def cargar_panel_procesado() -> pd.DataFrame:
    """
    Función auxiliar para cargar el panel ya construido en notebooks posteriores.
    """
    csv_path = config.DATA_PROCESSED / 'panel_eam_2018_2022.csv'
    parquet_path = config.DATA_PROCESSED / 'panel_eam_2018_2022.parquet'

    if parquet_path.exists():
        return pd.read_parquet(parquet_path)
    elif csv_path.exists():
        return pd.read_csv(csv_path, low_memory=False)
    else:
        raise FileNotFoundError(
            'No se encontró panel procesado. '
            'Ejecute primero el notebook 01_construccion_panel.ipynb'
        )
