"""
deflactor.py
============
Deflactación de variables monetarias usando el IPP de Industria Manufacturera
del Banco de la República, base 2018=100.

Convierte valores nominales (pesos corrientes) a valores reales (pesos
constantes del año base) para permitir comparaciones intertemporales.
"""

import pandas as pd
import numpy as np
import logging

from . import config

logger = logging.getLogger(__name__)


def deflactar_panel(df: pd.DataFrame, ipp_base: pd.Series) -> pd.DataFrame:
    """
    Aplica deflactación a las variables monetarias del panel.

    Para cada variable monetaria X, crea una nueva variable X_real:
        X_real = X * 100 / IPP_año

    Donde IPP_año es el IPP rebaseado a config.BASE_YEAR = 100.

    Parameters
    ----------
    df : pd.DataFrame
        Panel con variables monetarias en pesos corrientes y columna 'periodo'.
    ipp_base : pd.Series
        IPP rebaseado a base 2018=100 (output de data_loader.cargar_ipp()).

    Returns
    -------
    pd.DataFrame
        Panel con variables _real adicionales y la columna 'ipp_año'.
    """
    df = df.copy()

    # Asignar el IPP de cada año a cada observación
    df['ipp_año'] = df['periodo'].map(ipp_base)

    if df['ipp_año'].isna().any():
        anos_sin_ipp = df.loc[df['ipp_año'].isna(), 'periodo'].unique()
        logger.warning(f'  Años sin IPP: {anos_sin_ipp.tolist()}')

    # Aplicar deflactación a cada variable monetaria que exista
    variables_deflactadas = []
    for var in config.MONETARY_VARS:
        if var in df.columns:
            df[f'{var}_real'] = df[var] * 100 / df['ipp_año']
            variables_deflactadas.append(var)

    logger.info(
        f'  Variables deflactadas (base {config.BASE_YEAR}=100): '
        f'{len(variables_deflactadas)}'
    )

    return df


def calcular_productividad_laboral(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula la productividad laboral real (variable dependiente principal).

        pl_real = VALAGRI_real / personal

    Unidad: miles de pesos constantes (base 2018) por persona ocupada.
    """
    df = df.copy()

    if 'VALAGRI_real' in df.columns and 'personal' in df.columns:
        df['pl_real'] = np.where(
            df['personal'] > 0,
            df['VALAGRI_real'] / df['personal'],
            np.nan
        )
        df['ln_pl_real'] = np.where(
            df['pl_real'] > 0,
            np.log(df['pl_real']),
            np.nan
        )
        logger.info(f'  Productividad laboral calculada: pl_real, ln_pl_real')
    else:
        df['pl_real'] = np.nan
        df['ln_pl_real'] = np.nan
        logger.warning('  No se pudo calcular pl_real (faltan VALAGRI_real o personal)')

    return df


def calcular_intensidad_capital(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula la intensidad de capital (capital por trabajador).

        kf_per_l = c7r10c6_real / personal
    """
    df = df.copy()

    if 'c7r10c6_real' in df.columns and 'personal' in df.columns:
        df['kf_per_l'] = np.where(
            df['personal'] > 0,
            df['c7r10c6_real'] / df['personal'],
            np.nan
        )
        df['ln_kf_per_l'] = np.where(
            df['kf_per_l'] > 0,
            np.log(df['kf_per_l']),
            np.nan
        )

    return df
