# ============================================================
# Notebook 04 — Generación del documento Word entregable
# Proyecto EAM 2018–2022
# Universidad de La Salle — Maestría en Analítica e Inteligencia de Negocios
# ============================================================
# Ejecutar DESPUÉS de correr los notebooks 01, 02 y 03
# (las figuras deben existir en outputs/figures/)
#
# Instalación previa (solo una vez):
#   pip install python-docx
# ============================================================

import sys
from pathlib import Path
sys.path.insert(0, str(Path('..').resolve()))

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ── Rutas ──────────────────────────────────────────────────
FIG_DIR = Path(__file__).parent.parent / 'outputs' / 'figures'
OUT_DIR = Path(__file__).parent.parent / 'outputs'
OUT_DIR.mkdir(parents=True, exist_ok=True)
DOCX_PATH = OUT_DIR / 'Avance_OE1_OE2_EAM_2018_2022.docx'

# ── Verificar figuras disponibles ──────────────────────────
figs_requeridas = [f'fig0{i}' for i in range(1, 10)]
for f in figs_requeridas:
    matches = list(FIG_DIR.glob(f'{f}_*.png'))
    status = '✅' if matches else '❌ FALTA'
    print(f'  {f}: {status}')


# ============================================================
# UTILIDADES DE FORMATO
# ============================================================

def set_font(run, name='Times New Roman', size=12, bold=False,
             italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(doc, text, level=1, space_before=18, space_after=6):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(space_before)
    fmt.space_after  = Pt(space_after)
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_body(doc, text, space_after=6, justify=True, indent=False):
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.space_after  = Pt(space_after)
    fmt.space_before = Pt(0)
    fmt.line_spacing = Pt(24)   # interlineado doble
    if indent:
        fmt.first_line_indent = Cm(1.25)
    run = p.add_run(text)
    set_font(run)
    return p

def add_figure(doc, fig_glob, caption, width=15):
    """Inserta la primera figura que coincida con el patrón glob."""
    matches = sorted(FIG_DIR.glob(fig_glob))
    if not matches:
        p = doc.add_paragraph(f'[FIGURA NO ENCONTRADA: {fig_glob}]')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    run = p_img.add_run()
    run.add_picture(str(matches[0]), width=Cm(width))
    # Pie de figura
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(12)
    run_cap = p_cap.add_run(caption)
    set_font(run_cap, size=10, italic=True)

def add_table_placeholder(doc, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(caption)
    set_font(run, size=10, italic=True)
    p.paragraph_format.space_after = Pt(12)

def shade_row(row, hex_color='D9E1F2'):
    """Aplica color de fondo a una fila de tabla."""
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), hex_color)
        tcPr.append(shd)

def add_table_resumen(doc):
    """Tabla 1 — Resumen del panel EAM 2018–2022."""
    headers = ['Año', 'Establecimientos', 'Exportadores', '% Exportadores', 'PL mediana\n(miles $)']
    data = [
        ['2018', '7,741', '2,481', '32.1%', '43,963'],
        ['2019', '7,464', '2,386', '32.0%', '45,566'],
        ['2020', '7,159', '2,284', '31.9%', '42,619'],
        ['2021', '6,976', '2,207', '31.6%', '48,960'],
        ['2022', '6,626', '2,183', '32.9%', '50,639'],
        ['Total', '35,966', '11,541', '32.1%', '46,149'],
    ]
    # Título de tabla
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_title.add_run('Tabla 1. Resumen del panel EAM 2018–2022')
    set_font(r, size=10, bold=True)
    p_title.paragraph_format.space_after = Pt(4)

    tbl = doc.add_table(rows=1+len(data), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = 'Table Grid'

    # Encabezado
    hdr = tbl.rows[0]
    shade_row(hdr, 'D9E1F2')
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = h
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            set_font(run, size=10, bold=True)

    # Datos
    for r_idx, row_data in enumerate(data):
        row = tbl.rows[r_idx+1]
        if row_data[0] == 'Total':
            shade_row(row, 'F2F2F2')
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = val
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in cell.paragraphs[0].runs:
                bold = (row_data[0] == 'Total')
                set_font(run, size=10, bold=bold)

    p_note = doc.add_paragraph()
    r_note = p_note.add_run('Nota: Valores de productividad laboral (PL) en miles de pesos constantes (base 2018=100). '
                            'Fuente: elaboración propia con microdatos EAM-DANE 2018–2022.')
    set_font(r_note, size=9, italic=True)
    p_note.paragraph_format.space_after = Pt(12)


def add_table_clusters(doc):
    """Tabla 2 — Perfiles de los clusters K-Means."""
    headers = ['Perfil', 'N', '% panel', 'PL mediana\n(miles $)', 'Personal\nmediano', '% Exp.', 'Capital/trab.\nmediano']
    data = [
        ['Alta productividad y exportadores', '7,837', '22%', '134,342', '151', '62%', '168,251'],
        ['Productividad media-alta',           '2,466', '7%',  '75,066',  '110', '100%','73,743'],
        ['Productividad media-baja',           '17,349','48%', '44,313',  '32',  '21%', '49,487'],
        ['Microempresa baja productividad',    '8,311', '23%', '17,694',  '14',  '7%',  '11,939'],
    ]
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_title.add_run('Tabla 2. Caracterización de los clusters K-Means (k=4)')
    set_font(r, size=10, bold=True)
    p_title.paragraph_format.space_after = Pt(4)

    tbl = doc.add_table(rows=1+len(data), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = 'Table Grid'

    hdr = tbl.rows[0]
    shade_row(hdr, 'D9E1F2')
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = h
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            set_font(run, size=9, bold=True)

    colors = ['1F4E79', '70AD47', 'ED7D31', '7F7F7F']
    for r_idx, row_data in enumerate(data):
        row = tbl.rows[r_idx+1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = val
            align = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            cell.paragraphs[0].alignment = align
            for run in cell.paragraphs[0].runs:
                set_font(run, size=9)

    p_note = doc.add_paragraph()
    r_note = p_note.add_run('Nota: PL = productividad laboral real. Capital/trab. = capital fijo real por trabajador. '
                            'Todos los valores monetarios en miles de pesos constantes (base 2018=100). '
                            'Fuente: elaboración propia.')
    set_font(r_note, size=9, italic=True)
    p_note.paragraph_format.space_after = Pt(12)


# ============================================================
# CONSTRUCCIÓN DEL DOCUMENTO
# ============================================================

doc = Document()

# ── Márgenes ───────────────────────────────────────────────
section = doc.sections[0]
section.top_margin    = Cm(3)
section.bottom_margin = Cm(3)
section.left_margin   = Cm(3)
section.right_margin  = Cm(3)

# ============================================================
# PORTADA
# ============================================================
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('UNIVERSIDAD DE LA SALLE')
set_font(r, size=14, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Maestría en Analítica e Inteligencia de Negocios')
set_font(r, size=12, italic=True)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('AVANCE DE INVESTIGACIÓN')
set_font(r, size=14, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Construcción de la base de datos y resultados de los Objetivos Específicos 1 y 2')
set_font(r, size=12, italic=True)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Efecto de la orientación exportadora sobre la productividad laboral\n'
              'en los establecimientos del sector manufacturero colombiano, 2018–2022')
set_font(r, size=13, bold=True)

doc.add_paragraph()
doc.add_paragraph()

for label, value in [
    ('Presentado por:', 'Diego Samir Hoyos Gómez\nLaura Viviana Chávez Piraján'),
    ('Tutor:', 'Marco Antonio Aguilera-Prado, DBA'),
    ('Institución:', 'Universidad de La Salle\nFacultad de Ciencias Económicas y Sociales'),
    ('Fecha:', 'Bogotá, D.C., mayo de 2026'),
]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(f'{label} ')
    set_font(r1, size=12, bold=True)
    r2 = p.add_run(value)
    set_font(r2, size=12)

doc.add_page_break()


# ============================================================
# 1. PRESENTACIÓN DEL AVANCE
# ============================================================
add_heading(doc, '1. Presentación del avance', level=1)

add_body(doc,
    'El presente documento sintetiza el avance del proyecto investigativo '
    '"Efecto de la orientación exportadora sobre la productividad laboral en los '
    'establecimientos del sector manufacturero colombiano, 2018–2022", en respuesta '
    'a los dos puntos solicitados por el tutor: (1) la construcción de la base de datos '
    'analítica a partir de los microdatos públicos de la Encuesta Anual Manufacturera '
    '(EAM) del DANE, y (2) los resultados preliminares de los Objetivos Específicos 1 y 2.',
    indent=True)

add_body(doc,
    'El estudio integra técnicas de estadística descriptiva, reducción dimensional mediante '
    'Análisis de Componentes Principales (PCA) y agrupamiento no supervisado (K-Means), '
    'con el propósito de caracterizar la heterogeneidad estructural del sector manufacturero '
    'colombiano y establecer los fundamentos empíricos para la estimación econométrica del '
    'Objetivo Específico 3.',
    indent=True)


# ============================================================
# 2. CONSTRUCCIÓN DE LA BASE DE DATOS
# ============================================================
add_heading(doc, '2. Construcción de la base de datos de trabajo', level=1)

add_heading(doc, '2.1 Fuentes de información', level=2)
add_body(doc,
    'La base de datos analítica se construyó a partir de dos fuentes públicas oficiales: '
    '(i) los microdatos de la EAM 2018–2022 descargados del portal de microdatos del DANE '
    '(microdatos.dane.gov.co), con información a nivel de establecimiento individual sobre '
    'personal ocupado, valor agregado, ventas totales, ventas al exterior, activos fijos y '
    'costos; y (ii) el Índice de Precios al Productor (IPP) de Industria Manufacturera del '
    'Banco de la República, utilizado para deflactar las variables monetarias a pesos '
    'constantes con base 2018=100.',
    indent=True)

add_heading(doc, '2.2 Pipeline de procesamiento', level=2)
add_body(doc,
    'El procesamiento se implementó en Python 3.10 mediante un proyecto modular con '
    'arquitectura Cookiecutter Data Science. El pipeline ejecutó las siguientes etapas: '
    '(1) carga de los cinco archivos anuales en formatos CSV (2018–2021) y Excel (2022); '
    '(2) selección de las 18 variables relevantes de las 386–390 disponibles; '
    '(3) validación y limpieza con retención del 99.7%–99.9% de observaciones por año; '
    '(4) consolidación del panel mediante concatenación longitudinal; '
    '(5) ingeniería de variables —personal ocupado total, división CIIU a 2 dígitos, '
    'tamaño de empresa según Decreto 957 de 2019, indicador de exportador, proporción '
    'exportada y dummy de pandemia—; '
    '(6) deflactación de nueve variables monetarias con el IPP anual; y '
    '(7) cálculo de la productividad laboral real (valor agregado real / personal ocupado) '
    'e intensidad de capital fijo (capital fijo real / personal ocupado).',
    indent=True)

add_heading(doc, '2.3 Características del panel resultante', level=2)
add_body(doc,
    'El panel consolidado quedó conformado por 35,966 observaciones de establecimiento × año, '
    'correspondientes a 7,996 establecimientos manufactureros únicos distribuidos en '
    '23 departamentos y 21 divisiones CIIU Rev. 4. La Tabla 1 presenta el resumen '
    'del panel por año.',
    indent=True)

add_table_resumen(doc)

add_body(doc,
    'La proporción de establecimientos exportadores se mantuvo notablemente estable durante '
    'el período, oscilando entre el 31.6% (2021) y el 32.9% (2022), lo que sugiere que '
    'la orientación exportadora constituye una característica estructural del establecimiento '
    'y no una decisión coyuntural. Esta estabilidad es, en sí misma, un hallazgo relevante '
    'para la identificación del efecto causal en el OE3.',
    indent=True)


# ============================================================
# 3. RESULTADOS OE1
# ============================================================
add_heading(doc, '3. Resultados del Objetivo Específico 1', level=1)
add_heading(doc,
    'Caracterización de la productividad laboral y la orientación exportadora '
    'por tamaño, subsector y departamento',
    level=2)

add_heading(doc, '3.1 Composición del panel', level=2)
add_body(doc,
    'La Figura 1 presenta la composición del panel en dos dimensiones. El panel A evidencia '
    'que las empresas pequeñas (11–50 trabajadores) constituyen el grupo más numeroso, '
    'seguidas de las medianas (51–200), las microempresas (≤10) y las grandes (>200). '
    'Se observa una reducción gradual del número de establecimientos a lo largo del período, '
    'consistente con la contracción del universo de la encuesta. El panel B confirma la '
    'notable estabilidad del porcentaje de exportadores en torno al 32% durante los cinco años.',
    indent=True)

add_figure(doc, 'fig01_*.png',
    'Figura 1. Composición del panel EAM 2018–2022 por tamaño y orientación exportadora.',
    width=15)

add_heading(doc, '3.2 Productividad laboral por tamaño y orientación exportadora', level=2)
add_body(doc,
    'La Figura 2 constituye el hallazgo central del OE1. Los exportadores presentan una '
    'productividad laboral mediana sistemáticamente superior a los no exportadores en todos '
    'los estratos de tamaño, con brechas que oscilan entre el 16% y el 47%:',
    indent=True)

bullets = [
    'Microempresas: mediana exportador $36,670 vs. $31,720 no exportador (×1.16).',
    'Empresas pequeñas: $48,773 vs. $34,666 (×1.41).',
    'Empresas medianas: $73,130 vs. $49,883 (×1.47) — la brecha relativa más amplia.',
    'Empresas grandes: $109,755 vs. $78,151 (×1.40).',
]
for b in bullets:
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(b)
    set_font(run, size=12)
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(3)

add_body(doc,
    'Estos resultados son coherentes con la teoría del learning by exporting y con la '
    'evidencia empírica disponible para Colombia: las empresas que compiten en mercados '
    'internacionales operan con mayor eficiencia, tanto por un efecto de selección '
    '—las más productivas son las que logran exportar— como por un efecto de aprendizaje '
    '—la exposición a estándares internacionales genera mejoras de productividad—. '
    'El hecho de que la brecha sea mayor en empresas medianas que en grandes sugiere que '
    'las medianas exportadoras realizan un esfuerzo de mejora particularmente intenso para '
    'sostenerse en los mercados externos.',
    indent=True)

add_figure(doc, 'fig02_*.png',
    'Figura 2. Productividad laboral por tamaño y orientación exportadora, 2018–2022.',
    width=15)

add_heading(doc, '3.3 Evolución temporal y efecto de la pandemia', level=2)
add_body(doc,
    'La Figura 3 traza la evolución anual de la productividad laboral mediana '
    'desagregada por condición exportadora. Dos patrones emergen con claridad:',
    indent=True)

bullets2 = [
    'Resiliencia diferencial en 2020: mientras los no exportadores registraron '
    'una caída del 10.2% (de $38,060 a $34,168), los exportadores apenas descendieron '
    'un 2.1% (de $71,426 a $69,926), evidenciando una mayor capacidad de absorción '
    'del choque pandémico.',
    'Ampliación estructural de la brecha: la razón de productividad exportador / no '
    'exportador pasó de ×1.83 en 2018 a ×1.97 en 2022, indicando que la pandemia '
    'operó como un mecanismo de selección que profundizó la dualidad del sector.',
    'Recuperación post-pandemia: al cierre de 2022 los exportadores alcanzaron su '
    'máximo del período ($81,366), mientras los no exportadores apenas superaron el '
    'nivel prepandémico ($41,280).',
]
for b in bullets2:
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(b)
    set_font(run, size=12)
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(3)

add_figure(doc, 'fig03_*.png',
    'Figura 3. Evolución de la productividad laboral mediana 2018–2022. '
    'Brecha entre exportadores y no exportadores.',
    width=14)

add_heading(doc, '3.4 Distribución geográfica', level=2)
add_body(doc,
    'La Figura 4 presenta la dimensión territorial del sector. Bogotá D.C. concentra '
    'el mayor número de establecimientos manufactureros (11,828 observaciones), seguido '
    'por Antioquia (7,811) y Valle del Cauca (4,616). En cuanto a la orientación '
    'exportadora, Cauca (53.3%) y Bolívar (52.0%) lideran el porcentaje de exportadores '
    'entre los departamentos con al menos 200 establecimientos, reflejando la presencia '
    'de zonas industriales con alta integración a cadenas globales de valor.',
    indent=True)

add_figure(doc, 'fig04_*.png',
    'Figura 4. Distribución geográfica del sector manufacturero colombiano, 2018–2022.',
    width=15)

add_heading(doc, '3.5 Heterogeneidad por subsector CIIU', level=2)
add_body(doc,
    'La Figura 5 cruza para los 15 subsectores más representativos el porcentaje de '
    'exportadores y la mediana de productividad laboral, con el tamaño de la burbuja '
    'proporcional al número de establecimientos. Se identifica una correlación positiva '
    'entre orientación exportadora y productividad a nivel de subsector: '
    'Sustancias químicas y Farmacéuticos se ubican en el cuadrante de alta productividad '
    'y alta exportación, mientras Prendas de vestir y Cuero y calzado se sitúan en el '
    'cuadrante de baja productividad y baja exportación, coherente con sus perfiles de '
    'sofisticación tecnológica e integración internacional.',
    indent=True)

add_figure(doc, 'fig05_*.png',
    'Figura 5. Subsectores manufactureros por porcentaje de exportadores y productividad laboral. '
    'Top 15 subsectores CIIU por número de establecimientos, 2018–2022.',
    width=15)


# ============================================================
# 4. RESULTADOS OE2
# ============================================================
add_heading(doc, '4. Resultados del Objetivo Específico 2', level=1)
add_heading(doc,
    'Identificación de patrones diferenciados mediante PCA y clustering K-Means',
    level=2)

add_heading(doc, '4.1 Variables y reducción dimensional', level=2)
add_body(doc,
    'Se construyó una matriz de cuatro variables estandarizadas (Z-score) para cada '
    'establecimiento-año: el logaritmo de la productividad laboral real (eficiencia), '
    'el logaritmo del personal ocupado (escala), el logaritmo del capital fijo por '
    'trabajador (intensidad de capital) y la proporción exportada (orientación de mercado). '
    'Estas variables capturan las cuatro dimensiones esenciales del perfil productivo '
    'de un establecimiento manufacturero.',
    indent=True)

add_body(doc,
    'El Análisis de Componentes Principales (Figura 6) reveló que los dos primeros '
    'componentes explican conjuntamente el 67.7% de la varianza total. El PC1 (44.8%) '
    'carga positivamente en productividad laboral (0.77), personal ocupado (0.70) y '
    'capital por trabajador (0.65), capturando la dimensión de escala-eficiencia. '
    'El PC2 (23.0%) carga fuertemente en proporción exportada (0.78) y negativamente '
    'en personal ocupado (−0.22), representando la dimensión de orientación exportadora '
    'independiente del tamaño.',
    indent=True)

add_figure(doc, 'fig06_*.png',
    'Figura 6. Análisis de Componentes Principales (PCA). '
    'Varianza explicada y cargas factoriales.',
    width=15)

add_heading(doc, '4.2 Selección del número óptimo de clusters', level=2)
add_body(doc,
    'Se aplicaron el método del codo y el coeficiente de silueta sobre una muestra '
    'aleatoria de 8,000 observaciones (Figura 7). El coeficiente de silueta alcanza '
    'su máximo en k=2 (0.437), pero este valor genera grupos internamente heterogéneos '
    'que dificultan la interpretación económica. El método del codo identifica un quiebre '
    'alrededor de k=4. Se seleccionó k=4 por ofrecer el mejor balance entre cohesión '
    'estadística e interpretabilidad económica, permitiendo distinguir cuatro perfiles '
    'de productividad con significado sectorial claro.',
    indent=True)

add_figure(doc, 'fig07_*.png',
    'Figura 7. Selección del número óptimo de clusters: método del codo y coeficiente de silueta.',
    width=14)

add_heading(doc, '4.3 Caracterización de los clusters identificados', level=2)
add_body(doc,
    'La Figura 8 visualiza los cuatro clusters en el espacio de los componentes principales '
    'y los caracteriza mediante sus variables originales. La Tabla 2 sintetiza los '
    'indicadores clave de cada perfil.',
    indent=True)

add_figure(doc, 'fig08_*.png',
    'Figura 8. Clustering K-Means (k=4). Perfiles de productividad en el espacio PCA '
    'y caracterización por variables originales.',
    width=15)

add_table_clusters(doc)

add_body(doc,
    'Los cuatro perfiles identificados tienen la siguiente interpretación económica:',
    indent=True)

perfiles = [
    ('Alta productividad y exportadores (22% del panel, n=7,837)',
     'Núcleo competitivo del sector manufacturero colombiano. Establecimientos grandes '
     'y medianos con productividad mediana de $134,342 (miles), tasa de exportación '
     'del 62% y alta intensidad de capital ($168,251). Concentra la mayor parte del '
     'valor agregado y la actividad exportadora del sector.'),
    ('Productividad media-alta (7%, n=2,466)',
     'Exportadores especializados: el 100% de sus establecimientos exporta, con '
     'productividad mediana de $75,066 y capital moderado. Grupo pequeño pero '
     'estratégico para el estudio del aprendizaje exportador.'),
    ('Productividad media-baja (48%, n=17,349)',
     'El grupo más numeroso, compuesto por empresas pequeñas y medianas con '
     'productividad de $44,313 y baja orientación exportadora (21%). Constituye '
     'el "núcleo medio" del tejido manufacturero y representa el segmento con '
     'mayor potencial de impacto de políticas de promoción exportadora.'),
    ('Microempresa baja productividad (23%, n=8,311)',
     'Microempresas con personal mediano de 14 trabajadores, productividad de $17,694 '
     'y solo 7% de exportadores. Representan un desafío estructural que requiere '
     'intervenciones diferenciadas, más allá de la promoción de exportaciones.'),
]
for titulo, desc in perfiles:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(24)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f'{titulo}. ')
    set_font(r1, bold=True)
    r2 = p.add_run(desc)
    set_font(r2)

add_figure(doc, 'fig09_*.png',
    'Figura 9. Caracterización de los clusters por tamaño de empresa y orientación exportadora.',
    width=14)

add_body(doc,
    'La coherencia entre los clusters identificados y las características económicas '
    'observables —el cluster de alta productividad dominado por empresas grandes y '
    'medianas, el cluster de microempresas concentrado en establecimientos de menos '
    'de 25 trabajadores— valida que los algoritmos no supervisados están capturando '
    'patrones reales del sector y no artefactos estadísticos.',
    indent=True)


# ============================================================
# 5. SÍNTESIS Y PRÓXIMOS PASOS
# ============================================================
add_heading(doc, '5. Síntesis y próximos pasos', level=1)

add_heading(doc, '5.1 Hallazgos principales del avance', level=2)
add_body(doc,
    'Los resultados de los Objetivos Específicos 1 y 2 entregan tres hallazgos '
    'principales que sustentan la pertinencia y robustez del análisis:',
    indent=True)

hallazgos = [
    'Existe una brecha sistemática y persistente de productividad entre exportadores '
    'y no exportadores, observable en los cuatro tamaños de empresa, con magnitudes '
    'entre el 16% y el 47%. La brecha es más pronunciada en empresas medianas, lo que '
    'abre interrogantes sobre los mecanismos específicos que la generan.',
    'Los exportadores mostraron mayor resiliencia ante el choque pandémico de 2020 y '
    'aceleraron su recuperación posterior. La razón de productividad exportador / no '
    'exportador se amplió de ×1.83 en 2018 a ×1.97 en 2022, sugiriendo que la pandemia '
    'profundizó la dualidad estructural del sector.',
    'El sector manufacturero colombiano se compone de cuatro perfiles de productividad '
    'claramente diferenciados. El cluster de alta productividad (22% del panel) concentra '
    'el núcleo exportador, mientras el cluster medio (48%) representa el mayor potencial '
    'para políticas de promoción exportadora. Las microempresas (23%) constituyen un '
    'desafío estructural que demanda intervenciones diferenciadas.',
]
for h in hallazgos:
    p = doc.add_paragraph(style='List Number')
    run = p.add_run(h)
    set_font(run)
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(24)

add_heading(doc, '5.2 Próximos pasos hacia el OE3', level=2)
add_body(doc,
    'Con la base de datos consolidada y los patrones descriptivos caracterizados, '
    'el siguiente paso es la estimación econométrica del Objetivo Específico 3: '
    'cuantificar mediante regresión de panel con efectos fijos el efecto causal de '
    'la orientación exportadora sobre la productividad laboral, controlando por las '
    'características estructurales del establecimiento —tamaño, intensidad de capital, '
    'subsector y departamento—. Esta estimación permitirá descomponer el efecto observado '
    'entre selección (las empresas más productivas exportan) y aprendizaje '
    '(exportar genera mejoras de productividad), proveyendo la evidencia explicativa '
    'que el alcance diagnóstico de la maestría requiere.',
    indent=True)

add_body(doc,
    'Quedamos atentos a los comentarios y orientaciones del tutor para refinar '
    'el análisis antes de la presentación del OE3.',
    indent=True)


# ============================================================
# REFERENCIAS
# ============================================================
add_heading(doc, 'Referencias', level=1)

refs = [
    'DANE. (2018–2022). Encuesta Anual Manufacturera — Microdatos públicos. '
    'Departamento Administrativo Nacional de Estadística. '
    'https://microdatos.dane.gov.co/',

    'Banco de la República. (2018–2022). Índice de Precios al Productor (IPP) — '
    'Industria Manufacturera. Banco Central de Colombia. https://www.banrep.gov.co/',

    'Bernard, A. B., & Jensen, J. B. (1999). Exceptional exporter performance: '
    'Cause, effect, or both? Journal of International Economics, 47(1), 1–25.',

    'Clerides, S. K., Lach, S., & Tybout, J. R. (1998). Is learning by exporting '
    'important? Micro-dynamic evidence from Colombia, Mexico, and Morocco. '
    'Quarterly Journal of Economics, 113(3), 903–947.',

    'Decreto 957 de 2019. (2019, 5 de junio). Por el cual se adiciona el capítulo 13 '
    'al título 1 de la parte 2 del libro 2 del Decreto 1074 de 2015. '
    'Ministerio de Comercio, Industria y Turismo. República de Colombia.',

    'Melitz, M. J. (2003). The impact of trade on intra-industry reallocations and '
    'aggregate industry productivity. Econometrica, 71(6), 1695–1725.',
]

for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent  = Cm(1.25)
    p.paragraph_format.first_line_indent = Cm(-1.25)   # sangría francesa
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run(ref)
    set_font(run)


# ============================================================
# GUARDAR
# ============================================================
doc.save(DOCX_PATH)
print(f'\n✅ Documento generado exitosamente:')
print(f'   {DOCX_PATH.resolve()}')
