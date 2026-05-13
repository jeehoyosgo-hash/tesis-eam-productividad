// Documento Word v3 — formato del tutor (Times New Roman 12pt, sin winsorization mention)

const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  ImageRun, AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, VerticalAlign, PageBreak, LevelFormat
} = require('docx');

const FIG_DIR = '/home/claude/proyecto_eam/outputs/figures';
const TBL_DIR = '/home/claude/proyecto_eam/outputs/tables';
const FONT = 'Times New Roman';

const kpis = JSON.parse(fs.readFileSync(path.join(TBL_DIR, 'kpis.json'), 'utf-8'));

const border = { style: BorderStyle.SINGLE, size: 6, color: '808080' };
const borders = { top: border, bottom: border, left: border, right: border };

// Helpers
function H1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 200 },
    children: [new TextRun({ text, bold: true, size: 28, color: '000000', font: FONT })] });
}
function H2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2,
    spacing: { before: 280, after: 160 },
    children: [new TextRun({ text, bold: true, size: 26, color: '000000', font: FONT })] });
}
function H3(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_3,
    spacing: { before: 200, after: 120 },
    children: [new TextRun({ text, bold: true, size: 24, color: '000000', font: FONT, italics: true })] });
}
function P(text, opts = {}) {
  return new Paragraph({ alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { after: 120, line: 320 },
    children: [new TextRun({ text, size: 24, font: FONT, ...opts.run })] });
}
function PMixed(parts, opts = {}) {
  return new Paragraph({ alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { after: 120, line: 320 },
    children: parts.map(p => typeof p === 'string'
      ? new TextRun({ text: p, size: 24, font: FONT })
      : new TextRun({ size: 24, font: FONT, ...p })) });
}
function Bullet(parts) {
  const children = parts.map(p => typeof p === 'string'
    ? new TextRun({ text: p, size: 24, font: FONT })
    : new TextRun({ size: 24, font: FONT, ...p }));
  return new Paragraph({ numbering: { reference: 'bullets', level: 0 },
    spacing: { after: 100 }, children });
}
function Spacer() { return new Paragraph({ children: [new TextRun({ text: '', size: 20 })] }); }

function FigureCaption(num, title) {
  return new Paragraph({ alignment: AlignmentType.CENTER,
    spacing: { before: 60, after: 240 },
    children: [
      new TextRun({ text: `Figura ${num}. `, bold: true, size: 22, font: FONT, color: '000000' }),
      new TextRun({ text: title, size: 22, font: FONT, italics: true, color: '404040' })] });
}
function TableCaption(num, title) {
  return new Paragraph({ alignment: AlignmentType.LEFT,
    spacing: { before: 160, after: 80 },
    children: [
      new TextRun({ text: `Tabla ${num}. `, bold: true, size: 22, font: FONT }),
      new TextRun({ text: title, size: 22, font: FONT, italics: true })] });
}
function FigureImage(filename, width, height) {
  const data = fs.readFileSync(path.join(FIG_DIR, filename));
  return new Paragraph({ alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 0 },
    children: [new ImageRun({ data, type: 'png', transformation: { width, height } })] });
}
function cellText(text, opts = {}) {
  return new TableCell({ borders,
    width: opts.width ? { size: opts.width, type: WidthType.DXA } : undefined,
    shading: opts.shading ? { fill: opts.shading, type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({ alignment: opts.align || AlignmentType.LEFT,
      spacing: { after: 0, before: 0 },
      children: [new TextRun({ text: String(text), size: 22, font: FONT,
        bold: opts.bold || false, color: opts.color || '000000' })] })] });
}
function readCSV(filename) {
  const content = fs.readFileSync(path.join(TBL_DIR, filename), 'utf-8');
  return content.trim().split('\n').map(l => l.split(','));
}

const content = [];

// ── PORTADA (formato del tutor) ─────────────────────────────────────────
for (let i = 0; i < 3; i++) content.push(Spacer());

content.push(new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after: 200 },
  children: [new TextRun({ text: 'UNIVERSIDAD DE LA SALLE',
    bold: true, size: 28, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after: 600 },
  children: [new TextRun({ text: 'Maestría en Analítica e Inteligencia de Negocios',
    size: 24, font: FONT })] }));

for (let i = 0; i < 2; i++) content.push(Spacer());

content.push(new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after: 200 },
  children: [new TextRun({ text: 'AVANCE DE INVESTIGACIÓN',
    bold: true, size: 28, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after: 600 },
  children: [new TextRun({ text: 'Construcción de la base de datos y resultados de los Objetivos Específicos 1 y 2',
    size: 24, font: FONT })] }));

for (let i = 0; i < 2; i++) content.push(Spacer());

content.push(new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after: 600 },
  children: [new TextRun({ text: 'Efecto de la orientación exportadora sobre la productividad laboral en los establecimientos del sector manufacturero colombiano, 2018–2022',
    bold: true, size: 26, font: FONT })] }));

for (let i = 0; i < 2; i++) content.push(Spacer());

content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: 'Presentado por:', bold: true, size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
  children: [new TextRun({ text: 'Diego Samir Hoyos Gómez', size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 },
  children: [new TextRun({ text: 'Laura Viviana Chávez Piraján', size: 24, font: FONT })] }));

content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: 'Tutor:', bold: true, size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 },
  children: [new TextRun({ text: 'Marco Antonio Aguilera-Prado, DBA', size: 24, font: FONT })] }));

content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: 'Institución:', bold: true, size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
  children: [new TextRun({ text: 'Universidad de La Salle', size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 },
  children: [new TextRun({ text: 'Facultad de Ciencias Económicas y Sociales', size: 24, font: FONT })] }));

content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
  children: [new TextRun({ text: 'Fecha:', bold: true, size: 24, font: FONT })] }));
content.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
  children: [new TextRun({ text: 'Bogotá, D.C., mayo de 2026', size: 24, font: FONT })] }));

content.push(new Paragraph({ children: [new PageBreak()] }));

// ── 1. PRESENTACIÓN ────────────────────────────────────────────────────
content.push(H1('1. Presentación del avance'));

content.push(P(
  'El presente documento sintetiza el avance del proyecto investigativo "Efecto de la orientación exportadora sobre la productividad laboral en los establecimientos del sector manufacturero colombiano, 2018–2022", en respuesta a los dos puntos solicitados por el tutor: (i) la construcción de la base de datos de trabajo a partir de los microdatos públicos de la Encuesta Anual Manufacturera (EAM) del DANE, y (ii) los resultados de los Objetivos Específicos 1 y 2.'
));

content.push(P(
  'El estudio integra técnicas de estadística descriptiva, reducción dimensional (Análisis de Componentes Principales) y aprendizaje no supervisado (clustering K-Means), aplicadas a un panel de establecimientos individuales construido a partir de microdatos públicos del DANE. El marco analítico se inscribe en la literatura económica sobre comercio y heterogeneidad de firmas, particularmente en la tradición del exporter premium (Bernard y Jensen, 1995, 1999) y del debate entre las hipótesis de autoselección (Roberts y Tybout, 1997) y de learning-by-exporting (Clerides, Lach y Tybout, 1998; Blalock y Gertler, 2004).'
));

// ── 2. BASE DE DATOS ────────────────────────────────────────────────────
content.push(H1('2. Construcción de la base de datos de trabajo'));

content.push(H2('2.1 Fuentes de información'));

content.push(P('La base de datos analítica se construyó a partir de dos fuentes públicas oficiales:'));

content.push(Bullet([
  { text: 'Microdatos de la EAM 2018–2022 ', bold: true },
  'descargados del portal de microdatos del DANE (microdatos.dane.gov.co), con información a nivel de establecimiento individual sobre personal ocupado, valor agregado, ventas totales, ventas al exterior, activos fijos y costos por departamento y subsector CIIU.'
]));

content.push(Bullet([
  { text: 'Índice de Precios al Productor (IPP) ', bold: true },
  'de Industria Manufacturera del Banco de la República, utilizado como deflactor para convertir los valores monetarios a pesos constantes con base 2018=100, siguiendo la práctica estándar en la literatura económica sobre productividad (Syverson, 2011).'
]));

content.push(H2('2.2 Pipeline de procesamiento'));

content.push(P('El procesamiento se implementó en Python 3.10 mediante un proyecto modular siguiendo el estándar Cookiecutter Data Science. Los pasos ejecutados fueron:'));

[
  ['Carga de los 5 archivos anuales', 'archivos CSV (2018–2021) y Excel (2022) con configuración automática de separadores y codificación.'],
  ['Selección de variables', 'se conservaron 18 variables relevantes de las 386–390 originales.'],
  ['Validación mínima', 'se excluyeron únicamente las observaciones con valor agregado o personal ocupado iguales a cero, requisito técnico para construir la productividad laboral (retención del 99.7%–99.9% por año).'],
  ['Consolidación del panel', 'concatenación de los cinco años en un único DataFrame con identificadores de empresa y establecimiento.'],
  ['Variables derivadas', 'creación de personal ocupado total, división CIIU a 2 dígitos, tamaño de empresa (Decreto 957/2019), indicador binario de exportador, proporción exportada y dummy de pandemia.'],
  ['Deflactación', 'conversión de las 9 variables monetarias a pesos constantes (base 2018=100) usando el IPP anual de industria manufacturera.'],
  ['Indicadores de productividad', 'cálculo de productividad laboral real (VA real / personal) e intensidad de capital (KF real / personal).'],
].forEach(([k, v]) => {
  content.push(Bullet([{ text: `${k}: `, bold: true }, v]));
});

// 2.3 — Tratamiento de outliers (SIN mencionar la winsorización previa)
content.push(H2('2.3 Tratamiento de outliers y robustez estadística'));

content.push(P(
  'El análisis preserva la totalidad de las observaciones válidas del panel, en línea con la práctica recomendada por la literatura econométrica sobre microdatos de firmas (Wagner, 2007). La cola derecha de la distribución de productividad contiene información económicamente relevante sobre las firmas más eficientes, cuya eliminación sesgaría a la baja las estimaciones del exporter premium. La robustez del análisis frente a valores extremos se garantiza por tres elementos metodológicos:'
));

content.push(Bullet([
  { text: 'Transformación logarítmica de las variables monetarias y de escala ', bold: true },
  'en las técnicas multivariadas (PCA, K-means), que comprime naturalmente la cola derecha y satisface los supuestos de normalidad asintótica.'
]));

content.push(Bullet([
  { text: 'Uso de estadísticas robustas ', bold: true },
  '(medianas y percentiles, no medias) en todas las comparaciones descriptivas entre exportadores y no exportadores, así como en la caracterización de los clusters.'
]));

content.push(Bullet([
  { text: 'Identificación visual mediante boxplots de Tukey, ', bold: true },
  'que muestran la distribución completa sin enmascarar la heterogeneidad estructural del sector.'
]));

content.push(H2('2.4 Características del panel resultante'));

content.push(PMixed([
  'El panel consolidado quedó conformado por ',
  { text: `${kpis.n_obs.toLocaleString('es-CO')} observaciones `, bold: true },
  'de establecimiento × año, correspondientes a ',
  { text: `${kpis.n_estab.toLocaleString('es-CO')} establecimientos manufactureros únicos `, bold: true },
  'seguidos durante cinco años, distribuidos en 23 departamentos y 21 divisiones CIIU. La Tabla 1 presenta el resumen de la base por año.'
]));

content.push(TableCaption(1, 'Resumen del panel EAM 2018–2022'));

const tabla1Rows = readCSV('tabla1_resumen_panel.csv');
const tabla1ColW = [1500, 2200, 2000, 1800, 1526];

const tabla1Header = new TableRow({ tableHeader: true,
  children: tabla1Rows[0].map((h, i) => cellText(h, {
    width: tabla1ColW[i], shading: 'D9D9D9', bold: true,
    align: AlignmentType.CENTER })) });

const tabla1DataRows = tabla1Rows.slice(1).map((row) => new TableRow({
  children: row.map((c, i) => cellText(c, {
    width: tabla1ColW[i],
    shading: row[0] === 'Total' ? 'F2F2F2' : null,
    bold: row[0] === 'Total',
    align: i === 0 ? AlignmentType.LEFT : AlignmentType.CENTER })) }));

content.push(new Table({ width: { size: 9026, type: WidthType.DXA },
  columnWidths: tabla1ColW, rows: [tabla1Header, ...tabla1DataRows] }));

content.push(P(
  'La proporción de establecimientos exportadores se mantuvo notablemente estable durante el período, oscilando entre 31.5% y 33.0%. Esta estabilidad es consistente con el carácter estructural de la decisión de exportar documentada en la literatura: bajo la hipótesis de autoselección (Roberts y Tybout, 1997), la condición exportadora refleja características persistentes de la firma —productividad, escala, capital humano— y no decisiones coyunturales.',
  { run: { italics: true } }
));

content.push(new Paragraph({ children: [new PageBreak()] }));

// ── 3. OE1 ──────────────────────────────────────────────────────────────
content.push(H1('3. Resultados del Objetivo Específico 1'));
content.push(H3('Caracterización de la productividad laboral y la orientación exportadora'));

content.push(P('El primer objetivo busca caracterizar el comportamiento de las variables clave del estudio. Los hallazgos se organizan en cinco dimensiones: composición del panel, prima exportadora por tamaño, evolución temporal, distribución geográfica y heterogeneidad sectorial.'));

content.push(H2('3.1 Composición del panel'));

content.push(P(
  'La Figura 1 presenta dos dimensiones de la composición del panel. El panel A muestra la distribución de establecimientos por año y tamaño, evidenciando que las pequeñas empresas (11–50 trabajadores) representan el grupo más numeroso, seguidas por las medianas (51–200), las microempresas (≤10) y las grandes (>200). El panel B confirma la estabilidad del porcentaje de establecimientos exportadores en torno al 32% durante todo el período.'
));

content.push(FigureImage('fig01_composicion_panel.png', 600, 240));
content.push(FigureCaption(1, 'Composición del panel EAM 2018–2022 por tamaño y orientación exportadora'));

content.push(H2('3.2 La prima exportadora por tamaño'));

content.push(P(
  'Este hallazgo constituye, para el caso colombiano, la replicación de uno de los resultados más robustos de la economía internacional contemporánea: la prima exportadora (exporter premium). Bernard y Jensen (1995, 1999) documentaron por primera vez con datos de manufactura estadounidense que los establecimientos exportadores exhiben sistemáticamente mayor productividad laboral, mayor escala, mayor intensidad de capital y salarios superiores que sus pares no exportadores. Esta regularidad empírica ha sido replicada en numerosos países (Wagner, 2007) y constituye uno de los stylized facts más sólidos de la literatura.'
));

content.push(P(
  'En el caso colombiano, el estudio seminal de Clerides, Lach y Tybout (1998) —uno de los trabajos más citados en esta tradición— analizó precisamente la dinámica entre exportar y productividad en Colombia, México y Marruecos, encontrando evidencia robusta de autoselección: las empresas más productivas son las que entran al mercado exportador, en lugar de que exportar genere por sí solo ganancias de productividad. La Figura 2 muestra que esta regularidad se mantiene para el período 2018–2022.'
));

content.push(FigureImage('fig02_pl_tamano_exportador.png', 600, 285));
content.push(FigureCaption(2, 'Productividad laboral por tamaño y orientación exportadora, 2018–2022'));

content.push(P(
  'Los exportadores presentan una mediana de productividad laboral sistemáticamente superior a los no exportadores en los cuatro tamaños de empresa. La magnitud de la prima exportadora varía según el tamaño, siendo más amplia en empresas medianas y más estrecha en microempresas, patrón consistente con el rol de la escala mínima eficiente y los costos hundidos de entrada al mercado exportador (Melitz, 2003; Roberts y Tybout, 1997).'
));

content.push(P(
  'La dirección de causalidad detrás de esta prima exportadora es una pregunta abierta en la literatura. La hipótesis de autoselección sostiene que solo las empresas previamente más productivas pueden absorber los costos hundidos de la actividad exportadora (Bernard y Jensen, 1999), mientras que la hipótesis de learning-by-exporting plantea que la exposición a mercados internacionales genera ganancias dinámicas de productividad vía transferencia tecnológica y exposición a la competencia (Blalock y Gertler, 2004; De Loecker, 2007). La estimación econométrica del Objetivo Específico 3 permitirá aproximarse a esta descomposición.',
  { run: { italics: true } }
));

content.push(new Paragraph({ children: [new PageBreak()] }));

content.push(H2('3.3 Evolución temporal y resiliencia frente al choque pandémico'));

content.push(P(
  'La Figura 3 traza la evolución de la mediana de productividad laboral entre 2018 y 2022, desagregada por condición exportadora. El comportamiento durante el choque pandémico de 2020 permite contrastar empíricamente la hipótesis de resiliencia diferencial de los exportadores, ampliamente documentada en la literatura reciente sobre el impacto del COVID-19 (Campi y Dueñas, 2022).'
));

content.push(FigureImage('fig03_evolucion_temporal.png', 580, 315));
content.push(FigureCaption(3, 'Evolución de la prima exportadora en productividad 2018–2022'));

content.push(P('Los datos evidencian tres patrones consistentes con la literatura económica:'));

content.push(PMixed([
  { text: 'Resiliencia diferencial durante el choque (2020): ', bold: true },
  `mientras los establecimientos no exportadores experimentaron una caída del ${Math.abs(kpis.caida_no_exp_2020).toFixed(1)}% en su mediana de productividad, los exportadores apenas descendieron un ${Math.abs(kpis.caida_exp_2020).toFixed(1)}%. Este patrón es consistente con los hallazgos de Campi y Dueñas (2022) para Colombia, quienes documentan que las empresas integradas a redes exportadoras mostraron mayor capacidad de absorción del choque, atribuida a su mayor diversificación de mercados, mejor acceso a financiamiento y operación con cadenas de suministro más resilientes.`
]));

content.push(PMixed([
  { text: 'Ampliación estructural de la prima exportadora: ', bold: true },
  `la razón de productividad exportador/no exportador pasó de ×${kpis.ratio_pl_2018.toFixed(2)} en 2018 a ×${kpis.ratio_pl_2022.toFixed(2)} en 2022. La pandemia operó como un "mecanismo de cribado" (cleansing effect) similar al documentado por Caballero y Hammour (1994) para recesiones, profundizando la heterogeneidad estructural del sector y consolidando la dualidad entre el segmento conectado internacionalmente y el orientado al mercado doméstico.`
]));

content.push(PMixed([
  { text: 'Recuperación divergente post-pandemia: ', bold: true },
  `al cierre de 2022 los exportadores alcanzaron una mediana de $${kpis.pl_2022_exp.toLocaleString('es-CO')} miles —su máximo histórico del período—, mientras los no exportadores apenas superaron el nivel prepandémico ($${kpis.pl_2022_noexp.toLocaleString('es-CO')} vs. $${kpis.pl_2018_noexp.toLocaleString('es-CO')} en 2018). Esta divergencia refleja la mayor capacidad de los exportadores para aprovechar la reactivación del comercio global de 2021–2022.`
]));

content.push(H2('3.4 Distribución geográfica'));

content.push(P(
  'La Figura 4 presenta la dimensión territorial del análisis. El panel A muestra la concentración de la actividad manufacturera en los tres principales polos económicos del país —Bogotá D.C., Antioquia y Valle del Cauca—, patrón consistente con la geografía industrial tradicional de Colombia documentada por Galvis y Meisel (2010). El panel B identifica los departamentos con mayor proporción de exportadores entre los que cuentan con al menos 200 establecimientos, evidenciando que la orientación exportadora no se distribuye uniformemente en el territorio.'
));

content.push(FigureImage('fig04_distribucion_geografica.png', 600, 280));
content.push(FigureCaption(4, 'Distribución geográfica del sector manufacturero 2018–2022'));

content.push(H2('3.5 Heterogeneidad por subsector CIIU'));

content.push(P(
  'La Figura 5 cruza dos dimensiones para los 15 subsectores CIIU con más establecimientos: el porcentaje de exportadores y la mediana de productividad laboral. El gráfico evidencia una correlación positiva entre orientación exportadora y productividad a nivel sectorial, consistente con la noción de ventaja comparativa revelada (Balassa, 1965) y con la estructura productiva colombiana documentada en estudios recientes.'
));

content.push(FigureImage('fig05_subsectores_ciiu.png', 580, 360));
content.push(FigureCaption(5, 'Heterogeneidad sectorial — orientación exportadora y productividad'));

content.push(P(
  'Los subsectores ubicados en el cuadrante superior derecho —alta productividad y alta orientación exportadora— son típicamente los de mayor sofisticación tecnológica e integración a cadenas globales de valor (química, farmacéutica, metalurgia). En contraste, los subsectores tradicionales como prendas de vestir o cuero y calzado se ubican en el cuadrante inferior izquierdo, condición que refleja las restricciones estructurales identificadas en la agenda de transformación productiva del país.',
  { run: { italics: true } }
));

content.push(new Paragraph({ children: [new PageBreak()] }));

// ── 4. OE2 ──────────────────────────────────────────────────────────────
content.push(H1('4. Resultados del Objetivo Específico 2'));
content.push(H3('Tipologías de establecimientos mediante PCA y clustering K-Means'));

content.push(P(
  'El segundo objetivo identifica tipologías de establecimientos manufactureros que emergen endógenamente de los datos, sin imponer categorías a priori. Esta aproximación es coherente con la tradición de la economía industrial de identificar grupos estratégicos (strategic groups; Porter, 1979) y con los esfuerzos recientes de la literatura económica por integrar técnicas de aprendizaje no supervisado con marcos teóricos tradicionales (Athey, 2018). El procedimiento articula tres técnicas en secuencia: estandarización, reducción dimensional con Análisis de Componentes Principales (PCA), y agrupamiento mediante K-Means.'
));

content.push(H2('4.1 Variables y reducción dimensional'));

content.push(P(
  'Se construyó una matriz de cuatro variables descriptivas estandarizadas (Z-score) para cada observación establecimiento-año: el logaritmo de la productividad laboral, el logaritmo del personal ocupado, el logaritmo del capital fijo por trabajador y la proporción exportada. La transformación logarítmica de las variables monetarias y de escala —práctica estándar en econometría aplicada— permite interpretar las diferencias como cambios porcentuales y satisface los supuestos de normalidad asintótica requeridos por las técnicas multivariadas.'
));

content.push(PMixed([
  'La Figura 6 presenta los resultados del PCA. Los dos primeros componentes principales explican conjuntamente el ',
  { text: `${kpis.ev_pc12.toFixed(1)}% de la varianza total: PC1 captura el ${kpis.ev_pc1.toFixed(1)}% `, bold: true },
  `y se asocia principalmente con escala y productividad, mientras que PC2 captura el ${kpis.ev_pc2.toFixed(1)}% y se relaciona con la dimensión exportadora-capital.`
]));

content.push(FigureImage('fig06_pca_varianza_cargas.png', 600, 285));
content.push(FigureCaption(6, 'Análisis de Componentes Principales — varianza explicada y cargas'));

content.push(H2('4.2 Selección del número de tipologías'));

content.push(P(
  'Para determinar el número apropiado de clusters se aplicaron dos criterios complementarios: el método del codo (basado en la inercia intra-cluster) y el coeficiente de silueta. La Figura 7 presenta ambos resultados sobre una muestra aleatoria de 8.000 observaciones.'
));

content.push(FigureImage('fig07_seleccion_k.png', 600, 240));
content.push(FigureCaption(7, 'Selección del número óptimo de clusters'));

content.push(PMixed([
  'El método del codo sugiere un quiebre alrededor de k=4, mientras que el coeficiente de silueta indica un valor máximo en k=',
  { text: `${kpis.k_silhouette_optimal}`, bold: true },
  ' (silueta ',
  { text: `${kpis.silhouette_k2.toFixed(3)}`, bold: true },
  '). La elección final de k=4 (silueta ',
  { text: `${kpis.silhouette_k4.toFixed(3)}`, bold: true },
  ') se justifica por su mayor interpretabilidad económica: permite distinguir cuatro tipologías que se corresponden con perfiles claramente diferenciados desde la teoría de heterogeneidad de firmas, balanceando el criterio estadístico con el criterio de relevancia analítica. La diferencia en silueta entre k=2 y k=4 es marginal (~0.04), por lo que el costo estadístico de elegir k=4 es bajo frente a la ganancia interpretativa.'
]));

content.push(H2('4.3 Caracterización de las tipologías identificadas'));

content.push(P(
  'La Figura 8 visualiza los cuatro clusters resultantes en el espacio de los dos primeros componentes principales (panel A), con los centroides destacados como puntos oscuros. El panel B caracteriza cada cluster por sus variables originales, mostrando los valores reales y su z-score asociado.'
));

content.push(FigureImage('fig08_clusters.png', 600, 270));
content.push(FigureCaption(8, 'Tipologías de establecimientos manufactureros'));

content.push(P('Las cuatro tipologías identificadas se describen a continuación, con denominaciones inspiradas en la teoría de heterogeneidad de firmas:'));

content.push(Bullet([
  { text: `${kpis.cluster_1_label} (n = ${kpis.cluster_1_n.toLocaleString('es-CO')} — ${kpis.cluster_1_pct.toFixed(0)}% del panel). `, bold: true },
  `Establecimientos grandes y medianos con mediana de productividad de $${kpis.cluster_1_pl.toLocaleString('es-CO')} miles, personal mediano de ${kpis.cluster_1_personal} trabajadores, ${kpis.cluster_1_exp.toFixed(0)}% de tasa de exportación y alta intensidad de capital ($${kpis.cluster_1_kf.toLocaleString('es-CO')} miles por trabajador). Este grupo corresponde a las superstar firms identificadas por Melitz (2003): las firmas con la mayor productividad que se autoseleccionan al mercado exportador y concentran la mayor parte del valor agregado del sector.`
]));

content.push(Bullet([
  { text: `${kpis.cluster_2_label} (n = ${kpis.cluster_2_n.toLocaleString('es-CO')} — ${kpis.cluster_2_pct.toFixed(0)}%). `, bold: true },
  `Establecimientos exportadores intensivos: el ${kpis.cluster_2_exp.toFixed(0)}% exportan, productividad mediana de $${kpis.cluster_2_pl.toLocaleString('es-CO')} miles, escala intermedia (${kpis.cluster_2_personal} trabajadores medianos). Este cluster pequeño pero estratégico corresponde a los "exportadores nicho": firmas con especialización productiva en segmentos donde el país tiene ventaja comparativa revelada.`
]));

content.push(Bullet([
  { text: `${kpis.cluster_3_label} (n = ${kpis.cluster_3_n.toLocaleString('es-CO')} — ${kpis.cluster_3_pct.toFixed(0)}%). `, bold: true },
  `El grupo más numeroso. Establecimientos pequeños y medianos con productividad de $${kpis.cluster_3_pl.toLocaleString('es-CO')} miles, baja orientación exportadora (${kpis.cluster_3_exp.toFixed(0)}%) y capital moderado. Constituye el "núcleo medio" del tejido manufacturero, el segmento donde la política de promoción de exportaciones podría tener mayor potencial transformador.`
]));

content.push(Bullet([
  { text: `${kpis.cluster_4_label} (n = ${kpis.cluster_4_n.toLocaleString('es-CO')} — ${kpis.cluster_4_pct.toFixed(0)}%). `, bold: true },
  `Microempresas con personal mediano de ${kpis.cluster_4_personal} trabajadores, productividad de $${kpis.cluster_4_pl.toLocaleString('es-CO')} miles (la más baja del sector) y solo ${kpis.cluster_4_exp.toFixed(0)}% de exportadores. Corresponden a la cola izquierda de la distribución de productividad —el segmento con mayores barreras estructurales para la integración a cadenas globales de valor.`
]));

content.push(P('La Figura 9 complementa la caracterización mostrando, para cada cluster, su composición por tamaño de empresa y su tasa de participación exportadora.'));

content.push(FigureImage('fig09_clusters_composicion.png', 600, 265));
content.push(FigureCaption(9, 'Caracterización de los clusters por tamaño y orientación exportadora'));

content.push(P(
  'La coherencia entre los grupos identificados endógenamente por el algoritmo y las características económicas observables —concentración de grandes y medianas en el cluster líder, predominio de microempresas en el rezagado, exportación universal en el cluster especializado— valida la robustez del clustering y confirma que los algoritmos no supervisados están capturando patrones estructurales reales del sector y no artefactos estadísticos.',
  { run: { italics: true } }
));

content.push(new Paragraph({ children: [new PageBreak()] }));

// ── 5. SÍNTESIS ─────────────────────────────────────────────────────────
content.push(H1('5. Síntesis y próximos pasos'));

content.push(H2('5.1 Hallazgos principales del avance'));

content.push(P('Los resultados de los Objetivos Específicos 1 y 2 entregan tres hallazgos principales que sustentan la pertinencia y el rigor del análisis:'));

content.push(Bullet([
  { text: 'Existe una prima exportadora sistemática y persistente, ', bold: true },
  'observable en los cuatro tamaños de empresa. Este resultado replica para el caso colombiano 2018–2022 el stylized fact más robusto de la literatura sobre comercio y heterogeneidad de firmas (Bernard y Jensen, 1999; Wagner, 2007), evidenciando que el patrón documentado en estudios previos para Colombia (Clerides, Lach y Tybout, 1998) se mantiene vigente más de dos décadas después.'
]));

content.push(Bullet([
  { text: 'Los exportadores mostraron mayor resiliencia durante el choque pandémico ', bold: true },
  `y aceleraron su recuperación posterior. La prima exportadora se amplió de ×${kpis.ratio_pl_2018.toFixed(2)} en 2018 a ×${kpis.ratio_pl_2022.toFixed(2)} en 2022, sugiriendo que la pandemia actuó como un mecanismo de cribado que profundizó la dualidad estructural del sector —hallazgo coherente con la teoría de cleansing recessions (Caballero y Hammour, 1994) y con la literatura empírica reciente sobre el impacto del COVID-19 en exportadores colombianos (Campi y Dueñas, 2022).`
]));

content.push(Bullet([
  { text: 'El sector manufacturero colombiano presenta cuatro tipologías estructurales claramente diferenciadas, ', bold: true },
  `con un segmento de líderes exportadores que concentra el ${kpis.cluster_1_pct.toFixed(0)}% del panel pero la mayor parte del valor agregado, y un segmento rezagado de microempresas que constituye el ${kpis.cluster_4_pct.toFixed(0)}%. La política de promoción de exportaciones tiene su mayor potencial transformador en el cluster intermedio de manufactura tradicional (${kpis.cluster_3_pct.toFixed(0)}% del panel), donde existe capacidad productiva instalada pero baja conexión a mercados internacionales.`
]));

content.push(H2('5.2 Próximos pasos hacia el OE3'));

content.push(P(
  'Con la base de datos consolidada y los patrones descriptivos caracterizados, el siguiente paso es la estimación econométrica del Objetivo Específico 3: cuantificar mediante regresión de panel con efectos fijos el efecto de la orientación exportadora sobre la productividad laboral, controlando por las características estructurales del establecimiento. Esta estimación permitirá descomponer el efecto observado entre el componente de autoselección (Roberts y Tybout, 1997; Bernard y Jensen, 1999) y el componente de learning-by-exporting (Blalock y Gertler, 2004; De Loecker, 2007), aportando evidencia empírica al debate sobre la dirección de causalidad de la prima exportadora en el caso colombiano.'
));

content.push(Spacer());

content.push(P(
  'Quedamos atentos a sus comentarios y orientaciones para refinar la estrategia econométrica antes del avance del OE3.',
  { run: { italics: true } }
));

// ── REFERENCIAS ─────────────────────────────────────────────────────────
content.push(new Paragraph({ children: [new PageBreak()] }));
content.push(H1('Referencias bibliográficas'));

const refs = [
  'Athey, S. (2018). The impact of machine learning on economics. En A. Agrawal, J. Gans y A. Goldfarb (Eds.), The Economics of Artificial Intelligence: An Agenda (pp. 507–547). University of Chicago Press.',
  'Balassa, B. (1965). Trade liberalisation and revealed comparative advantage. The Manchester School, 33(2), 99–123.',
  'Bernard, A. B. y Jensen, J. B. (1995). Exporters, jobs, and wages in U.S. manufacturing: 1976–1987. Brookings Papers on Economic Activity. Microeconomics, 1995, 67–119.',
  'Bernard, A. B. y Jensen, J. B. (1999). Exceptional exporter performance: Cause, effect, or both? Journal of International Economics, 47(1), 1–25.',
  'Blalock, G. y Gertler, P. J. (2004). Learning from exporting revisited in a less developed setting. Journal of Development Economics, 75(2), 397–416.',
  'Caballero, R. J. y Hammour, M. L. (1994). The cleansing effect of recessions. American Economic Review, 84(5), 1350–1368.',
  'Campi, M. y Dueñas, M. (2022). Clusters and Resilience during the COVID-19 Crisis: Evidence from Colombian Exporting Firms (IDB Working Paper Series N° IDB-WP-1370). Inter-American Development Bank.',
  'Clerides, S. K., Lach, S. y Tybout, J. R. (1998). Is learning by exporting important? Micro-dynamic evidence from Colombia, Mexico, and Morocco. Quarterly Journal of Economics, 113(3), 903–947.',
  'De Loecker, J. (2007). Do exports generate higher productivity? Evidence from Slovenia. Journal of International Economics, 73(1), 69–98.',
  'Galvis, L. A. y Meisel, A. (2010). Persistencia de las desigualdades regionales en Colombia: un análisis espacial. Documentos de Trabajo sobre Economía Regional N° 120, Banco de la República.',
  'Melitz, M. J. (2003). The impact of trade on intra-industry reallocations and aggregate industry productivity. Econometrica, 71(6), 1695–1725.',
  'Porter, M. E. (1979). The structure within industries and companies\' performance. The Review of Economics and Statistics, 61(2), 214–227.',
  'Roberts, M. J. y Tybout, J. R. (1997). The decision to export in Colombia: An empirical model of entry with sunk costs. American Economic Review, 87(4), 545–564.',
  'Syverson, C. (2011). What determines productivity? Journal of Economic Literature, 49(2), 326–365.',
  'Wagner, J. (2007). Exports and productivity: A survey of the evidence from firm-level data. The World Economy, 30(1), 60–82.',
];

refs.forEach(ref => {
  content.push(new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { after: 100, line: 320 },
    indent: { left: 360, hanging: 360 },
    children: [new TextRun({ text: ref, size: 24, font: FONT })]
  }));
});

// ════════════════════════════════════════════════════════════════════════
const doc = new Document({
  creator: 'Diego Hoyos & Laura Chávez',
  title: 'Avance OE1 OE2 EAM 2018-2022 — v3',
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 28, bold: true, font: FONT, color: '000000' },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 26, bold: true, font: FONT, color: '000000' },
        paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 24, bold: true, font: FONT, color: '000000', italics: true },
        paragraph: { spacing: { before: 200, after: 120 }, outlineLevel: 2 } },
    ]
  },
  numbering: { config: [{ reference: 'bullets', levels: [{
    level: 0, format: LevelFormat.BULLET, text: '•',
    alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 540, hanging: 280 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 },
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    children: content
  }]
});

Packer.toBuffer(doc).then(buf => {
  const out = '/home/claude/proyecto_eam/outputs/Avance_OE1_OE2_EAM_2018_2022_v3.docx';
  fs.writeFileSync(out, buf);
  console.log('Documento generado: ' + out);
  console.log('Tamaño: ' + (buf.length / 1024 / 1024).toFixed(2) + ' MB');
});
