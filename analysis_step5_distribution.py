# ============================================================
# PROJECT P11 - HR ATTRITION ANALYSIS
# STEP 5: DISTRIBUTION ANALYSIS
# Dataset: df_cleaned (1470 rows)
# Libraries: pandas, seaborn, scipy, matplotlib
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
from scipy.stats import normaltest, iqr
import warnings
warnings.filterwarnings('ignore')

# ── Style ────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({'figure.dpi': 110, 'font.size': 10})

# ============================================================
# LOAD DATA
# ============================================================
df_cleaned = pd.read_csv('cleaned_data.csv')
print(f"Dataset loaded: {df_cleaned.shape[0]} rows × {df_cleaned.shape[1]} cols\n")

# ── Identify numeric & categorical columns ───────────────────
# Drop non-informative constant-like columns
DROP_COLS = []  # keep all, filter constants below
numeric_cols = df_cleaned.select_dtypes(include=[np.number]).columns.tolist()
# Remove zero-variance columns (e.g. EmployeeCount, StandardHours, Over18 if present)
numeric_cols = [c for c in numeric_cols if df_cleaned[c].std() > 0]

categorical_cols = df_cleaned.select_dtypes(include=['object']).columns.tolist()

print(f"Numeric columns  ({len(numeric_cols)}): {numeric_cols}")
print(f"Categorical cols ({len(categorical_cols)}): {categorical_cols}\n")

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def skew_label(skew):
    if abs(skew) <= 0.5:
        return 'Symmetric'
    elif skew > 0.5:
        return 'Right-skewed'
    else:
        return 'Left-skewed'


def print_table(df_table, title):
    """Pretty-print a DataFrame as a text table."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print('='*70)
    print(df_table.to_string(index=True))
    print('='*70)


# ============================================================
# 1. DESCRIPTIVE STATS FOR ALL NUMERIC COLUMNS
#    + Histogram & Boxplot per column
# ============================================================
print("\n" + "="*70)
print("  STEP 5.1 — DESCRIPTIVE STATISTICS (All Numeric Columns)")
print("="*70)

stats_rows = []
for col in numeric_cols:
    s = df_cleaned[col].dropna()
    q1  = s.quantile(0.25)
    q3  = s.quantile(0.75)
    iqr_val = q3 - q1
    sk  = s.skew()
    stats_rows.append({
        'Column'   : col,
        'Mean'     : round(s.mean(), 2),
        'Median'   : round(s.median(), 2),
        'Mode'     : round(s.mode()[0], 2),
        'SD'       : round(s.std(), 2),
        'IQR'      : round(iqr_val, 2),
        'Min'      : round(s.min(), 2),
        'Max'      : round(s.max(), 2),
        'Skewness' : round(sk, 3),
        'Kurtosis' : round(s.kurtosis(), 3),
        'Skew Type': skew_label(sk)
    })

desc_df = pd.DataFrame(stats_rows).set_index('Column')
print_table(desc_df, "TABLE 1 — Descriptive Statistics for All Numeric Columns")

# ── Histogram + Boxplot grid ─────────────────────────────────
print("\nGenerating histograms & boxplots for numeric columns...")
n_cols_plot = 3
n_rows_plot = int(np.ceil(len(numeric_cols) / n_cols_plot))

fig, axes = plt.subplots(n_rows_plot * 2, n_cols_plot,
                          figsize=(18, n_rows_plot * 7))
fig.suptitle("Step 5.1 — Histogram & Boxplot: All Numeric Columns",
             fontsize=14, fontweight='bold', y=1.01)

for i, col in enumerate(numeric_cols):
    r_hist = (i // n_cols_plot) * 2
    r_box  = r_hist + 1
    c      = i % n_cols_plot
    s      = df_cleaned[col].dropna()
    sk     = s.skew()

    # Histogram
    ax_h = axes[r_hist][c]
    ax_h.hist(s, bins=30, color='steelblue', edgecolor='white', alpha=0.85)
    ax_h.axvline(s.mean(),   color='red',    linestyle='--', lw=1.5, label=f'Mean={s.mean():.1f}')
    ax_h.axvline(s.median(), color='green',  linestyle='--', lw=1.5, label=f'Median={s.median():.1f}')
    ax_h.set_title(f'{col}\n(Skew={sk:.2f} | {skew_label(sk)})', fontsize=9)
    ax_h.set_xlabel(col, fontsize=8)
    ax_h.set_ylabel('Count', fontsize=8)
    ax_h.legend(fontsize=7)

    # Boxplot
    ax_b = axes[r_box][c]
    ax_b.boxplot(s, vert=False, patch_artist=True,
                  boxprops=dict(facecolor='lightblue', color='navy'),
                  medianprops=dict(color='red', linewidth=2))
    ax_b.set_title(f'{col} — Boxplot', fontsize=9)
    ax_b.set_xlabel(col, fontsize=8)

# Hide unused subplots
total_slots = n_rows_plot * n_cols_plot
for j in range(len(numeric_cols), total_slots):
    r_hist = (j // n_cols_plot) * 2
    r_box  = r_hist + 1
    c      = j % n_cols_plot
    axes[r_hist][c].set_visible(False)
    axes[r_box][c].set_visible(False)

plt.tight_layout()
plt.savefig('step5_1_histograms_boxplots.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_1_histograms_boxplots.png")


# ============================================================
# 2. NORMALITY CHECK — Q-Q Plots + D'Agostino Test
# ============================================================
print("\n" + "="*70)
print("  STEP 5.2 — NORMALITY CHECK")
print("="*70)

norm_rows = []
for col in numeric_cols:
    s = df_cleaned[col].dropna()
    _, p = normaltest(s)
    norm_rows.append({
        'Column' : col,
        'p-value': round(p, 5),
        'Normal?': 'Yes' if p > 0.05 else 'No'
    })

norm_df = pd.DataFrame(norm_rows).set_index('Column')
print_table(norm_df, "TABLE 2 — Normality Test (D'Agostino) Results")

# ── Q-Q Plots ────────────────────────────────────────────────
print("\nGenerating Q-Q plots...")
n_qq_rows = int(np.ceil(len(numeric_cols) / n_cols_plot))
fig2, axes2 = plt.subplots(n_qq_rows, n_cols_plot,
                            figsize=(18, n_qq_rows * 4))
fig2.suptitle("Step 5.2 — Q-Q Plots (Normality Check)",
              fontsize=14, fontweight='bold')

for i, col in enumerate(numeric_cols):
    r = i // n_cols_plot
    c = i % n_cols_plot
    ax = axes2[r][c] if n_qq_rows > 1 else axes2[c]
    s = df_cleaned[col].dropna()
    (osm, osr), (slope, intercept, _) = stats.probplot(s, dist="norm")
    ax.plot(osm, osr, 'o', color='steelblue', markersize=2, alpha=0.6)
    ax.plot(osm, slope * np.array(osm) + intercept, 'r-', lw=1.5)
    p_val = norm_rows[i]['p-value']
    normal_lbl = norm_rows[i]['Normal?']
    ax.set_title(f'{col}\np={p_val} | Normal={normal_lbl}', fontsize=8)
    ax.set_xlabel('Theoretical Quantiles', fontsize=7)
    ax.set_ylabel('Sample Quantiles', fontsize=7)

for j in range(len(numeric_cols), n_qq_rows * n_cols_plot):
    r = j // n_cols_plot
    c = j % n_cols_plot
    ax = axes2[r][c] if n_qq_rows > 1 else axes2[c]
    ax.set_visible(False)

plt.tight_layout()
plt.savefig('step5_2_qq_plots.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_2_qq_plots.png")


# ============================================================
# 3. OUTLIER DETECTION — IQR Rule
# ============================================================
print("\n" + "="*70)
print("  STEP 5.3 — OUTLIER DETECTION (IQR Rule, NO deletion)")
print("="*70)

outlier_rows = []
for col in numeric_cols:
    s   = df_cleaned[col].dropna()
    q1  = s.quantile(0.25)
    q3  = s.quantile(0.75)
    iqr_val = q3 - q1
    lower   = q1 - 1.5 * iqr_val
    upper   = q3 + 1.5 * iqr_val
    n_out   = ((s < lower) | (s > upper)).sum()
    pct_out = round(n_out / len(s) * 100, 2)
    outlier_rows.append({
        'Column'       : col,
        'Q1'           : round(q1, 2),
        'Q3'           : round(q3, 2),
        'IQR'          : round(iqr_val, 2),
        'Lower Fence'  : round(lower, 2),
        'Upper Fence'  : round(upper, 2),
        'Outlier Count': n_out,
        'Outlier %'    : pct_out
    })

outlier_df = pd.DataFrame(outlier_rows).set_index('Column')
print_table(outlier_df, "TABLE 3 — Outlier Summary (IQR Rule) — Records Flagged, NOT Deleted")
print("\nNOTE: Outliers are flagged for reference only. No rows have been removed.")


# ============================================================
# 4. TRANSFORMATIONS — Log1p & Sqrt for Skewed Columns (|skew|>1)
# ============================================================
print("\n" + "="*70)
print("  STEP 5.4 — TRANSFORMATIONS (Skewed Columns |Skewness| > 1)")
print("="*70)

skewed_cols = [row['Column'] for row in stats_rows if abs(row['Skewness']) > 1]
print(f"Columns with |skewness| > 1: {skewed_cols}\n")

transform_rows = []
for col in skewed_cols:
    s = df_cleaned[col].dropna()
    orig_skew  = round(s.skew(), 3)
    log_skew   = round(np.log1p(s).skew(), 3)
    sqrt_skew  = round(np.sqrt(s.clip(lower=0)).skew(), 3)
    transform_rows.append({
        'Column'       : col,
        'Original Skew': orig_skew,
        'Log1p Skew'   : log_skew,
        'Sqrt Skew'    : sqrt_skew,
        'Best Transform': 'Log1p' if abs(log_skew) < abs(sqrt_skew) else 'Sqrt'
    })

trans_df = pd.DataFrame(transform_rows).set_index('Column')
print_table(trans_df, "TABLE 4 — Transformation Results (Before vs After Skewness)")

# ── Before vs After Histograms ───────────────────────────────
print("\nGenerating before/after transformation histograms...")
n_sk = len(skewed_cols)
fig3, axes3 = plt.subplots(n_sk, 3, figsize=(16, n_sk * 3.5))
if n_sk == 1:
    axes3 = axes3.reshape(1, -1)
fig3.suptitle("Step 5.4 — Before vs After Transformation (|Skew| > 1 Columns)",
              fontsize=13, fontweight='bold')

for i, col in enumerate(skewed_cols):
    s = df_cleaned[col].dropna()
    s_log  = np.log1p(s)
    s_sqrt = np.sqrt(s.clip(lower=0))

    for j, (data, label, color) in enumerate([
        (s,      f'Original\nSkew={s.skew():.3f}',      'steelblue'),
        (s_log,  f'Log1p\nSkew={s_log.skew():.3f}',     'darkorange'),
        (s_sqrt, f'Sqrt\nSkew={s_sqrt.skew():.3f}',     'seagreen'),
    ]):
        axes3[i][j].hist(data, bins=30, color=color, edgecolor='white', alpha=0.85)
        axes3[i][j].set_title(f'{col} — {label}', fontsize=8)
        axes3[i][j].set_ylabel('Count', fontsize=7)

plt.tight_layout()
plt.savefig('step5_4_transformations.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_4_transformations.png")


# ============================================================
# 5. CATEGORICAL COLUMNS — Value Counts + % + Bar Chart
#    Rare categories (<3%) grouped as "Other"
# ============================================================
print("\n" + "="*70)
print("  STEP 5.5 — CATEGORICAL COLUMN DISTRIBUTIONS")
print("="*70)

cat_summary_all = {}
for col in categorical_cols:
    vc   = df_cleaned[col].value_counts()
    pct  = (vc / len(df_cleaned) * 100).round(2)
    tbl  = pd.DataFrame({'Count': vc, 'Percentage%': pct})
    # Group rare (<3%) as Other
    rare_mask = tbl['Percentage%'] < 3
    n_rare    = rare_mask.sum()
    if n_rare > 0:
        other_count = tbl.loc[rare_mask, 'Count'].sum()
        other_pct   = tbl.loc[rare_mask, 'Percentage%'].sum()
        tbl_grouped = tbl.loc[~rare_mask].copy()
        tbl_grouped.loc['Other'] = [other_count, round(other_pct, 2)]
    else:
        tbl_grouped = tbl.copy()
    cat_summary_all[col] = tbl_grouped
    print(f"\n--- {col} ---")
    print(tbl_grouped.to_string())

# ── Bar Charts ───────────────────────────────────────────────
print("\nGenerating bar charts for categorical columns...")
n_cat   = len(categorical_cols)
n_cat_c = 3
n_cat_r = int(np.ceil(n_cat / n_cat_c))

fig4, axes4 = plt.subplots(n_cat_r, n_cat_c,
                            figsize=(18, n_cat_r * 4))
fig4.suptitle("Step 5.5 — Categorical Column Distributions (rare < 3% → Other)",
              fontsize=13, fontweight='bold')
axes4 = axes4.flatten()

for i, col in enumerate(categorical_cols):
    tbl = cat_summary_all[col]
    ax  = axes4[i]
    colors = sns.color_palette("pastel", len(tbl))
    ax.bar(tbl.index.astype(str), tbl['Count'], color=colors, edgecolor='grey')
    ax.set_title(col, fontsize=10, fontweight='bold')
    ax.set_xlabel('')
    ax.set_ylabel('Count', fontsize=8)
    ax.tick_params(axis='x', rotation=30, labelsize=7)
    for j, (val, cnt) in enumerate(zip(tbl.index, tbl['Count'])):
        pct = tbl.loc[val, 'Percentage%']
        ax.text(j, cnt + 1, f'{pct:.1f}%', ha='center', fontsize=6.5)

for k in range(n_cat, len(axes4)):
    axes4[k].set_visible(False)

plt.tight_layout()
plt.savefig('step5_5_categorical_bars.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_5_categorical_bars.png")


# ============================================================
# 6. TARGET VARIABLE — Attrition (Yes/No)
# ============================================================
print("\n" + "="*70)
print("  STEP 5.6 — TARGET VARIABLE: ATTRITION")
print("="*70)

attr_vc  = df_cleaned['Attrition'].value_counts()
attr_pct = (attr_vc / len(df_cleaned) * 100).round(2)
attr_tbl = pd.DataFrame({'Count': attr_vc, 'Percentage%': attr_pct})
print_table(attr_tbl, "TABLE 5 — Attrition Distribution (Target Variable)")

fig5, (ax_pie, ax_bar) = plt.subplots(1, 2, figsize=(11, 5))
fig5.suptitle("Step 5.6 — Target Variable: Attrition Distribution",
              fontsize=13, fontweight='bold')

# Pie
explode = [0.05] * len(attr_vc)
ax_pie.pie(attr_vc, labels=attr_vc.index, autopct='%1.1f%%',
           colors=['#4CAF50', '#F44336'], explode=explode,
           startangle=90, textprops={'fontsize': 11})
ax_pie.set_title('Pie Chart', fontsize=11)

# Bar
bar_colors = ['#4CAF50', '#F44336']
bars = ax_bar.bar(attr_vc.index, attr_vc.values, color=bar_colors, edgecolor='grey', width=0.5)
ax_bar.set_title('Bar Chart', fontsize=11)
ax_bar.set_ylabel('Count', fontsize=10)
ax_bar.set_xlabel('Attrition', fontsize=10)
for bar, (val, pct) in zip(bars, zip(attr_vc.values, attr_pct.values)):
    ax_bar.text(bar.get_x() + bar.get_width()/2,
                bar.get_height() + 10,
                f'{val}\n({pct}%)', ha='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('step5_6_attrition_target.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_6_attrition_target.png")


# ============================================================
# 7. ATTRITION GROUP COMPARISONS
#    Overlaid Histogram + Violin for key numeric cols vs Attrition
# ============================================================
print("\n" + "="*70)
print("  STEP 5.7 — GROUP COMPARISON vs ATTRITION (Yes vs No)")
print("="*70)

compare_cols = ['MonthlyIncome', 'Age', 'YearsAtCompany', 'JobSatisfaction']
compare_cols = [c for c in compare_cols if c in df_cleaned.columns]

fig6, axes6 = plt.subplots(len(compare_cols), 2,
                            figsize=(14, len(compare_cols) * 4))
fig6.suptitle("Step 5.7 — Overlaid Histogram & Violin: Key Variables vs Attrition",
              fontsize=13, fontweight='bold')

colors_map = {'Yes': '#F44336', 'No': '#4CAF50'}

for i, col in enumerate(compare_cols):
    ax_hist = axes6[i][0]
    ax_viol = axes6[i][1]

    for attr_val in ['Yes', 'No']:
        sub = df_cleaned[df_cleaned['Attrition'] == attr_val][col].dropna()
        ax_hist.hist(sub, bins=25, alpha=0.55,
                     label=f'Attrition={attr_val} (n={len(sub)})',
                     color=colors_map[attr_val], edgecolor='white')

    ax_hist.set_title(f'{col} — Overlaid Histogram', fontsize=10)
    ax_hist.set_xlabel(col, fontsize=9)
    ax_hist.set_ylabel('Count', fontsize=9)
    ax_hist.legend(fontsize=8)

    # Violin
    sns.violinplot(data=df_cleaned, x='Attrition', y=col,
                   palette=colors_map, ax=ax_viol, inner='box', cut=0)
    ax_viol.set_title(f'{col} — Violin Plot by Attrition', fontsize=10)
    ax_viol.set_xlabel('Attrition', fontsize=9)
    ax_viol.set_ylabel(col, fontsize=9)

plt.tight_layout()
plt.savefig('step5_7_group_comparisons.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_7_group_comparisons.png")


# ============================================================
# 8. P11 SPECIAL ANALYSIS
# ============================================================
print("\n" + "="*70)
print("  STEP 5.8 — P11 SPECIAL ANALYSIS")
print("="*70)

# ── 8a: MonthlyIncome — Right-Skewed? Mean vs Median ─────────
print("\n--- 8a: Is MonthlyIncome Right-Skewed? ---")
mi = df_cleaned['MonthlyIncome'].dropna()
mi_mean   = mi.mean()
mi_median = mi.median()
mi_skew   = mi.skew()

print(f"  Mean   MonthlyIncome : ${mi_mean:,.2f}")
print(f"  Median MonthlyIncome : ${mi_median:,.2f}")
print(f"  Skewness             : {mi_skew:.3f}")
print(f"  Skew Type            : {skew_label(mi_skew)}")
print(f"  Mean > Median?       : {'YES — confirms right skew' if mi_mean > mi_median else 'NO'}")

fig7, (ax7a, ax7b) = plt.subplots(1, 2, figsize=(13, 5))
fig7.suptitle("Step 5.8a — MonthlyIncome: Right-Skew Verification",
              fontsize=12, fontweight='bold')

ax7a.hist(mi, bins=35, color='steelblue', edgecolor='white', alpha=0.85)
ax7a.axvline(mi_mean,   color='red',   linestyle='--', lw=2, label=f'Mean = ${mi_mean:,.0f}')
ax7a.axvline(mi_median, color='green', linestyle='--', lw=2, label=f'Median = ${mi_median:,.0f}')
ax7a.set_title(f'MonthlyIncome Histogram\nSkewness = {mi_skew:.3f} ({skew_label(mi_skew)})', fontsize=10)
ax7a.set_xlabel('Monthly Income ($)', fontsize=9)
ax7a.set_ylabel('Count', fontsize=9)
ax7a.legend(fontsize=9)

# Log transformed
mi_log = np.log1p(mi)
ax7b.hist(mi_log, bins=35, color='darkorange', edgecolor='white', alpha=0.85)
ax7b.axvline(mi_log.mean(),   color='red',   linestyle='--', lw=2, label=f'Mean = {mi_log.mean():.2f}')
ax7b.axvline(mi_log.median(), color='green', linestyle='--', lw=2, label=f'Median = {mi_log.median():.2f}')
ax7b.set_title(f'MonthlyIncome — Log1p Transformed\nSkewness = {mi_log.skew():.3f}', fontsize=10)
ax7b.set_xlabel('Log(MonthlyIncome + 1)', fontsize=9)
ax7b.set_ylabel('Count', fontsize=9)
ax7b.legend(fontsize=9)

plt.tight_layout()
plt.savefig('step5_8a_monthlyincome_skew.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_8a_monthlyincome_skew.png")

# ── 8b: Age Distribution — Leavers vs Stayers ────────────────
print("\n--- 8b: Age Distribution — Leavers vs Stayers ---")
leavers  = df_cleaned[df_cleaned['Attrition'] == 'Yes']['Age'].dropna()
stayers  = df_cleaned[df_cleaned['Attrition'] == 'No']['Age'].dropna()
mean_age_leave = leavers.mean()
mean_age_stay  = stayers.mean()

print(f"  Mean Age — Leavers  (Attrition=Yes) : {mean_age_leave:.1f} years")
print(f"  Mean Age — Stayers  (Attrition=No)  : {mean_age_stay:.1f} years")
print(f"  Difference                           : {abs(mean_age_leave - mean_age_stay):.1f} years")
print(f"  {'Leavers are YOUNGER on average' if mean_age_leave < mean_age_stay else 'Leavers are OLDER on average'}")

fig8, (ax8a, ax8b) = plt.subplots(1, 2, figsize=(13, 5))
fig8.suptitle("Step 5.8b — Age Distribution: Leavers vs Stayers",
              fontsize=12, fontweight='bold')

ax8a.hist(leavers, bins=25, alpha=0.65, color='#F44336', edgecolor='white',
          label=f'Leavers (n={len(leavers)}, mean={mean_age_leave:.1f})')
ax8a.hist(stayers, bins=25, alpha=0.45, color='#4CAF50', edgecolor='white',
          label=f'Stayers (n={len(stayers)}, mean={mean_age_stay:.1f})')
ax8a.axvline(mean_age_leave, color='#F44336', linestyle='--', lw=2)
ax8a.axvline(mean_age_stay,  color='#4CAF50', linestyle='--', lw=2)
ax8a.set_title('Age — Overlaid Histogram', fontsize=10)
ax8a.set_xlabel('Age', fontsize=9)
ax8a.set_ylabel('Count', fontsize=9)
ax8a.legend(fontsize=8)

sns.violinplot(data=df_cleaned, x='Attrition', y='Age',
               palette={'Yes': '#F44336', 'No': '#4CAF50'},
               ax=ax8b, inner='box', cut=0)
ax8b.set_title('Age — Violin by Attrition', fontsize=10)
ax8b.set_xlabel('Attrition', fontsize=9)
ax8b.set_ylabel('Age', fontsize=9)

plt.tight_layout()
plt.savefig('step5_8b_age_leavers_stayers.png', bbox_inches='tight')
plt.show()
print("Chart saved: step5_8b_age_leavers_stayers.png")


# ============================================================
# FINAL HR SUMMARY (4-line plain language)
# ============================================================
print("\n" + "="*70)
print("  STEP 5 — 4-LINE HR SUMMARY")
print("="*70)
print(f"""
1. INCOME IS UNEQUAL: Monthly Income is strongly right-skewed (mean ${mi_mean:,.0f} > 
   median ${mi_median:,.0f}), meaning a small group of high earners pulls the average up — 
   most employees earn closer to the lower end of the salary range.

2. YOUNG EMPLOYEES LEAVE MORE: Employees who left (Leavers) have a mean age of 
   {mean_age_leave:.1f} years compared to {mean_age_stay:.1f} years for Stayers — roughly 
   {abs(mean_age_leave - mean_age_stay):.1f} years younger — suggesting early-career staff 
   are at higher risk of attrition.

3. ATTRITION IS IMBALANCED: Only {attr_pct.get('Yes', 0):.1f}% of employees left 
   ({attr_vc.get('Yes', 0)} out of {len(df_cleaned)}), making this an imbalanced 
   classification problem — any predictive model must account for this class imbalance.

4. MOST NUMERIC FEATURES ARE NON-NORMAL: D'Agostino tests confirm that the majority of 
   numeric variables (income, years at company, etc.) are NOT normally distributed, so 
   non-parametric tests (e.g., Mann-Whitney) should be preferred over t-tests for 
   group comparisons.
""")

print("\n[DONE]  Step 5 Distribution Analysis complete.")
print("   Charts saved: step5_1 to step5_8b PNG files in project folder.")
