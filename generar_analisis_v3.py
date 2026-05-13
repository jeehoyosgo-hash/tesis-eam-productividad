"""
Script de análisis V3 — Figuras corregidas para legibilidad.
Mejoras:
  - Fuentes más grandes en todas las figuras
  - Leyendas SIEMPRE fuera del área del gráfico
  - Centroides como puntos oscuros (no estrellas)
  - Sin solapamientos entre ejes y leyendas
"""

import sys
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

PROJECT = Path('/home/claude/proyecto_eam')
FIG_DIR = PROJECT / 'outputs' / 'figures'
TBL_DIR = PROJECT / 'outputs' / 'tables'

# Paleta
C_AZUL_OSCURO = '#1F4E79'
C_AZUL_CLARO  = '#2E75B6'
C_NARANJA     = '#ED7D31'
C_VERDE       = '#70AD47'
C_GRIS        = '#7F7F7F'
C_ROJO        = '#C00000'

# Colores oscuros para centroides (versión más oscura del cluster)
def darken(hex_color, factor=0.6):
    h = hex_color.lstrip('#')
    rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    return '#{:02x}{:02x}{:02x}'.format(*[int(c * factor) for c in rgb])

PALETTE_TAMANO = {
    'Microempresa': '#A6CEE3',
    'Pequeña':      '#1F78B4',
    'Mediana':      '#FB9A99',
    'Grande':       '#E31A1C',
}

# CONFIGURACIÓN DE FUENTES MÁS GRANDES
plt.rcParams.update({
    'font.family':        'DejaVu Sans',
    'font.size':          13,   # antes 10
    'axes.titlesize':     15,   # antes 12
    'axes.titleweight':   'bold',
    'axes.labelsize':     13,   # antes 10
    'xtick.labelsize':    12,
    'ytick.labelsize':    12,
    'legend.fontsize':    12,
    'axes.spines.top':    False,
    'axes.spines.right':  False,
    'axes.grid':          True,
    'grid.alpha':         0.3,
    'grid.linestyle':     '--',
    'figure.dpi':         100,
    'savefig.dpi':        300,
    'savefig.bbox':       'tight',
    'savefig.facecolor':  'white',
    'savefig.pad_inches': 0.4,
    'legend.frameon':     False,
})

print('=' * 70)
print('REGENERACIÓN DE FIGURAS V3 — Legibilidad y leyendas externas')
print('=' * 70)

panel = pd.read_csv(PROJECT / 'data' / 'processed' / 'panel_eam_2018_2022.csv',
                    low_memory=False)
panel = panel[panel['pl_real'].notna() & (panel['pl_real'] > 0)].copy()
panel['tamano'] = pd.Categorical(panel['tamano'],
    categories=['Microempresa', 'Pequeña', 'Mediana', 'Grande'], ordered=True)
panel['exportador_label'] = panel['exportador'].map({0: 'No exportador', 1: 'Exportador'})

pl_p95 = panel['pl_real'].quantile(0.95)

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 1 — Leyendas EXTERNAS al lado derecho
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

data_ano_tam = panel.groupby(['periodo', 'tamano']).size().unstack(fill_value=0)
data_ano_tam.plot(kind='bar', stacked=True, ax=axes[0],
                   color=[PALETTE_TAMANO[t] for t in data_ano_tam.columns],
                   width=0.7, edgecolor='white', linewidth=0.5)
axes[0].set_title('A. Establecimientos por año y tamaño', loc='left', pad=14)
axes[0].set_xlabel('Año')
axes[0].set_ylabel('Número de establecimientos')
# Leyenda FUERA del gráfico (abajo)
axes[0].legend(title='Tamaño', loc='upper center', bbox_to_anchor=(0.5, -0.15),
               ncol=4, fontsize=11)
axes[0].set_xticklabels([str(int(p)) for p in data_ano_tam.index], rotation=0)
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))

data_ano_exp = panel.groupby('periodo')['exportador'].agg(['sum', 'count']).reset_index()
data_ano_exp['pct'] = data_ano_exp['sum'] / data_ano_exp['count'] * 100
data_ano_exp['no_exp_pct'] = 100 - data_ano_exp['pct']

axes[1].bar(data_ano_exp['periodo'], data_ano_exp['no_exp_pct'],
            color=C_GRIS, label='No exportador', edgecolor='white', linewidth=0.5)
axes[1].bar(data_ano_exp['periodo'], data_ano_exp['pct'],
            bottom=data_ano_exp['no_exp_pct'],
            color=C_AZUL_OSCURO, label='Exportador', edgecolor='white', linewidth=0.5)
for _, row in data_ano_exp.iterrows():
    axes[1].text(row['periodo'], 50, f"{row['pct']:.1f}%",
                  ha='center', va='center', color='white', fontweight='bold', fontsize=13)

axes[1].set_title('B. Distribución exportador / no exportador', loc='left', pad=14)
axes[1].set_xlabel('Año')
axes[1].set_ylabel('Porcentaje de establecimientos (%)')
axes[1].set_ylim(0, 110)
# Leyenda fuera del gráfico
axes[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=11)
axes[1].set_xticks(data_ano_exp['periodo'])

plt.suptitle('Figura 1. Composición del panel EAM 2018–2022',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.18)
plt.savefig(FIG_DIR / 'fig01_composicion_panel.png')
plt.close()
print('  ✓ Figura 1: con leyendas externas')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 2 — Leyendas externas
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 6.5))

order_tam = ['Microempresa', 'Pequeña', 'Mediana', 'Grande']
sns.boxplot(
    data=panel, x='tamano', y='pl_real', hue='exportador_label',
    palette=[C_GRIS, C_AZUL_OSCURO], order=order_tam,
    showfliers=False, ax=axes[0], linewidth=1.2, width=0.7,
    hue_order=['No exportador', 'Exportador']
)
axes[0].set_ylim(0, pl_p95 * 1.1)
axes[0].set_title('A. Distribución de productividad laboral', loc='left', pad=14)
axes[0].set_xlabel('Tamaño de empresa')
axes[0].set_ylabel('Productividad laboral real\n(miles de pesos por trabajador)')
# Leyenda FUERA
axes[0].legend(title='', loc='upper center', bbox_to_anchor=(0.5, -0.12),
               ncol=2, fontsize=11)
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))
axes[0].text(0.99, 0.97, '*eje limitado al P95 para visualización',
              transform=axes[0].transAxes, fontsize=10, ha='right', va='top',
              color=C_GRIS, style='italic')

medianas = panel.groupby(['tamano', 'exportador_label'], observed=True)['pl_real'].median().unstack()
medianas = medianas.reindex(order_tam)
x = np.arange(len(medianas.index))
w = 0.35

bars1 = axes[1].bar(x - w/2, medianas['No exportador'], w,
                     color=C_GRIS, label='No exportador', edgecolor='white', linewidth=0.5)
bars2 = axes[1].bar(x + w/2, medianas['Exportador'], w,
                     color=C_AZUL_OSCURO, label='Exportador', edgecolor='white', linewidth=0.5)

for bars in [bars1, bars2]:
    for bar in bars:
        h = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width()/2, h + 2000,
                     f'{int(h):,}', ha='center', va='bottom', fontsize=10)

for i, tam in enumerate(order_tam):
    ratio = medianas.loc[tam, 'Exportador'] / medianas.loc[tam, 'No exportador']
    axes[1].text(i, max(medianas.loc[tam])*1.22, f'×{ratio:.2f}',
                 ha='center', fontweight='bold', color=C_NARANJA, fontsize=12)

axes[1].set_title('B. Mediana de productividad y prima exportadora', loc='left', pad=14)
axes[1].set_xlabel('Tamaño de empresa')
axes[1].set_ylabel('Mediana productividad laboral\n(miles de pesos por trabajador)')
axes[1].set_xticks(x)
axes[1].set_xticklabels(medianas.index)
# Leyenda FUERA
axes[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=11)
axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))
axes[1].set_ylim(0, max(medianas['Exportador']) * 1.35)

plt.suptitle('Figura 2. Productividad laboral por tamaño y orientación exportadora\n2018–2022',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.18)
plt.savefig(FIG_DIR / 'fig02_pl_tamano_exportador.png')
plt.close()
print('  ✓ Figura 2')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 3 — Evolución temporal
# ═════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6.5))

evol = panel.groupby(['periodo', 'exportador_label'], observed=True)['pl_real'].median().unstack()

ax.plot(evol.index, evol['No exportador'], marker='o', color=C_GRIS,
        linewidth=3, markersize=12, label='No exportador',
        markerfacecolor=C_GRIS, markeredgecolor='white', markeredgewidth=2)
ax.plot(evol.index, evol['Exportador'], marker='s', color=C_AZUL_OSCURO,
        linewidth=3, markersize=12, label='Exportador',
        markerfacecolor=C_AZUL_OSCURO, markeredgecolor='white', markeredgewidth=2)

for año in evol.index:
    ax.annotate(f"{int(evol.loc[año, 'No exportador']):,}",
                xy=(año, evol.loc[año, 'No exportador']),
                xytext=(0, -22), textcoords='offset points',
                ha='center', fontsize=11, color=C_GRIS)
    ax.annotate(f"{int(evol.loc[año, 'Exportador']):,}",
                xy=(año, evol.loc[año, 'Exportador']),
                xytext=(0, 14), textcoords='offset points',
                ha='center', fontsize=11, color=C_AZUL_OSCURO, fontweight='bold')

ax.axvspan(2019.5, 2020.5, alpha=0.12, color=C_ROJO, zorder=0)
ax.text(2020, ax.get_ylim()[1]*0.93, 'Pandemia\nCOVID-19',
        ha='center', fontsize=11, color=C_ROJO, style='italic')

ax.set_title('Figura 3. Evolución de la prima exportadora en productividad 2018–2022',
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Año')
ax.set_ylabel('Mediana de productividad laboral\n(miles de pesos constantes por trabajador)')
ax.set_xticks(evol.index)
# Leyenda FUERA
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=12)
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))
ax.set_ylim(bottom=0)

plt.tight_layout()
plt.subplots_adjust(bottom=0.16)
plt.savefig(FIG_DIR / 'fig03_evolucion_temporal.png')
plt.close()
print('  ✓ Figura 3')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 4 — Geografía
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 7))

top10_dpto = panel['departamento'].value_counts().head(10).sort_values()
colors_dpto = [C_AZUL_OSCURO if i == len(top10_dpto)-1 else
               C_AZUL_CLARO if i >= len(top10_dpto)-3 else
               C_GRIS for i in range(len(top10_dpto))]

bars = axes[0].barh(top10_dpto.index, top10_dpto.values,
                     color=colors_dpto, edgecolor='white', linewidth=0.5)
for bar, v in zip(bars, top10_dpto.values):
    axes[0].text(v + 100, bar.get_y() + bar.get_height()/2,
                 f'{int(v):,}', va='center', fontsize=11)
axes[0].set_title('A. Top 10 departamentos por establecimientos', loc='left', pad=14)
axes[0].set_xlabel('Número de observaciones (establecimiento × año)')
axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))
axes[0].set_xlim(0, max(top10_dpto.values) * 1.15)

pct_export_dpto = panel.groupby('departamento').agg(
    n=('exportador', 'size'),
    n_exp=('exportador', 'sum')
)
pct_export_dpto['pct'] = pct_export_dpto['n_exp'] / pct_export_dpto['n'] * 100
pct_export_dpto = pct_export_dpto[pct_export_dpto['n'] >= 200]
top10_pct = pct_export_dpto.nlargest(10, 'pct').sort_values('pct')

bars = axes[1].barh(top10_pct.index, top10_pct['pct'],
                     color=C_NARANJA, edgecolor='white', linewidth=0.5)
for bar, v, n in zip(bars, top10_pct['pct'], top10_pct['n']):
    axes[1].text(v + 0.5, bar.get_y() + bar.get_height()/2,
                 f'{v:.1f}%', va='center', fontsize=11)
axes[1].set_title('B. Top 10 departamentos con mayor % exportadores\n(mín. 200 establecimientos)',
                   loc='left', pad=14, fontsize=13)
axes[1].set_xlabel('Porcentaje de establecimientos exportadores (%)')
axes[1].set_xlim(0, max(top10_pct['pct']) * 1.15)

plt.suptitle('Figura 4. Distribución geográfica del sector manufacturero',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig04_distribucion_geografica.png')
plt.close()
print('  ✓ Figura 4')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 5 — Sectores
# ═════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 8))

div_summary = panel.groupby('division_nombre').agg(
    n=('exportador', 'size'),
    pct_exp=('exportador', 'mean'),
    pl_med=('pl_real', 'median')
).reset_index()
div_summary['pct_exp'] *= 100
top15_div = div_summary.nlargest(15, 'n').sort_values('pct_exp')

sizes = top15_div['n'] / top15_div['n'].max() * 1000 + 80
scatter = ax.scatter(top15_div['pct_exp'], top15_div['pl_med'],
                      s=sizes, c=top15_div['pl_med'],
                      cmap='YlOrRd', edgecolors=C_AZUL_OSCURO, linewidth=1.5,
                      alpha=0.85)

for _, row in top15_div.iterrows():
    ax.annotate(row['division_nombre'],
                (row['pct_exp'], row['pl_med']),
                xytext=(10, 0), textcoords='offset points',
                fontsize=11, va='center')

ax.set_xlabel('% establecimientos exportadores en el subsector')
ax.set_ylabel('Mediana productividad laboral\n(miles de pesos por trabajador)')
ax.set_title('Figura 5. Heterogeneidad sectorial — orientación exportadora y productividad\n'
             '(Top 15 — tamaño de burbuja = número de establecimientos)',
             fontsize=14, fontweight='bold', pad=15)
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

ax.axhline(top15_div['pl_med'].median(), color=C_GRIS, linestyle=':', alpha=0.7,
           label=f"Mediana global: {int(top15_div['pl_med'].median()):,}")
ax.axvline(top15_div['pct_exp'].median(), color=C_GRIS, linestyle=':', alpha=0.7)
ax.legend(loc='upper left', fontsize=11)

plt.tight_layout()
plt.savefig(FIG_DIR / 'fig05_subsectores_ciiu.png')
plt.close()
print('  ✓ Figura 5')

# ═════════════════════════════════════════════════════════════════════════
# OE2 — PCA y K-MEANS
# ═════════════════════════════════════════════════════════════════════════
panel['ln_pl_real'] = np.log(panel['pl_real'])
panel['ln_personal'] = np.log(panel['personal'].clip(lower=1))
panel['ln_kf_per_l'] = np.log(panel['kf_per_l'].clip(lower=1))

clust_vars = ['ln_pl_real', 'ln_personal', 'ln_kf_per_l', 'prop_export']
clust_labels = ['ln(Productividad\nlaboral)',
                'ln(Personal\nocupado)',
                'ln(Capital fijo\npor trabajador)',
                'Proporción\nexportada']

df_clust = panel.dropna(subset=clust_vars).copy()
df_clust['prop_export'] = df_clust['prop_export'].fillna(0)

X = df_clust[clust_vars].values
X_std = StandardScaler().fit_transform(X)

pca = PCA(n_components=4, random_state=42)
X_pca = pca.fit_transform(X_std)
explained_var = pca.explained_variance_ratio_
explained_cum = np.cumsum(explained_var)

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 6 — PCA
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 6.5))

bars = axes[0].bar(range(1, 5), explained_var * 100,
                    color=[C_AZUL_OSCURO, C_AZUL_CLARO, C_GRIS, C_GRIS],
                    edgecolor='white', linewidth=0.8)
for i, (bar, v, vc) in enumerate(zip(bars, explained_var, explained_cum)):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.2,
                 f'{v*100:.1f}%', ha='center', fontsize=11, fontweight='bold')

ax2 = axes[0].twinx()
ax2.plot(range(1, 5), explained_cum * 100, marker='o', color=C_NARANJA,
         linewidth=2.5, markersize=10, label='% acumulado')
ax2.set_ylabel('% acumulado', color=C_NARANJA, fontsize=13)
ax2.tick_params(axis='y', labelcolor=C_NARANJA, labelsize=11)
ax2.set_ylim(0, 110)
ax2.grid(False)
for i, vc in enumerate(explained_cum):
    ax2.annotate(f'{vc*100:.1f}%', (i+1, vc*100), xytext=(10, -5),
                 textcoords='offset points', fontsize=10, color=C_NARANJA)

axes[0].set_title('A. Varianza explicada por componente principal', loc='left', pad=14)
axes[0].set_xlabel('Componente principal')
axes[0].set_ylabel('% varianza explicada')
axes[0].set_xticks(range(1, 5))
axes[0].set_xticklabels(['PC1', 'PC2', 'PC3', 'PC4'])
axes[0].set_ylim(0, max(explained_var * 100) * 1.25)

loadings = pd.DataFrame(
    pca.components_[:2].T * np.sqrt(pca.explained_variance_[:2]),
    columns=['PC1', 'PC2'],
    index=clust_labels
)

x = np.arange(len(clust_labels))
w = 0.4
axes[1].bar(x - w/2, loadings['PC1'], w, color=C_AZUL_OSCURO,
            label=f'PC1 ({explained_var[0]*100:.1f}%)', edgecolor='white')
axes[1].bar(x + w/2, loadings['PC2'], w, color=C_NARANJA,
            label=f'PC2 ({explained_var[1]*100:.1f}%)', edgecolor='white')
axes[1].axhline(0, color='black', linewidth=0.5)
axes[1].set_xticks(x)
axes[1].set_xticklabels(clust_labels, fontsize=11)
axes[1].set_ylabel('Carga factorial')
axes[1].set_title('B. Cargas factoriales — PC1 y PC2', loc='left', pad=14)
axes[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=11)

plt.suptitle('Figura 6. Análisis de Componentes Principales (PCA)',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.22)
plt.savefig(FIG_DIR / 'fig06_pca_varianza_cargas.png')
plt.close()
print('  ✓ Figura 6')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 7 — Selección de k
# ═════════════════════════════════════════════════════════════════════════
SAMPLE_SIZE = 8000
np.random.seed(42)
idx_sample = np.random.choice(len(X_pca), size=min(SAMPLE_SIZE, len(X_pca)), replace=False)
X_sample = X_pca[idx_sample, :2]

ks = range(2, 9)
inertias, silhouettes = [], []
for k in ks:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_sample)
    inertias.append(km.inertia_)
    silhouettes.append(silhouette_score(X_sample, labels))

fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

axes[0].plot(list(ks), inertias, marker='o', linewidth=2.5, markersize=11,
             color=C_AZUL_OSCURO, markerfacecolor=C_AZUL_OSCURO,
             markeredgecolor='white', markeredgewidth=2)
axes[0].set_title('A. Método del codo (inercia)', loc='left', pad=14)
axes[0].set_xlabel('Número de clusters (k)')
axes[0].set_ylabel('Inercia')
axes[0].set_xticks(list(ks))
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, p: f'{int(x):,}'))

axes[1].plot(list(ks), silhouettes, marker='s', linewidth=2.5, markersize=11,
             color=C_NARANJA, markerfacecolor=C_NARANJA,
             markeredgecolor='white', markeredgewidth=2)
k_optimal = list(ks)[np.argmax(silhouettes)]
axes[1].axvline(k_optimal, color=C_VERDE, linestyle='--', alpha=0.7, linewidth=2,
                label=f'k óptimo estadístico = {k_optimal}')
for k, s in zip(ks, silhouettes):
    axes[1].annotate(f'{s:.3f}', (k, s), xytext=(0, 10),
                     textcoords='offset points', ha='center', fontsize=10)
axes[1].set_title('B. Coeficiente de silueta', loc='left', pad=14)
axes[1].set_xlabel('Número de clusters (k)')
axes[1].set_ylabel('Coeficiente de silueta')
axes[1].set_xticks(list(ks))
axes[1].legend(loc='upper right', fontsize=11)

plt.suptitle(f'Figura 7. Selección del número de clusters (muestra n={SAMPLE_SIZE:,})',
             fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(FIG_DIR / 'fig07_seleccion_k.png')
plt.close()
print('  ✓ Figura 7')

# ═════════════════════════════════════════════════════════════════════════
# K-MEANS FINAL
# ═════════════════════════════════════════════════════════════════════════
K_FINAL = 4
km_final = KMeans(n_clusters=K_FINAL, random_state=42, n_init=20)
df_clust['cluster'] = km_final.fit_predict(X_pca[:, :2])

cluster_profile = df_clust.groupby('cluster').agg(
    n=('nordest', 'count'),
    pl_med=('pl_real', 'median'),
    personal_med=('personal', 'median'),
    pct_exp=('exportador', 'mean'),
    prop_exp_med=('prop_export', 'median'),
    kf_per_l_med=('kf_per_l', 'median'),
).round(2)
cluster_profile['pct_exp'] = (cluster_profile['pct_exp'] * 100).round(1)
cluster_profile['pct_total'] = (cluster_profile['n'] / cluster_profile['n'].sum() * 100).round(1)

def etiquetar_cluster(row):
    if row['pl_med'] > 80000 and row['pct_exp'] > 50:
        return 'Líderes exportadores'
    elif row['pl_med'] > 60000:
        return 'Exportadores especializados'
    elif row['pct_exp'] < 15 and row['personal_med'] < 25:
        return 'Establecimientos rezagados'
    else:
        return 'Manufactura tradicional'

cluster_profile['perfil'] = cluster_profile.apply(etiquetar_cluster, axis=1)
cluster_profile = cluster_profile.sort_values('pl_med', ascending=False)

cluster_order = cluster_profile.index.tolist()
cluster_colors = {cluster_order[0]: C_AZUL_OSCURO,
                  cluster_order[1]: C_VERDE,
                  cluster_order[2]: C_NARANJA,
                  cluster_order[3]: C_GRIS}
df_clust['perfil'] = df_clust['cluster'].map(dict(zip(cluster_profile.index, cluster_profile['perfil'])))

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 8 — CENTROIDES COMO PUNTOS OSCUROS (no estrellas)
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

np.random.seed(42)
idx_plot = np.random.choice(len(df_clust), size=min(8000, len(df_clust)), replace=False)
df_plot = df_clust.iloc[idx_plot].copy()
df_plot['PC1'] = X_pca[idx_plot, 0]
df_plot['PC2'] = X_pca[idx_plot, 1]

for c in cluster_order:
    sub = df_plot[df_plot['cluster'] == c]
    perfil = cluster_profile.loc[c, 'perfil']
    axes[0].scatter(sub['PC1'], sub['PC2'],
                    s=14, alpha=0.45, c=cluster_colors[c],
                    label=f"{perfil} (n={int(cluster_profile.loc[c,'n']):,})",
                    edgecolors='none')

# CENTROIDES COMO PUNTOS OSCUROS DEL MISMO COLOR
centroids_pca = km_final.cluster_centers_
for c in cluster_order:
    dark_color = darken(cluster_colors[c], 0.55)
    # Punto grande con borde blanco
    axes[0].scatter(centroids_pca[c, 0], centroids_pca[c, 1],
                    s=350, c=dark_color, marker='o',
                    edgecolors='white', linewidths=2.5, zorder=10)

axes[0].set_title('A. Clusters en el espacio PC1 × PC2', loc='left', pad=14)
axes[0].set_xlabel(f'PC1 ({explained_var[0]*100:.1f}%)')
axes[0].set_ylabel(f'PC2 ({explained_var[1]*100:.1f}%)')
# Leyenda FUERA
axes[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.13),
               ncol=2, fontsize=10, markerscale=2)
axes[0].grid(True, alpha=0.3)

profile_show = cluster_profile[['n', 'pct_total', 'pl_med', 'personal_med',
                                  'pct_exp', 'kf_per_l_med']].copy()
profile_show.columns = ['N', '% del panel', 'PL mediana', 'Personal\nmediano',
                         '% Export.', 'Capital/trab.\nmediano']
profile_show.index = [cluster_profile.loc[c, 'perfil'] for c in profile_show.index]

profile_z = (profile_show - profile_show.mean()) / profile_show.std()
sns.heatmap(profile_z, annot=profile_show.values, fmt=',.0f',
            cmap='RdYlBu_r', center=0, ax=axes[1], cbar_kws={'label': 'z-score'},
            linewidths=0.5, linecolor='white', annot_kws={'fontsize': 11})
axes[1].set_title('B. Caracterización de los clusters\n(valores reales — color = z-score)',
                   loc='left', pad=14, fontsize=13)
axes[1].set_xlabel('')
axes[1].set_ylabel('')
axes[1].tick_params(axis='x', labelsize=10, rotation=0)
axes[1].tick_params(axis='y', labelsize=11)

plt.suptitle(f'Figura 8. Clustering K-Means (k={K_FINAL}) — Tipologías de establecimientos',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.15)
plt.savefig(FIG_DIR / 'fig08_clusters.png')
plt.close()
print('  ✓ Figura 8 (centroides como puntos oscuros)')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 9 — Leyenda externa, sin solapamientos
# ═════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

ord_perfil = cluster_profile['perfil'].tolist()
comp_size = pd.crosstab(df_clust['perfil'], df_clust['tamano'], normalize='index') * 100
comp_size = comp_size.reindex(ord_perfil)[order_tam]
comp_size.plot(kind='barh', stacked=True, ax=axes[0],
                color=[PALETTE_TAMANO[t] for t in order_tam],
                edgecolor='white', linewidth=0.5, width=0.7)
axes[0].set_title('A. Composición por tamaño dentro de cada cluster', loc='left', pad=14)
axes[0].set_xlabel('Porcentaje (%)')
axes[0].set_ylabel('')
# Leyenda FUERA, en la parte inferior con suficiente espacio
axes[0].legend(title='Tamaño', loc='upper center',
               bbox_to_anchor=(0.5, -0.15), ncol=4, fontsize=11)
axes[0].xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[0].set_xlim(0, 100)
axes[0].tick_params(axis='y', labelsize=11)

exp_by_cluster = df_clust.groupby('perfil', observed=True)['exportador'].mean() * 100
exp_by_cluster = exp_by_cluster.reindex(ord_perfil)
bars = axes[1].barh(exp_by_cluster.index, exp_by_cluster.values,
                     color=[cluster_colors[c] for c in cluster_order],
                     edgecolor='white', linewidth=0.5)
for bar, v in zip(bars, exp_by_cluster.values):
    axes[1].text(v + 1.5, bar.get_y() + bar.get_height()/2,
                 f'{v:.1f}%', va='center', fontsize=11, fontweight='bold')
axes[1].set_title('B. Tasa de participación exportadora por cluster', loc='left', pad=14)
axes[1].set_xlabel('Porcentaje de establecimientos exportadores')
axes[1].set_ylabel('')
axes[1].xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[1].set_xlim(0, 110)
axes[1].tick_params(axis='y', labelsize=11)

plt.suptitle('Figura 9. Caracterización de los clusters por tamaño y orientación exportadora',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.20)
plt.savefig(FIG_DIR / 'fig09_clusters_composicion.png')
plt.close()
print('  ✓ Figura 9 (sin solapamientos)')

# Guardar KPIs
import json
kpis = {
    'n_obs': int(len(panel)),
    'n_estab': int(panel['nordest'].nunique()),
    'pct_exp': float(panel['exportador'].mean() * 100),
    'pl_mediana_global': int(panel['pl_real'].median()),
    'pl_2018_exp': int(evol.loc[2018,'Exportador']),
    'pl_2018_noexp': int(evol.loc[2018,'No exportador']),
    'pl_2022_exp': int(evol.loc[2022,'Exportador']),
    'pl_2022_noexp': int(evol.loc[2022,'No exportador']),
    'ratio_pl_2018': float(evol.loc[2018,'Exportador']/evol.loc[2018,'No exportador']),
    'ratio_pl_2022': float(evol.loc[2022,'Exportador']/evol.loc[2022,'No exportador']),
    'caida_no_exp_2020': float((evol.loc[2020,'No exportador']/evol.loc[2019,'No exportador']-1)*100),
    'caida_exp_2020': float((evol.loc[2020,'Exportador']/evol.loc[2019,'Exportador']-1)*100),
    'ev_pc1': float(explained_var[0]*100),
    'ev_pc2': float(explained_var[1]*100),
    'ev_pc12': float((explained_var[0]+explained_var[1])*100),
    'k_silhouette_optimal': int(k_optimal),
    'silhouette_k2': float(silhouettes[0]),
    'silhouette_k4': float(silhouettes[2]),
}
for i, c in enumerate(cluster_profile.index):
    kpis[f'cluster_{i+1}_pct'] = float(cluster_profile.iloc[i]['pct_total'])
    kpis[f'cluster_{i+1}_n'] = int(cluster_profile.iloc[i]['n'])
    kpis[f'cluster_{i+1}_pl'] = int(cluster_profile.iloc[i]['pl_med'])
    kpis[f'cluster_{i+1}_exp'] = float(cluster_profile.iloc[i]['pct_exp'])
    kpis[f'cluster_{i+1}_personal'] = int(cluster_profile.iloc[i]['personal_med'])
    kpis[f'cluster_{i+1}_kf'] = int(cluster_profile.iloc[i]['kf_per_l_med'])
    kpis[f'cluster_{i+1}_label'] = cluster_profile.iloc[i]['perfil']

with open(TBL_DIR / 'kpis.json', 'w') as f:
    json.dump(kpis, f, indent=2)

print('\nKPIs actualizados:')
print(f'  n_obs: {kpis["n_obs"]:,}')
print(f'  n_estab: {kpis["n_estab"]:,}')
for i in range(1,5):
    print(f'  cluster {i}: {kpis[f"cluster_{i}_label"]} (n={kpis[f"cluster_{i}_n"]:,}, '
          f'PL=${kpis[f"cluster_{i}_pl"]:,}, %exp={kpis[f"cluster_{i}_exp"]:.1f})')

print('\n✓ Todas las figuras regeneradas')
