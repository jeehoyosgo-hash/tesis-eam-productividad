"""
config.py
=========
Rutas, constantes y parámetros del proyecto EAM 2018–2022.

Centraliza toda la configuración para facilitar reproducibilidad y mantenimiento.
"""

from pathlib import Path

# ──────────────────────────────────────────────────────────────────────────
# RUTAS DEL PROYECTO
# ──────────────────────────────────────────────────────────────────────────
# La raíz se calcula automáticamente desde la ubicación de este archivo.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR        = PROJECT_ROOT / 'data'
DATA_RAW        = DATA_DIR / 'raw'
DATA_INTERIM    = DATA_DIR / 'interim'
DATA_PROCESSED  = DATA_DIR / 'processed'

OUTPUTS_DIR     = PROJECT_ROOT / 'outputs'
FIGURES_DIR     = OUTPUTS_DIR / 'figures'
TABLES_DIR      = OUTPUTS_DIR / 'tables'

# ──────────────────────────────────────────────────────────────────────────
# ARCHIVOS DE ENTRADA (microdatos EAM por año + IPP)
# ──────────────────────────────────────────────────────────────────────────
RAW_FILES = {
    2018: {'path': DATA_RAW / 'EAM_2018.csv',              'sep': ';', 'engine': 'csv'},
    2019: {'path': DATA_RAW / 'EAM_2019.csv',              'sep': ';', 'engine': 'csv'},
    2020: {'path': DATA_RAW / 'EAM_2020.csv',              'sep': ',', 'engine': 'csv'},
    2021: {'path': DATA_RAW / 'EAM_ANONIMIZADA_2021.csv',  'sep': ',', 'engine': 'csv'},
    2022: {'path': DATA_RAW / 'EAM_ANONIMIZADA_2022.xlsx', 'sep': None, 'engine': 'xlsx'},
}

IPP_FILE = DATA_RAW / 'IPP_2018_2022.xlsx'

# ──────────────────────────────────────────────────────────────────────────
# AÑO BASE PARA DEFLACTACIÓN
# ──────────────────────────────────────────────────────────────────────────
BASE_YEAR = 2018

# ──────────────────────────────────────────────────────────────────────────
# VARIABLES A RETENER DEL PANEL
# ──────────────────────────────────────────────────────────────────────────
# Identificadores
ID_VARS = ['nordemp', 'nordest', 'periodo']

# Variables geográficas y de actividad
GEO_VARS = ['dpto', 'ciiu4']

# Variables económicas en pesos corrientes (se deflactarán)
MONETARY_VARS = [
    'VALAGRI',     # Valor agregado
    'VALORVEN',    # Ventas totales
    'PORCVT',      # Valor ventas al exterior
    'VALORCOM',    # Compras totales
    'VALORCX',     # Compras al exterior
    'c7r10c1',     # Activos fijos - valor inicial
    'c7r10c2',     # Activos fijos - inversión total
    'c7r10c6',     # Activos fijos - valor en libros 31 dic
    'c3r10c3',     # Total gastos en personal
]

# Variables de personal ocupado (totales por género)
PERSONAL_VARS = [
    'c4r4c9t',     # Total personal ocupado mujeres
    'c4r4c10t',    # Total personal ocupado hombres
    # Aprendices y pasantes (sub-categoría útil para análisis posteriores)
    'c4r6tm', 'c4r6th',
]

# Total de variables a cargar inicialmente
COLUMNAS_PANEL = ID_VARS + GEO_VARS + MONETARY_VARS + PERSONAL_VARS

# ──────────────────────────────────────────────────────────────────────────
# DEFINICIÓN DE TAMAÑO DE EMPRESA (Decreto 957 de 2019)
# ──────────────────────────────────────────────────────────────────────────
# Clasificación por personal ocupado total (útil cuando no hay datos de ventas).
TAMANO_LABELS = ['Microempresa', 'Pequeña', 'Mediana', 'Grande']
TAMANO_BINS_PERSONAL = [0, 10, 50, 200, float('inf')]

# ──────────────────────────────────────────────────────────────────────────
# DIVISIONES CIIU REV. 4 (sección C - Industrias manufactureras)
# ──────────────────────────────────────────────────────────────────────────
DIVISIONES_CIIU = {
    10: 'Alimentos',
    11: 'Bebidas',
    12: 'Tabaco',
    13: 'Textiles',
    14: 'Prendas de vestir',
    15: 'Cuero y calzado',
    16: 'Madera',
    17: 'Papel',
    18: 'Impresión',
    19: 'Coque y petróleo refinado',
    20: 'Sustancias químicas',
    21: 'Farmacéuticos',
    22: 'Caucho y plástico',
    23: 'Minerales no metálicos',
    24: 'Metalurgia básica',
    25: 'Productos metálicos',
    26: 'Electrónica',
    27: 'Equipo eléctrico',
    28: 'Maquinaria y equipo',
    29: 'Vehículos automotores',
    30: 'Otro equipo de transporte',
    31: 'Muebles',
    32: 'Otras industrias manufactureras',
    33: 'Reparación e instalación',
}

# ──────────────────────────────────────────────────────────────────────────
# DEPARTAMENTOS DE COLOMBIA (códigos DANE)
# ──────────────────────────────────────────────────────────────────────────
DEPARTAMENTOS = {
    5:'Antioquia',     8:'Atlántico',     11:'Bogotá D.C.',  13:'Bolívar',
    15:'Boyacá',       17:'Caldas',       18:'Caquetá',      19:'Cauca',
    20:'Cesar',        23:'Córdoba',      25:'Cundinamarca', 27:'Chocó',
    41:'Huila',        44:'La Guajira',   47:'Magdalena',    50:'Meta',
    52:'Nariño',       54:'Norte de Santander', 63:'Quindío', 66:'Risaralda',
    68:'Santander',    70:'Sucre',        73:'Tolima',       76:'Valle del Cauca',
    81:'Arauca',       85:'Casanare',     86:'Putumayo',     88:'San Andrés',
    91:'Amazonas',     94:'Guainía',      95:'Guaviare',     97:'Vaupés',
    99:'Vichada',
}

# ──────────────────────────────────────────────────────────────────────────
# PARÁMETROS DE ANÁLISIS
# ──────────────────────────────────────────────────────────────────────────
# Año de quiebre para análisis pre/post pandemia
PRE_PANDEMIA_YEARS = [2018, 2019]
POST_PANDEMIA_YEARS = [2020, 2021, 2022]
SEED = 42  # Semilla para reproducibilidad
