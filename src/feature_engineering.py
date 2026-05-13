"""
feature_engineering.py
======================
Creación de variables derivadas a partir del panel de microdatos.

Variables creadas:
    - personal:        Personal ocupado total (mujeres + hombres)
    - aprendices:      Personal aprendiz/pasante total
    - prop_aprendices: Proporción de aprendices sobre personal total
    - division_ciiu:   División CIIU a 2 dígitos (10–33)
    - departamento:    Nombre del departamento (de código a texto)
    - tamano:          Categoría de tamaño según personal (micro/pequeña/mediana/grande)
    - tamano_label:    Etiqueta legible del tamaño
    - exportador:      Dummy 1/0 según si tiene ventas al exterior
    - prop_export:     Proporción de ventas al exterior sobre ventas totales
    - post_pandemia:   Dummy 1/0 según si el año es ≥ 2020
"""

import pandas as pd
import numpy as np
import logging

from . import config

logger = logging.getLogger(__name__)


def crear_personal_total(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crea variables de personal ocupado total y de aprendices.
    """
    df = df.copy()

    # Personal total = mujeres + hombres
    cols_total = ['c4r4c9t', 'c4r4c10t']
    if all(c in df.columns for c in cols_total):
        df['personal'] = df[cols_total].sum(axis=1, min_count=1)
    else:
        df['personal'] = np.nan
        logger.warning('  Variables de personal total no disponibles, "personal" = NaN')

    # Aprendices y pasantes
    cols_apr = ['c4r6tm', 'c4r6th']
    if all(c in df.columns for c in cols_apr):
        df['aprendices'] = df[cols_apr].sum(axis=1, min_count=1)
        df['prop_aprendices'] = np.where(
            df['personal'] > 0, df['aprendices'] / df['personal'], np.nan
        )
    else:
        df['aprendices'] = np.nan
        df['prop_aprendices'] = np.nan

    return df


def crear_division_ciiu(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crea la variable de división CIIU a 2 dígitos a partir del CIIU a 4 dígitos.

    Por ejemplo, 1011 → 10 (Alimentos), 2310 → 23 (Minerales no metálicos).
    """
    df = df.copy()

    if 'ciiu4' in df.columns:
        df['division_ciiu'] = (df['ciiu4'] // 100).astype('Int64')
        df['division_nombre'] = df['division_ciiu'].map(config.DIVISIONES_CIIU)
    else:
        df['division_ciiu'] = np.nan
        df['division_nombre'] = np.nan

    return df


def crear_departamento_nombre(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte el código DANE de departamento a su nombre legible.
    """
    df = df.copy()

    if 'dpto' in df.columns:
        df['departamento'] = df['dpto'].map(config.DEPARTAMENTOS)

    return df


def crear_tamano_empresa(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clasifica los establecimientos por tamaño según el personal ocupado total.

    Bins definidos en config.TAMANO_BINS_PERSONAL:
        ≤10    → Microempresa
        11-50  → Pequeña
        51-200 → Mediana
        >200   → Grande
    """
    df = df.copy()

    if 'personal' in df.columns:
        df['tamano'] = pd.cut(
            df['personal'],
            bins=config.TAMANO_BINS_PERSONAL,
            labels=config.TAMANO_LABELS,
            include_lowest=True,
            right=True,
        )
    else:
        df['tamano'] = np.nan

    return df


def crear_indicadores_exportador(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crea variables relacionadas con orientación exportadora.

        exportador     : 1 si PORCVT > 0
        prop_export    : PORCVT / VALORVEN (proporción de ventas al exterior)
    """
    df = df.copy()

    if 'PORCVT' in df.columns:
        df['exportador'] = (df['PORCVT'].fillna(0) > 0).astype(int)
    else:
        df['exportador'] = 0

    if 'PORCVT' in df.columns and 'VALORVEN' in df.columns:
        df['prop_export'] = np.where(
            df['VALORVEN'] > 0,
            df['PORCVT'].fillna(0) / df['VALORVEN'],
            np.nan
        )
        # Cap a 1 (puede haber inconsistencias por unidades)
        df.loc[df['prop_export'] > 1, 'prop_export'] = np.nan
    else:
        df['prop_export'] = np.nan

    return df


def crear_dummy_pandemia(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crea una variable dummy igual a 1 para los años de pandemia/reactivación
    (2020 en adelante).
    """
    df = df.copy()
    if 'periodo' in df.columns:
        df['post_pandemia'] = (df['periodo'] >= 2020).astype(int)
    return df


def aplicar_todo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica todas las transformaciones de feature engineering en orden.
    """
    df = crear_personal_total(df)
    df = crear_division_ciiu(df)
    df = crear_departamento_nombre(df)
    df = crear_tamano_empresa(df)
    df = crear_indicadores_exportador(df)
    df = crear_dummy_pandemia(df)
    return df
