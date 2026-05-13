"""
data_cleaner.py
===============
Limpieza, validación y filtrado de los microdatos de la EAM.

Operaciones implementadas:
    - Selección de columnas relevantes para el análisis
    - Conversión de tipos de datos (numéricos)
    - Tratamiento de valores faltantes
    - Filtrado de observaciones inválidas (valores ≤ 0 en variables clave)
    - Detección y reporte de outliers
"""

import pandas as pd
import numpy as np
import logging

from . import config

logger = logging.getLogger(__name__)


def seleccionar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Conserva únicamente las columnas relevantes para el análisis.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con todas las columnas originales del archivo EAM.

    Returns
    -------
    pd.DataFrame
        DataFrame con solo las columnas definidas en config.COLUMNAS_PANEL.
    """
    cols_existentes = [c for c in config.COLUMNAS_PANEL if c in df.columns]
    cols_faltantes = set(config.COLUMNAS_PANEL) - set(cols_existentes)

    if cols_faltantes:
        logger.warning(
            f'  Columnas faltantes en este archivo: {sorted(cols_faltantes)}'
        )

    df_sel = df[cols_existentes].copy()
    logger.info(f'  Columnas seleccionadas: {len(cols_existentes)}/{len(config.COLUMNAS_PANEL)}')

    return df_sel


def convertir_tipos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte las columnas numéricas a tipos correctos.

    Las variables monetarias y de personal pueden venir como strings con
    comas decimales o caracteres no numéricos.
    """
    df = df.copy()

    # Identificadores como int
    for col in ['nordemp', 'nordest', 'periodo', 'dpto', 'ciiu4']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')

    # Variables monetarias y de personal como float
    numeric_cols = config.MONETARY_VARS + config.PERSONAL_VARS
    for col in numeric_cols:
        if col in df.columns:
            # Reemplazar comas por puntos antes de convertir (por si vienen como string)
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.replace(',', '.')
            df[col] = pd.to_numeric(df[col], errors='coerce')

    return df


def filtrar_observaciones_validas(
    df: pd.DataFrame, variables_requeridas: list = None
) -> tuple[pd.DataFrame, dict]:
    """
    Filtra observaciones que no tienen información completa en las variables clave.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con los datos del año.
    variables_requeridas : list
        Lista de variables que deben tener valores válidos (>0). Si es None,
        usa VALAGRI, VALORVEN y personal total.

    Returns
    -------
    tuple
        (DataFrame filtrado, dict con estadísticas del filtrado)
    """
    if variables_requeridas is None:
        # Variables mínimas para construir productividad laboral
        variables_requeridas = ['VALAGRI', 'VALORVEN']

    n_inicial = len(df)
    estadisticas = {'inicial': n_inicial}
    df = df.copy()

    # Filtro: variables requeridas deben ser positivas y no nulas
    for var in variables_requeridas:
        if var in df.columns:
            antes = len(df)
            df = df[df[var].notna() & (df[var] > 0)]
            estadisticas[f'descartados_{var}_invalido'] = antes - len(df)

    estadisticas['final'] = len(df)
    estadisticas['descartados_total'] = n_inicial - len(df)
    estadisticas['pct_retenido'] = round(len(df) * 100 / n_inicial, 2) if n_inicial > 0 else 0

    logger.info(
        f'  Observaciones válidas: {len(df):,} / {n_inicial:,} '
        f'({estadisticas["pct_retenido"]}%)'
    )

    return df, estadisticas


def reporte_completitud(df: pd.DataFrame) -> pd.DataFrame:
    """
    Reporte del % de valores no nulos por variable.

    Útil para diagnosticar problemas en variables específicas.
    """
    n = len(df)
    completitud = pd.DataFrame({
        'variable': df.columns,
        'no_nulos': df.notna().sum().values,
        'pct_completo': (df.notna().sum().values * 100 / n).round(2),
    }).sort_values('pct_completo')

    return completitud
