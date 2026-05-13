"""
Ajustes puntuales a figuras 1, 8 y 9 + generación de tabla 2 como imagen.

Cambios:
  - Figura 1: porcentaje de exportadores se reubica sobre la zona azul (exportadores)
  - Figura 8: renombrar 'Establecimientos rezagados' → 'Microempresas de baja escala'
  - Figura 9: mismo renombre
  - Tabla 2: generar imagen con datos de PL por tamaño y exportador
"""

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

PROJECT = Path('/home/claude/proyecto_eam')
FIG_DIR = PROJECT / 'outputs' / 'figures'

# Paleta
C_AZUL_OSCURO = '#1F4E79'
C_AZUL_CLARO  = '#2E75B6'
C_NARANJA     = '#ED7D31'
C_VERDE       = '#70AD47'
C_GRIS        = '#7F7F7F'
C_ROJO        = '#C00000'

def darken(hex_color, factor=0.55):
    h = hex_color.lstrip('#')
    rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    return '#{:02x}{:02x}{:02x}'.format(*[int(c * factor) for c in rgb])

PALETTE_TAMANO = {
    'Microempresa': '#A6CEE3',
    'Pequeña':      '#1F78B4',
    'Mediana':      '#FB9A99',
    'Grande':       '#E31A1C',
}

plt.rcParams.update({
    'font.family':        'DejaVu Sans',
    'font.size':          13,
    'axes.titlesize':     15,
    'axes.titleweight':   'bold',
    'axes.labelsize':     13,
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

panel = pd.read_csv(PROJECT / 'data' / 'processed' / 'panel_eam_2018_2022.csv', low_memory=False)
panel = panel[panel['pl_real'].notna() & (panel['pl_real'] > 0)].copy()
panel['tamano'] = pd.Categorical(panel['tamano'],
    categories=['Microempresa', 'Pequeña', 'Mediana', 'Grande'], ordered=True)
panel['exportador_label'] = panel['exportador'].map({0: 'No exportador', 1: 'Exportador'})

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 1 — % de exportadores sobre la zona azul
# ═════════════════════════════════════════════════════════════════════════
print('Generando Figura 1...')
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

data_ano_tam = panel.groupby(['periodo', 'tamano']).size().unstack(fill_value=0)
data_ano_tam.plot(kind='bar', stacked=True, ax=axes[0],
                   color=[PALETTE_TAMANO[t] for t in data_ano_tam.columns],
                   width=0.7, edgecolor='white', linewidth=0.5)
axes[0].set_title('A. Establecimientos por año y tamaño', loc='left', pad=14)
axes[0].set_xlabel('Año')
axes[0].set_ylabel('Número de establecimientos')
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

# CAMBIO: ahora el % se ubica sobre la zona azul (exportadores) en lugar de la gris
for _, row in data_ano_exp.iterrows():
    # posición y = mitad de la sección azul (entre no_exp_pct y 100)
    y_pos = row['no_exp_pct'] + row['pct']/2
    axes[1].text(row['periodo'], y_pos, f"{row['pct']:.1f}%",
                  ha='center', va='center', color='white', fontweight='bold', fontsize=13)

axes[1].set_title('B. Distribución exportador / no exportador', loc='left', pad=14)
axes[1].set_xlabel('Año')
axes[1].set_ylabel('Porcentaje de establecimientos (%)')
axes[1].set_ylim(0, 110)
axes[1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=11)
axes[1].set_xticks(data_ano_exp['periodo'])

plt.suptitle('Figura 1. Composición del panel EAM 2018–2022',
             fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.subplots_adjust(bottom=0.18)
plt.savefig(FIG_DIR / 'fig01_composicion_panel.png')
plt.close()
print('  ✓ Figura 1 actualizada')

# ═════════════════════════════════════════════════════════════════════════
# REHACER K-MEANS PARA FIGURAS 8 y 9 CON NUEVO LABEL
# ═════════════════════════════════════════════════════════════════════════
panel['ln_pl_real'] = np.log(panel['pl_real'])
panel['ln_personal'] = np.log(panel['personal'].clip(lower=1))
panel['ln_kf_per_l'] = np.log(panel['kf_per_l'].clip(lower=1))

clust_vars = ['ln_pl_real', 'ln_personal', 'ln_kf_per_l', 'prop_export']
df_clust = panel.dropna(subset=clust_vars).copy()
df_clust['prop_export'] = df_clust['prop_export'].fillna(0)

X = df_clust[clust_vars].values
X_std = StandardScaler().fit_transform(X)
pca = PCA(n_components=4, random_state=42)
X_pca = pca.fit_transform(X_std)
explained_var = pca.explained_variance_ratio_

K_FINAL = 4
km_final = KMeans(n_clusters=K_FINAL, random_state=42, n_init=20)
df_clust['cluster'] = km_final.fit_predict(X_pca[:, :2])

cluster_profile = df_clust.groupby('cluster').agg(
    n=('nordest', 'count'),
    pl_med=('pl_real', 'median'),
    personal_med=('personal', 'median'),
    pct_exp=('exportador', 'mean'),
    kf_per_l_med=('kf_per_l', 'median'),
).round(2)
cluster_profile['pct_exp'] = (cluster_profile['pct_exp'] * 100).round(1)
cluster_profile['pct_total'] = (cluster_profile['n'] / cluster_profile['n'].sum() * 100).round(1)

# CAMBIO: nuevo label "Microempresas de baja escala"
def etiquetar_cluster(row):
    if row['pl_med'] > 80000 and row['pct_exp'] > 50:
        return 'Líderes exportadores'
    elif row['pl_med'] > 60000:
        return 'Exportadores especializados'
    elif row['pct_exp'] < 15 and row['personal_med'] < 25:
        return 'Microempresas de baja escala'   # ← cambio aquí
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
# FIGURA 8 — con nuevo label
# ═════════════════════════════════════════════════════════════════════════
print('Generando Figura 8...')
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

centroids_pca = km_final.cluster_centers_
for c in cluster_order:
    dark_color = darken(cluster_colors[c], 0.55)
    axes[0].scatter(centroids_pca[c, 0], centroids_pca[c, 1],
                    s=350, c=dark_color, marker='o',
                    edgecolors='white', linewidths=2.5, zorder=10)

axes[0].set_title('A. Clusters en el espacio PC1 × PC2', loc='left', pad=14)
axes[0].set_xlabel(f'PC1 ({explained_var[0]*100:.1f}%)')
axes[0].set_ylabel(f'PC2 ({explained_var[1]*100:.1f}%)')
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
print('  ✓ Figura 8 actualizada')

# ═════════════════════════════════════════════════════════════════════════
# FIGURA 9 — con nuevo label
# ═════════════════════════════════════════════════════════════════════════
print('Generando Figura 9...')
order_tam = ['Microempresa', 'Pequeña', 'Mediana', 'Grande']
ord_perfil = cluster_profile['perfil'].tolist()

fig, axes = plt.subplots(1, 2, figsize=(16, 7))

comp_size = pd.crosstab(df_clust['perfil'], df_clust['tamano'], normalize='index') * 100
comp_size = comp_size.reindex(ord_perfil)[order_tam]
comp_size.plot(kind='barh', stacked=True, ax=axes[0],
                color=[PALETTE_TAMANO[t] for t in order_tam],
                edgecolor='white', linewidth=0.5, width=0.7)
axes[0].set_title('A. Composición por tamaño dentro de cada cluster', loc='left', pad=14)
axes[0].set_xlabel('Porcentaje (%)')
axes[0].set_ylabel('')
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
print('  ✓ Figura 9 actualizada')

# ═════════════════════════════════════════════════════════════════════════
# TABLA 2 — generar como imagen formateada
# ═════════════════════════════════════════════════════════════════════════
print('Generando Tabla 2 como imagen...')

tabla_pl = panel.groupby(['tamano', 'exportador_label'], observed=True)['pl_real'].agg(
    ['count', 'median', 'mean']).round(0).reset_index()
tabla_pl.columns = ['Tamaño', 'Condición', 'N', 'Mediana PL', 'Promedio PL']

# Pivot para presentación más legible
pivot_n = panel.groupby(['tamano', 'exportador_label'], observed=True).size().unstack()
pivot_med = panel.groupby(['tamano', 'exportador_label'], observed=True)['pl_real'].median().unstack()
pivot_mean = panel.groupby(['tamano', 'exportador_label'], observed=True)['pl_real'].mean().unstack()

# Formatear tabla para mostrar
filas_tabla = []
for tam in order_tam:
    n_noexp = int(pivot_n.loc[tam, 'No exportador'])
    n_exp = int(pivot_n.loc[tam, 'Exportador'])
    med_noexp = int(pivot_med.loc[tam, 'No exportador'])
    med_exp = int(pivot_med.loc[tam, 'Exportador'])
    ratio = med_exp / med_noexp
    filas_tabla.append([
        tam,
        f'{n_noexp:,}',
        f'{n_exp:,}',
        f'${med_noexp:,}',
        f'${med_exp:,}',
        f'×{ratio:.2f}',
    ])

# Crear figura con tabla
fig, ax = plt.subplots(figsize=(13, 4))
ax.axis('off')

cols = ['Tamaño', 'N\nNo exportador', 'N\nExportador',
        'Mediana PL\nNo exportador', 'Mediana PL\nExportador', 'Prima\nexportadora']

tabla = ax.table(
    cellText=filas_tabla,
    colLabels=cols,
    cellLoc='center',
    loc='center',
    colWidths=[0.18, 0.13, 0.13, 0.20, 0.20, 0.13]
)

# Estilizar
tabla.auto_set_font_size(False)
tabla.set_fontsize(12)
tabla.scale(1, 2.2)

# Encabezado
for i in range(len(cols)):
    cell = tabla[(0, i)]
    cell.set_facecolor('#D9D9D9')
    cell.set_text_props(weight='bold', color='black')
    cell.set_height(0.18)

# Filas alternadas
for r in range(1, len(filas_tabla) + 1):
    for c in range(len(cols)):
        cell = tabla[(r, c)]
        if r % 2 == 0:
            cell.set_facecolor('#F2F2F2')
        else:
            cell.set_facecolor('white')
        # Destacar columna de prima exportadora
        if c == 5:
            cell.set_text_props(weight='bold', color=C_NARANJA)

# Título
ax.set_title('Tabla 2. Productividad laboral mediana por tamaño y orientación exportadora\n'
             '(miles de pesos constantes 2018 por trabajador, panel 2018–2022)',
             fontsize=13, fontweight='bold', pad=20, loc='left')

# Fuente
fig.text(0.05, 0.02,
         'Fuente: Elaboración propia con base en microdatos EAM 2018–2022, DANE. '
         'Deflactado con IPP industria manufacturera (base 2018=100), Banco de la República.',
         fontsize=9, style='italic', color='#404040')

plt.tight_layout()
plt.subplots_adjust(top=0.85, bottom=0.12)
plt.savefig(FIG_DIR / 'tabla2_pl_tamano_exportador.png', dpi=300, bbox_inches='tight',
            facecolor='white', pad_inches=0.4)
plt.close()
print('  ✓ Tabla 2 generada como imagen')

print('\n✓ Todos los ajustes completados')
print(f'\nArchivos actualizados en {FIG_DIR}:')
print('  - fig01_composicion_panel.png')
print('  - fig08_clusters.png')
print('  - fig09_clusters_composicion.png')
print('  - tabla2_pl_tamano_exportador.png')
