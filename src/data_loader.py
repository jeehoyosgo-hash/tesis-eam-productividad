"""
data_loader.py
==============
Carga de microdatos de la EAM (Encuesta Anual Manufacturera) por año.

Maneja las diferencias de formato entre archivos:
    - 2018, 2019: CSV con separador ';' y 390 columnas
    - 2020, 2021: CSV con separador ',' y 386 columnas
    - 2022:       Excel con 386 columnas

Cada función retorna un DataFrame de pandas con las columnas estandarizadas.
"""

from pathlib import Path
import pandas as pd
import logging

from . import config

logger = logging.getLogger(__name__)


def cargar_microdato_anual(year: int) -> pd.DataFrame:
    """
    Carga el microdato de la EAM para un año específico.

    Parameters
    ----------
    year : int
        Año a cargar (debe estar definido en config.RAW_FILES).

    Returns
    -------
    pd.DataFrame
        DataFrame con todas las columnas del archivo y nombres de columnas
        normalizados (sin BOM, sin espacios extras).

    Raises
    ------
    KeyError      Si el año no está definido en config.RAW_FILES
    FileNotFoundError Si el archivo no existe en data/raw/
    """
    if year not in config.RAW_FILES:
        raise KeyError(f'Año {year} no está definido en config.RAW_FILES')

    file_info = config.RAW_FILES[year]
    path = file_info['path']

    if not path.exists():
        raise FileNotFoundError(
            f'No se encontró el archivo {path}. '
            f'Verifique que el archivo está en data/raw/'
        )

    logger.info(f'Cargando microdato {year} desde {path.name}...')

    if file_info['engine'] == 'csv':
        df = pd.read_csv(
            path,
            sep=file_info['sep'],
            encoding='utf-8',
            low_memory=False
        )
    elif file_info['engine'] == 'xlsx':
        df = pd.read_excel(path, engine='openpyxl')
    else:
        raise ValueError(f'Engine no soportado: {file_info["engine"]}')

    # Limpiar nombres de columnas (remueve BOM y espacios)
    df.columns = [c.replace('\ufeff', '').strip() for c in df.columns]

    logger.info(f'  {year}: {len(df):,} establecimientos × {len(df.columns)} columnas')

    return df


def cargar_todos_los_anos() -> dict:
    """
    Carga los microdatos de todos los años configurados.

    Returns
    -------
    dict
        Diccionario {año: DataFrame} con todos los años de la EAM.
    """
    dfs = {}
    for year in config.RAW_FILES.keys():
        dfs[year] = cargar_microdato_anual(year)
    return dfs


def cargar_ipp() -> pd.Series:
    """
    Carga el IPP de Industria Manufacturera del Banco de la República
    y calcula el promedio anual base 2018=100.

    Returns
    -------
    pd.Series
        Serie indexada por año con el IPP rebaseado.
    """
    if not config.IPP_FILE.exists():
        raise FileNotFoundError(
            f'No se encontró el archivo {config.IPP_FILE}.'
        )

    logger.info(f'Cargando IPP desde {config.IPP_FILE.name}...')

    ipp_raw = pd.read_excel(config.IPP_FILE, sheet_name='Datos', header=0)
    ipp_raw.columns = ['fecha', 'ipp', 'v_mens', 'v_anual', 'v_corr']
    ipp_raw['fecha'] = pd.to_datetime(ipp_raw['fecha'], dayfirst=True, errors='coerce')
    ipp_raw['ipp'] = pd.to_numeric(
        ipp_raw['ipp'].astype(str).str.replace(',', '.'),
        errors='coerce'
    )
    ipp_raw['año'] = ipp_raw['fecha'].dt.year

    ipp_anual = ipp_raw.groupby('año')['ipp'].mean()

    # Rebasear con base BASE_YEAR = 100
    base = ipp_anual[config.BASE_YEAR]
    ipp_base = ipp_anual / base * 100

    logger.info(f'  IPP rebaseado a {config.BASE_YEAR}=100:')
    for y, v in ipp_base.items():
        logger.info(f'    {int(y)}: {v:.2f}')

    return ipp_base
