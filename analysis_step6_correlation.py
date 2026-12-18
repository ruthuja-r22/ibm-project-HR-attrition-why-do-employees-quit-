# ============================================================
# PROJECT P11 — HR ATTRITION ANALYSIS
# STEP 6 — CORRELATION ANALYSIS
# Input : df_final.parquet
# Output: step6_*.png charts + printed tables
# ============================================================

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyArrowPatch
from scipy import stats
import warnings
warnings.filterwarnings('ignore')
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PARQUET_FILE = 'df_final.parquet'

# ── Load & prep ──────────────────────────────────────────────
df = pd.read_parquet(PARQUET_FILE)
df['Attrition_Yes'] = (df['Attrition'].astype(str) == 'Yes').astype(int)
df['OverTime_Yes']  = (df['OverTime'].astype(str) == 'Yes').astype(int)

def to_num(series):
    try:
        return pd.to_numeric(series.astype(str).str.extract(r'^(\d+)')[0], errors='coerce')
    except Exception:
        return pd.to_numeric(series, errors='coerce')

for col in ['JobSatisfaction','EnvironmentSatisfaction','WorkLifeBalance',
            'JobInvolvement','PerformanceRating','RelationshipSatisfaction',
            'Education','JobLevel','StockOptionLevel']:
    if col in df.columns:
        df[col+'_num'] = to_num(df[col])

# Select all numeric columns for correlation
num_cols = [
    'Age','DailyRate','DistanceFromHome','Education_num','HourlyRate',
    'JobLevel_num','JobSatisfaction_num','MonthlyIncome','MonthlyRate',
    'NumCompaniesWorked','PercentSalaryHike','PerformanceRating_num',
    'RelationshipSatisfaction_num','StockOptionLevel_num','TotalWorkingYears',
    'TrainingTimesLastYear','WorkLifeBalance_num','YearsAtCompany',
    'YearsInCurrentRole','YearsSinceLastPromotion','YearsWithCurrManager',
    'Attrition_Yes','OverTime_Yes'
]
num_cols = [c for c in num_cols if c in df.columns]
df_num = df[num_cols].copy()

# Short display names for heatmap labels
short = {
    'Age':'Age','DailyRate':'DailyRate','DistanceFromHome':'Distance',
    'Education_num':'Education','HourlyRate':'HourlyRate',
    'JobLevel_num':'JobLevel','JobSatisfaction_num':'JobSat',
    'MonthlyIncome':'Income','MonthlyRate':'MonthRate',
    'NumCompaniesWorked':'NumComp','PercentSalaryHike':'SalHike',
    'PerformanceRating_num':'PerfRtg','RelationshipSatisfaction_num':'RelSat',
    'StockOptionLevel_num':'StockOpt','TotalWorkingYears':'TotYrs',
    'TrainingTimesLastYear':'Training','WorkLifeBalance_num':'WLB',
    'YearsAtCompany':'YrsComp','YearsInCurrentRole':'YrsCurRole',
    'YearsSinceLastPromotion':'YrsPromo','YearsWithCurrManager':'YrsMgr',
    'Attrition_Yes':'Attrition','OverTime_Yes':'OverTime'
}
labels = [short.get(c, c) for c in num_cols]

print("=" * 70)
print(f"  STEP 6: Correlation Analysis  |  {len(num_cols)} numeric columns")
print("=" * 70)

# ============================================================
# STEP 6.1 — PEARSON + SPEARMAN HEATMAPS
# ============================================================
print("\n-- STEP 6.1: Pearson + Spearman heatmaps --------------------------")

pearson_r  = df_num.corr(method='pearson')
spearman_r = df_num.corr(method='spearman')

pearson_r.index  = spearman_r.index  = labels
pearson_r.columns = spearman_r.columns = labels

def plot_heatmap(corr, title, fname, cmap='RdBu_r'):
    n = len(corr)
    fig, ax = plt.subplots(figsize=(14, 12))
    im = ax.imshow(corr, cmap=cmap, vmin=-1, vmax=1, aspect='auto')
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(corr.columns, rotation=45, ha='right', fontsize=8)
    ax.set_yticklabels(corr.index, fontsize=8)
    for i in range(n):
        for j in range(n):
            v = corr.iloc[i, j]
            if abs(v) > 0.3:
                ax.text(j, i, f'{v:.2f}', ha='center', va='center',
                        fontsize=6, color='white' if abs(v) > 0.6 else 'black',
                        fontweight='bold' if abs(v) > 0.6 else 'normal')
    plt.colorbar(im, ax=ax, shrink=0.8, label='Correlation coefficient')
    ax.set_title(title, fontsize=13, fontweight='bold', pad=12)
    plt.tight_layout()
    plt.savefig(fname, dpi=100, bbox_inches='tight')
    plt.close()
    print(f"  Saved: {fname}")

plot_heatmap(pearson_r,  'Step 6.1a — Pearson Correlation Heatmap (all numeric columns)',
             'step6_1a_pearson.png')
plot_heatmap(spearman_r, 'Step 6.1b — Spearman Correlation Heatmap (all numeric columns)',
             'step6_1b_spearman.png')

# ============================================================
# STEP 6.2 — TOP 10 STRONGEST PAIRS BY |r|
# ============================================================
print("\n-- STEP 6.2: Top 10 strongest pairs --------------------------------")

def top_pairs(corr_mat, method_name, n=15):
    rows = []
    cols_list = list(corr_mat.columns)
    for i in range(len(cols_list)):
        for j in range(i+1, len(cols_list)):
            r = corr_mat.iloc[i, j]
            rows.append({'Var1': cols_list[i], 'Var2': cols_list[j], 'r': round(r, 4)})
    pairs_df = pd.DataFrame(rows)
    pairs_df['|r|'] = pairs_df['r'].abs()
    pairs_df = pairs_df.sort_values('|r|', ascending=False).head(n).reset_index(drop=True)

    def strength(r):
        a = abs(r)
        if a >= 0.9: return 'Very Strong'
        if a >= 0.7: return 'Strong'
        if a >= 0.5: return 'Moderate-Strong'
        if a >= 0.3: return 'Moderate'
        return 'Weak'

    def direction(r):
        return 'Positive' if r > 0 else 'Negative'

    pairs_df['Strength']  = pairs_df['r'].apply(strength)
    pairs_df['Direction'] = pairs_df['r'].apply(direction)
    return pairs_df

top10_p = top_pairs(pearson_r,  'Pearson',  10)
top10_s = top_pairs(spearman_r, 'Spearman', 10)

print("\n  Top 10 Pearson pairs:")
print(top10_p[['Var1','Var2','r','Strength','Direction']].to_string(index=False))
print("\n  Top 10 Spearman pairs:")
print(top10_s[['Var1','Var2','r','Strength','Direction']].to_string(index=False))

# ============================================================
# STEP 6.3 — SCATTER + TRENDLINE FOR TOP 3 PAIRS
# ============================================================
print("\n-- STEP 6.3: Scatter + trendline for top 3 pairs ------------------")

top3 = [
    ('MonthlyIncome', 'TotalWorkingYears', 'JobLevel_num'),
    ('MonthlyIncome', 'JobLevel_num',       'YearsAtCompany'),
    ('YearsAtCompany','YearsInCurrentRole', 'YearsWithCurrManager'),
]

# Use original numeric columns (not short labels)
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Step 6.3 — Scatter Plots + Trendlines (Top 3 Correlated Pairs)', fontsize=13, fontweight='bold')

for ax, (xcol, ycol, hue_col) in zip(axes, top3):
    x = df[xcol] if xcol in df.columns else df_num[xcol]
    y = df[ycol] if ycol in df.columns else df_num[ycol]
    h = df[hue_col] if hue_col in df.columns else df_num[hue_col]

    xn = pd.to_numeric(x, errors='coerce')
    yn = pd.to_numeric(y, errors='coerce')
    hn = pd.to_numeric(h, errors='coerce')
    mask = xn.notna() & yn.notna()
    xm, ym, hm = xn[mask].values, yn[mask].values, hn[mask].values

    r_val, p_val = stats.pearsonr(xm, ym)

    scatter = ax.scatter(xm, ym, c=hm, cmap='viridis', alpha=0.4, s=20, linewidths=0)
    # Trendline
    z = np.polyfit(xm, ym, 1)
    p_line = np.poly1d(z)
    xs = np.linspace(xm.min(), xm.max(), 200)
    ax.plot(xs, p_line(xs), 'r-', linewidth=2, label=f'Trend (r={r_val:.2f})')
    ax.set_xlabel(short.get(xcol, xcol), fontsize=10)
    ax.set_ylabel(short.get(ycol, ycol), fontsize=10)
    ax.set_title(f'{short.get(xcol,xcol)} vs {short.get(ycol,ycol)}\nr={r_val:.3f}, p={p_val:.2e}', fontsize=10)
    ax.legend(fontsize=8)
    plt.colorbar(scatter, ax=ax, label=short.get(hue_col, hue_col))

    print(f"  {xcol} vs {ycol}: r={r_val:.4f}  p={p_val:.2e}")

plt.tight_layout()
plt.savefig('step6_3_scatter.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step6_3_scatter.png")

# ============================================================
# STEP 6.4 — NUMERIC VS CATEGORY: Box/Violin + Group Means
# ============================================================
print("\n-- STEP 6.4: Numeric vs Category (MonthlyIncome) ------------------")

cat_groups = [
    ('Attrition', 'MonthlyIncome', ['No','Yes']),
    ('Department', 'MonthlyIncome', None),
    ('OverTime',   'MonthlyIncome', ['No','Yes']),
]

fig, axes = plt.subplots(1, 3, figsize=(18, 7))
fig.suptitle('Step 6.4 — MonthlyIncome by Category (Box + Violin)', fontsize=13, fontweight='bold')
palette = ['#3b82d4','#e05c5c','#2e7d32','#7c5cd8','#f59e0b']

group_means_all = {}
for ax, (cat, num, order) in zip(axes, cat_groups):
    grps = df.groupby(df[cat].astype(str))[num]
    uniq = sorted(df[cat].astype(str).unique()) if order is None else order
    data  = [grps.get_group(g).values for g in uniq if g in grps.groups]
    colors = palette[:len(uniq)]

    # Violin
    vp = ax.violinplot(data, positions=range(len(uniq)), showmedians=True, showextrema=True)
    for i, (pc, col) in enumerate(zip(vp['bodies'], colors)):
        pc.set_facecolor(col); pc.set_alpha(0.5)
    for part in ('cmedians','cmins','cmaxes','cbars'):
        vp[part].set_color('black'); vp[part].set_linewidth(1.2)

    # Overlay box
    bp = ax.boxplot(data, positions=range(len(uniq)), widths=0.15,
                    patch_artist=True, medianprops=dict(color='black', linewidth=2))
    for patch, col in zip(bp['boxes'], colors):
        patch.set_facecolor(col); patch.set_alpha(0.7)

    ax.set_xticks(range(len(uniq))); ax.set_xticklabels(uniq, fontsize=10)
    ax.set_title(f'By {cat}', fontsize=11)
    ax.set_ylabel('MonthlyIncome', fontsize=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))

    means = {g: round(grps.get_group(g).mean(), 0) for g in uniq if g in grps.groups}
    group_means_all[cat] = means
    print(f"  MonthlyIncome by {cat}: {means}")

plt.tight_layout()
plt.savefig('step6_4_boxviolin.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step6_4_boxviolin.png")

# ============================================================
# STEP 6.5 — CATEGORY vs CATEGORY
# ============================================================
print("\n-- STEP 6.5: Category vs Category ---------------------------------")

cat_pairs = [
    ('OverTime',   'Attrition'),
    ('Department', 'Attrition'),
]

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle('Step 6.5 — Stacked Bar: Category vs Category (Row % of Attrition)', fontsize=13, fontweight='bold')

for ax, (row_var, col_var) in zip(axes, cat_pairs):
    ct = pd.crosstab(df[row_var].astype(str), df[col_var].astype(str))
    ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100

    chi2, p_val, dof, _ = stats.chi2_contingency(ct)
    n_total = ct.values.sum()
    cramers_v = round(np.sqrt(chi2 / (n_total * (min(ct.shape) - 1))), 4)

    colors = ['#2e7d32','#e05c5c']
    ct_pct.plot(kind='bar', stacked=True, ax=ax, color=colors, edgecolor='white', linewidth=0.5)
    ax.set_title(f'{row_var} vs {col_var}\nχ²={chi2:.2f}  p={p_val:.4f}  V={cramers_v}', fontsize=11)
    ax.set_xlabel(row_var, fontsize=10)
    ax.set_ylabel('% of group', fontsize=10)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=20, ha='right', fontsize=9)
    ax.legend(title=col_var, loc='upper right', fontsize=9)
    ax.set_ylim(0, 115)
    for container in ax.containers:
        ax.bar_label(container, fmt='%.1f%%', label_type='center', fontsize=8, color='white', fontweight='bold')

    print(f"\n  {row_var} vs {col_var}:")
    print(f"  Contingency table:\n{ct.to_string()}")
    print(f"  Row % table:\n{ct_pct.round(1).to_string()}")
    print(f"  Chi2={chi2:.4f}  p={p_val:.6f}  Cramer's V={cramers_v}")

plt.tight_layout()
plt.savefig('step6_5_catcat.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step6_5_catcat.png")

# ============================================================
# STEP 6.6 — PAIRPLOT
# ============================================================
print("\n-- STEP 6.6: Pairplot (5 key variables) ----------------------------")

pair_cols_raw = ['MonthlyIncome','Age','YearsAtCompany','YearsInCurrentRole']
pair_cols_num  = ['JobSatisfaction_num']
pair_cols_all  = pair_cols_raw + pair_cols_num
pair_labels    = [short.get(c,c) for c in pair_cols_all]

attrition_color = df['Attrition'].astype(str).map({'No':'#3b82d4','Yes':'#e05c5c'})

n = len(pair_cols_all)
fig, axes = plt.subplots(n, n, figsize=(16, 14))
fig.suptitle('Step 6.6 — Pairplot (MonthlyIncome, Age, YearsAtComp, YrsCurRole, JobSat)', fontsize=11, fontweight='bold')

for i in range(n):
    ci = pair_cols_all[i]
    xi = pd.to_numeric(df[ci] if ci in df.columns else df_num[ci], errors='coerce')
    for j in range(n):
        ax = axes[i, j]
        cj = pair_cols_all[j]
        xj = pd.to_numeric(df[cj] if cj in df.columns else df_num[cj], errors='coerce')
        mask = xi.notna() & xj.notna()
        if i == j:
            ax.hist(xi[mask], bins=25, color='#7c5cd8', alpha=0.7, edgecolor='white', linewidth=0.3)
        else:
            ax.scatter(xj[mask], xi[mask], c=attrition_color[mask], s=6, alpha=0.3, linewidths=0)
            r_v, _ = stats.pearsonr(xj[mask].values, xi[mask].values)
            ax.set_title(f'r={r_v:.2f}', fontsize=7, pad=1)
        if j == 0:  ax.set_ylabel(pair_labels[i], fontsize=8)
        if i == n-1: ax.set_xlabel(pair_labels[j], fontsize=8)
        ax.tick_params(labelsize=6)

# Legend
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0],[0], marker='o', color='w', markerfacecolor='#3b82d4', markersize=8, label='No attrition'),
    Line2D([0],[0], marker='o', color='w', markerfacecolor='#e05c5c', markersize=8, label='Attrition'),
]
fig.legend(handles=legend_elements, loc='lower right', fontsize=10, framealpha=0.9,
           bbox_to_anchor=(0.99, 0.01))
plt.tight_layout(rect=[0, 0.03, 1, 0.97])
plt.savefig('step6_6_pairplot.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step6_6_pairplot.png")

# ============================================================
# STEP 6.7 — FLAG MULTICOLLINEARITY |r| > 0.8
# ============================================================
print("\n-- STEP 6.7: Multicollinearity flags (|r| > 0.8) ------------------")

high_corr = []
cols_list = list(pearson_r.columns)
for i in range(len(cols_list)):
    for j in range(i+1, len(cols_list)):
        r = pearson_r.iloc[i, j]
        if abs(r) > 0.8:
            high_corr.append({'Var1': cols_list[i], 'Var2': cols_list[j],
                               'Pearson_r': round(r, 4)})

mc_df = pd.DataFrame(high_corr).sort_values('Pearson_r', key=abs, ascending=False)
if len(mc_df):
    print(mc_df.to_string(index=False))
    print(f"\n  {len(mc_df)} pairs exceed |r|>0.8 — potential multicollinearity")
else:
    print("  No pairs exceed |r|>0.8")

# Specific: YearsAtCompany vs YearsInCurrentRole
yac = short.get('YearsAtCompany','YearsAtCompany')
ycr = short.get('YearsInCurrentRole','YearsInCurrentRole')
if yac in pearson_r.index and ycr in pearson_r.columns:
    r_pair = pearson_r.loc[yac, ycr]
    print(f"\n  YearsAtCompany vs YearsInCurrentRole: r = {r_pair:.4f}")
    if abs(r_pair) > 0.8:
        print("  WARNING: These two are highly collinear — drop one in regression models")

# ============================================================
# STEP 6.8 — CAUSATION CAVEATS (1 line each)
# ============================================================
print("\n-- STEP 6.8: Causation caveats ------------------------------------")

caveats = [
    ("MonthlyIncome", "TotalWorkingYears",
     "More experience → higher pay; but causation is unclear because companies selectively promote and retain high earners."),
    ("MonthlyIncome", "JobLevel",
     "Job level and income are almost definitionally linked; this is a structural artefact, not an independent relationship."),
    ("YearsAtCompany", "YearsInCurrentRole",
     "Longer tenure usually means more role changes, but many employees stagnate in the same role — the correlation does not imply role advancement drives tenure."),
    ("YearsAtCompany", "YearsWithCurrManager",
     "Staying long at a company makes it more likely to work under the same manager, but manager quality and attrition risk are confounded."),
    ("MonthlyIncome", "Attrition",
     "Lower-paid employees leave more, but pay may proxy for job level, skill match, and career prospects — a pay raise alone may not stop attrition."),
    ("OverTime", "Attrition",
     "Overtime correlates with attrition, but it is unknown whether overtime causes burnout or whether employees already planning to leave work more overtime (reverse causation)."),
]

for v1, v2, caveat in caveats:
    print(f"\n  {v1} ↔ {v2}:")
    print(f"    {caveat}")

# ============================================================
# PRINT FINAL SUMMARY TABLE FOR REPORT
# ============================================================
print("\n" + "=" * 70)
print("  STEP 6 KEY NUMBERS FOR REPORT")
print("=" * 70)
print("\n  Top 10 Pearson pairs (|r| sorted):")
print(top10_p[['Var1','Var2','r','Strength']].to_string(index=False))
print(f"\n  Multicollinear pairs (|r|>0.8): {len(mc_df)}")
print(f"\n  MonthlyIncome group means:")
for cat, means in group_means_all.items():
    print(f"    {cat}: {means}")

print("\n[DONE] Step 6 Correlation Analysis complete.")
