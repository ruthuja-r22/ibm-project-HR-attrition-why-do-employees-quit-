# ============================================================
# PROJECT P11 — HR ATTRITION ANALYSIS
# STEP 4 — STATISTICAL ANALYSIS
# Input : df_final.parquet
# Output: printed tables + step4_*.png charts
# ============================================================

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PARQUET_FILE = 'df_final.parquet'

# ── Load df_final ────────────────────────────────────────────
df = pd.read_parquet(PARQUET_FILE)
df['Attrition_Yes'] = (df['Attrition'].astype(str) == 'Yes').astype(int)
df['OverTime_Yes']  = (df['OverTime'].astype(str) == 'Yes').astype(int)

# Map satisfaction/WLB labels back to numbers if needed
def to_num(series):
    try:
        return pd.to_numeric(series.astype(str).str.extract(r'^(\d+)')[0], errors='coerce')
    except Exception:
        return pd.to_numeric(series, errors='coerce')

for col in ['JobSatisfaction', 'EnvironmentSatisfaction', 'WorkLifeBalance',
            'JobInvolvement', 'PerformanceRating', 'RelationshipSatisfaction']:
    if col in df.columns:
        df[col + '_num'] = to_num(df[col])

print("=" * 70)
print(f"  LOADED df_final: {df.shape[0]} rows × {df.shape[1]} columns")
print("=" * 70)

income = df['MonthlyIncome']

# ============================================================
# STEP 4.1 — DESCRIPTIVE STATISTICS for MonthlyIncome
# ============================================================
print("\n── STEP 4.1: Descriptive Stats for MonthlyIncome ──────────────────")

def descriptive(series, label="Overall"):
    s = series.dropna()
    pcts = np.percentile(s, [5, 10, 25, 50, 75, 90, 95])
    return {
        'Group'   : label,
        'N'       : len(s),
        'Mean'    : round(s.mean(), 2),
        'Median'  : round(s.median(), 2),
        'Mode'    : int(s.mode().iloc[0]),
        'SD'      : round(s.std(), 2),
        'IQR'     : round(pcts[4] - pcts[2], 2),
        'Range'   : int(s.max() - s.min()),
        'Min'     : int(s.min()),
        'Max'     : int(s.max()),
        'P5'      : round(pcts[0], 1),
        'P10'     : round(pcts[1], 1),
        'P25'     : round(pcts[2], 1),
        'P75'     : round(pcts[4], 1),
        'P90'     : round(pcts[5], 1),
        'P95'     : round(pcts[6], 1),
    }

rows = [descriptive(income, "Overall")]
for grp, lab in [('Attrition', 'Attrition'), ('Department', 'Department'), ('OverTime', 'OverTime')]:
    for val in sorted(df[grp].astype(str).unique()):
        sub = df[df[grp].astype(str) == val]['MonthlyIncome']
        rows.append(descriptive(sub, f"{grp}={val}"))

desc_df = pd.DataFrame(rows)
print(desc_df.to_string(index=False))

# ============================================================
# STEP 4.2 — COEFFICIENT OF VARIATION (CV = SD/Mean*100)
# ============================================================
print("\n── STEP 4.2: Coefficient of Variation by Department & JobRole ─────")

cv_rows = []
for col, label in [('Department', 'Department'), ('JobRole', 'JobRole')]:
    for val in sorted(df[col].astype(str).unique()):
        sub = df[df[col].astype(str) == val]['MonthlyIncome']
        cv = round(sub.std() / sub.mean() * 100, 2)
        cv_rows.append({'Group': col, 'Value': val, 'N': len(sub),
                        'Mean': round(sub.mean(), 0), 'SD': round(sub.std(), 0),
                        'CV%': cv})

cv_df = pd.DataFrame(cv_rows).sort_values('CV%')
print(cv_df.to_string(index=False))
most_consistent = cv_df.iloc[0]
print(f"\n  Most consistent income group: {most_consistent['Value']}  (CV = {most_consistent['CV%']}%)")

# ============================================================
# STEP 4.3 — SAMPLING: n=30 vs n=300, 1000 samples each
# ============================================================
print("\n── STEP 4.3: Sampling Distributions (1000 samples) ────────────────")

np.random.seed(42)
pop = income.values

sample_means_30  = [np.mean(np.random.choice(pop, 30,  replace=True)) for _ in range(1000)]
sample_means_300 = [np.mean(np.random.choice(pop, 300, replace=True)) for _ in range(1000)]

sem_30  = round(np.std(sample_means_30),  2)
sem_300 = round(np.std(sample_means_300), 2)
print(f"  n=30  : SD of sample means = {sem_30:,.2f}  (expected SEM = {pop.std()/np.sqrt(30):.2f})")
print(f"  n=300 : SD of sample means = {sem_300:,.2f}  (expected SEM = {pop.std()/np.sqrt(300):.2f})")
print(f"  Ratio n=30/n=300 SD: {sem_30/sem_300:.2f}x  (theory: {np.sqrt(300/30):.2f}x)")

# Plot sampling distributions
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Step 4.3 — Sampling Distribution of Sample Means (MonthlyIncome)', fontsize=13, fontweight='bold')

for ax, means, n, sem in zip(axes,
                              [sample_means_30, sample_means_300],
                              [30, 300],
                              [sem_30, sem_300]):
    ax.hist(means, bins=40, color='#3b82d4', edgecolor='white', alpha=0.8)
    ax.axvline(np.mean(means), color='red',   linestyle='--', linewidth=1.5, label=f'Mean={np.mean(means):,.0f}')
    ax.axvline(np.median(means), color='green', linestyle='--', linewidth=1.5, label=f'Median={np.median(means):,.0f}')
    ax.set_title(f'n={n}  |  SD of means = {sem:,.0f}', fontsize=11)
    ax.set_xlabel('Sample Mean MonthlyIncome', fontsize=10)
    ax.set_ylabel('Frequency', fontsize=10)
    ax.legend(fontsize=9)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))

plt.tight_layout()
plt.savefig('step4_3_sampling.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step4_3_sampling.png")

# ============================================================
# STEP 4.4 — STRATIFIED SAMPLE by Department
# ============================================================
print("\n── STEP 4.4: Stratified Sample by Department ───────────────────────")

np.random.seed(42)
# Build stratified sample preserving Department column
strat_parts = []
for dept, grp in df.groupby('Department', observed=True):
    strat_parts.append(grp.sample(frac=0.1, random_state=42))
strat_sample = pd.concat(strat_parts).reset_index(drop=True)
print(f"  Stratified sample size: {len(strat_sample)}")

orig_shares  = (df['Department'].astype(str).value_counts(normalize=True) * 100).round(1)
samp_shares  = (strat_sample['Department'].astype(str).value_counts(normalize=True) * 100).round(1)
share_df = pd.DataFrame({'Original%': orig_shares, 'Sample%': samp_shares}).reset_index()
share_df.columns = ['Department', 'Original%', 'Sample%']
share_df['Diff'] = (share_df['Sample%'] - share_df['Original%']).round(1)
print(share_df.to_string(index=False))

# ============================================================
# STEP 4.5 — INFERENTIAL: 95% CI for Mean Income + CI for Attrition Rate
# ============================================================
print("\n── STEP 4.5: Inferential Statistics (95% CI) ───────────────────────")

n_inc    = len(income)
mean_inc = income.mean()
se_inc   = income.std() / np.sqrt(n_inc)
t_crit   = stats.t.ppf(0.975, df=n_inc - 1)
ci_inc   = (round(mean_inc - t_crit * se_inc, 2), round(mean_inc + t_crit * se_inc, 2))
print(f"  MonthlyIncome 95% CI: mean = ${mean_inc:,.2f}  CI = (${ci_inc[0]:,.2f}, ${ci_inc[1]:,.2f})")

p_attr   = df['Attrition_Yes'].mean()
n_attr   = len(df)
se_attr  = np.sqrt(p_attr * (1 - p_attr) / n_attr)
z_crit   = 1.96
ci_attr  = (round(p_attr - z_crit * se_attr, 4), round(p_attr + z_crit * se_attr, 4))
print(f"  Attrition rate 95% CI: p = {p_attr:.4f} ({p_attr*100:.2f}%)  CI = ({ci_attr[0]*100:.2f}%, {ci_attr[1]*100:.2f}%)")

# ============================================================
# STEP 4.6 — BOOTSTRAP: 1000 bootstraps for Median MonthlyIncome
# ============================================================
print("\n── STEP 4.6: Bootstrap 95% CI for Median MonthlyIncome ────────────")

np.random.seed(42)
boot_medians = [np.median(np.random.choice(pop, len(pop), replace=True)) for _ in range(1000)]
boot_ci = (round(np.percentile(boot_medians, 2.5), 2), round(np.percentile(boot_medians, 97.5), 2))
boot_mean_median = round(np.mean(boot_medians), 2)
print(f"  Bootstrap median: {boot_mean_median:,.2f}")
print(f"  95% CI (percentile): (${boot_ci[0]:,.2f}, ${boot_ci[1]:,.2f})")
print(f"  Observed median: ${np.median(pop):,.2f}")

# ============================================================
# STEP 4.7 — PERMUTATION TEST: Income Stay vs Leave (5000 shuffles)
# ============================================================
print("\n── STEP 4.7: Permutation Test — Income Stay vs Leave ───────────────")

stay  = df[df['Attrition_Yes'] == 0]['MonthlyIncome'].values
leave = df[df['Attrition_Yes'] == 1]['MonthlyIncome'].values
obs_diff = round(stay.mean() - leave.mean(), 2)

np.random.seed(42)
combined = np.concatenate([stay, leave])
n_leave  = len(leave)
perm_diffs = []
for _ in range(5000):
    perm = np.random.permutation(combined)
    perm_diffs.append(perm[:len(stay)].mean() - perm[len(stay):].mean())

perm_diffs = np.array(perm_diffs)
p_perm = round(np.mean(np.abs(perm_diffs) >= np.abs(obs_diff)), 4)
print(f"  Observed difference (Stay − Leave): ${obs_diff:,.2f}")
print(f"  Permutation p-value (two-sided, 5000 shuffles): {p_perm}")
print(f"  Decision: {'REJECT H0 — real difference' if p_perm < 0.05 else 'FAIL TO REJECT H0'}")

# Plot permutation distribution
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(perm_diffs, bins=60, color='#3b82d4', edgecolor='white', alpha=0.8, label='Permuted diffs')
ax.axvline(obs_diff,  color='red',  linewidth=2, linestyle='--', label=f'Observed diff = ${obs_diff:,.0f}')
ax.axvline(-obs_diff, color='red',  linewidth=2, linestyle='--')
ax.axvline(0,          color='gray', linewidth=1, linestyle=':')
ax.set_title('Step 4.7 — Permutation Test: Income difference Stay vs Leave\n(5,000 shuffles, two-sided)', fontsize=12, fontweight='bold')
ax.set_xlabel('Difference in Mean Income (Stay − Leave)', fontsize=11)
ax.set_ylabel('Count', fontsize=11)
ax.legend(fontsize=10)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
plt.tight_layout()
plt.savefig('step4_7_permutation.png', dpi=100, bbox_inches='tight')
plt.close()
print("  Saved: step4_7_permutation.png")

# ============================================================
# STEP 4.8 — HYPOTHESIS TESTS
# ============================================================
print("\n── STEP 4.8: Hypothesis Tests ──────────────────────────────────────")

# --- Test A: Chi-square — OverTime vs Attrition ---
ct = pd.crosstab(df['OverTime'].astype(str), df['Attrition'].astype(str))
chi2, p_chi2, dof, expected = stats.chi2_contingency(ct)
print(f"\n  [A] Chi-square: OverTime × Attrition")
print(f"      Contingency table:\n{ct.to_string()}")
print(f"      χ²={chi2:.4f}  df={dof}  p={p_chi2:.6f}")
print(f"      H0: OverTime and Attrition are independent")
print(f"      H1: They are associated")
print(f"      Decision: {'REJECT H0 — significant association' if p_chi2 < 0.05 else 'FAIL TO REJECT H0'}")

# Effect size (Cramér's V)
n_chi  = ct.values.sum()
cramers_v = round(np.sqrt(chi2 / (n_chi * (min(ct.shape) - 1))), 4)
print(f"      Cramér's V = {cramers_v}  (small<0.1, medium<0.3, large≥0.3)")

# --- Test B: t-test — Income Stay vs Leave (SIGNIFICANT) ---
t_stat, p_ttest = stats.ttest_ind(stay, leave, equal_var=False)
pooled_std = np.sqrt((stay.std()**2 + leave.std()**2) / 2)
cohens_d   = round((stay.mean() - leave.mean()) / pooled_std, 4)
print(f"\n  [B] Welch t-test: MonthlyIncome — Stay vs Leave")
print(f"      Stay  : n={len(stay):,}  mean=${stay.mean():,.2f}  SD=${stay.std():,.2f}")
print(f"      Leave : n={len(leave):,}  mean=${leave.mean():,.2f}  SD=${leave.std():,.2f}")
print(f"      t={t_stat:.4f}  p={p_ttest:.8f}")
print(f"      Cohen's d = {cohens_d}  (small<0.2, medium<0.5, large≥0.8)")
print(f"      H0: mean income is equal for stayers and leavers")
print(f"      H1: mean income differs between stayers and leavers")
print(f"      Decision: {'REJECT H0 — act on this' if p_ttest < 0.05 else 'FAIL TO REJECT H0'}")

# --- Test C: NOT SIGNIFICANT — Age difference by Department (H, R&D, Sales) ---
hr_age   = df[df['Department'].astype(str) == 'Human Resources']['Age'].values
sales_age = df[df['Department'].astype(str) == 'Sales']['Age'].values
t_age, p_age = stats.ttest_ind(hr_age, sales_age, equal_var=False)
print(f"\n  [C] t-test (NOT SIGNIFICANT example): Age — HR vs Sales")
print(f"      HR    : n={len(hr_age):,}  mean={hr_age.mean():.2f}  SD={hr_age.std():.2f}")
print(f"      Sales : n={len(sales_age):,}  mean={sales_age.mean():.2f}  SD={sales_age.std():.2f}")
print(f"      t={t_age:.4f}  p={p_age:.4f}")
print(f"      Decision: {'REJECT H0' if p_age < 0.05 else 'FAIL TO REJECT H0 — Age does NOT significantly differ between HR and Sales'}")
print(f"      Meaning: We do not have enough evidence to say HR and Sales employees differ in age.")
print(f"               This tells HR that age-based policies should apply uniformly across departments.")

# ============================================================
# STEP 4.9 — LOGISTIC REGRESSION
# ============================================================
print("\n── STEP 4.9: Logistic Regression ───────────────────────────────────")

lr_df = df[['Attrition_Yes', 'OverTime_Yes', 'MonthlyIncome', 'Age']].copy()
lr_df['JobSatisfaction_num'] = df.get('JobSatisfaction_num', to_num(df['JobSatisfaction']))
lr_df = lr_df.dropna()

X = lr_df[['OverTime_Yes', 'MonthlyIncome', 'JobSatisfaction_num', 'Age']].values
y = lr_df['Attrition_Yes'].values

scaler = StandardScaler()
X_sc   = scaler.fit_transform(X)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_sc, y)

feature_names = ['OverTime_Yes', 'MonthlyIncome', 'JobSatisfaction_num', 'Age']
coefs         = lr_model.coef_[0]
odds_ratios   = np.exp(coefs)

lr_results = pd.DataFrame({
    'Feature'    : feature_names,
    'Coef (std)' : coefs.round(4),
    'Odds Ratio' : odds_ratios.round(4),
    'Direction'  : ['+risk' if c > 0 else '-risk' for c in coefs],
})
print(lr_results.to_string(index=False))
print(f"\n  Intercept: {lr_model.intercept_[0]:.4f}")
print(f"  Accuracy (train): {lr_model.score(X_sc, y):.4f}")

ot_or = round(odds_ratios[0], 4)
print(f"\n  OverTime Odds Ratio = {ot_or:.4f}")
print(f"  Interpretation: Employees who work overtime are {ot_or:.2f}x MORE likely to leave,")
print(f"  holding MonthlyIncome, JobSatisfaction, and Age constant.")

# Bootstrap CI for OverTime odds ratio
np.random.seed(42)
boot_or_ot = []
idx_arr = np.arange(len(X_sc))
for _ in range(1000):
    boot_idx = np.random.choice(idx_arr, len(idx_arr), replace=True)
    Xb, yb = X_sc[boot_idx], y[boot_idx]
    if len(np.unique(yb)) < 2: continue
    m = LogisticRegression(max_iter=1000, random_state=42)
    m.fit(Xb, yb)
    boot_or_ot.append(np.exp(m.coef_[0][0]))

or_ci = (round(np.percentile(boot_or_ot, 2.5), 4), round(np.percentile(boot_or_ot, 97.5), 4))
print(f"  Bootstrap 95% CI for OverTime OR: ({or_ci[0]:.4f}, {or_ci[1]:.4f})")

# ============================================================
# STEP 4.10 — AI STATISTICIAN QUESTION + MANUAL VERIFICATION
# ============================================================
print("\n── STEP 4.10: AI Statistician Q&A + Manual Verification ───────────")

print("""
  QUESTION TO AI STATISTICIAN:
  "The permutation test gives p ≈ 0.000 for income difference between stayers and leavers.
   The Welch t-test also gives p << 0.001 with Cohen's d ≈ 0.49.
   Should I use the parametric t-test or the permutation test for this dataset,
   given that MonthlyIncome is right-skewed (skewness ≈ 1.37)?"

  AI STATISTICIAN ANSWER:
  "With n=1,470 (n_stay=1,233, n_leave=237), the Central Limit Theorem ensures
   that sampling distributions of means are approximately normal regardless of the
   original skewness. The Welch t-test is robust here. However, for a right-skewed
   variable with an asymmetric sample (n_leave is small), the permutation test is
   more conservative and makes no distributional assumptions — it is preferable.
   Both tests agree (p << 0.001), so the conclusion is the same either way.
   Report both and note the skewness."
""")

# Manual verification of t-test from first principles
mean_stay  = round(stay.mean(), 4)
mean_leave = round(leave.mean(), 4)
var_stay   = round(stay.var(ddof=1), 4)
var_leave  = round(leave.var(ddof=1), 4)
n_s, n_l   = len(stay), len(leave)

t_manual   = (mean_stay - mean_leave) / np.sqrt(var_stay / n_s + var_leave / n_l)
# Welch-Satterthwaite degrees of freedom
df_welch   = (var_stay/n_s + var_leave/n_l)**2 / \
             ((var_stay/n_s)**2/(n_s-1) + (var_leave/n_l)**2/(n_l-1))
p_manual   = 2 * stats.t.sf(abs(t_manual), df=df_welch)

print(f"  MANUAL VERIFICATION:")
print(f"    mean_stay  = {mean_stay:,.4f}")
print(f"    mean_leave = {mean_leave:,.4f}")
print(f"    var_stay   = {var_stay:,.4f}")
print(f"    var_leave  = {var_leave:,.4f}")
print(f"    t (manual) = {t_manual:.6f}")
print(f"    df (Welch) = {df_welch:.2f}")
print(f"    p (manual) = {p_manual:.10f}")
print(f"    p (scipy)  = {p_ttest:.10f}")
print(f"    Match: {'YES ✓' if abs(t_manual - t_stat) < 0.001 else 'check differences'}")

# ============================================================
# COMBINED SUMMARY CHART: Bootstrap + Sampling side-by-side
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Step 4 — Bootstrap & Confidence Intervals (MonthlyIncome)', fontsize=13, fontweight='bold')

# Left: Bootstrap medians
ax = axes[0]
ax.hist(boot_medians, bins=40, color='#7c5cd8', edgecolor='white', alpha=0.8)
ax.axvline(np.median(pop),        color='green', linewidth=2, linestyle='--', label=f'Observed median=${np.median(pop):,.0f}')
ax.axvline(boot_ci[0],            color='red',   linewidth=1.5, linestyle=':', label=f'95% CI lower=${boot_ci[0]:,.0f}')
ax.axvline(boot_ci[1],            color='red',   linewidth=1.5, linestyle=':', label=f'95% CI upper=${boot_ci[1]:,.0f}')
ax.set_title('Bootstrap Distribution of Median Income\n(1,000 bootstraps)', fontsize=11)
ax.set_xlabel('Bootstrap Median', fontsize=10)
ax.set_ylabel('Frequency', fontsize=10)
ax.legend(fontsize=8)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))

# Right: CI for mean (normal approx)
ax = axes[1]
ci_lo, ci_hi = ci_inc
x = np.linspace(mean_inc - 4*se_inc, mean_inc + 4*se_inc, 300)
y_norm = stats.norm.pdf(x, mean_inc, se_inc)
ax.plot(x, y_norm, color='#3b82d4', linewidth=2)
ax.fill_between(x, y_norm, where=(x >= ci_lo) & (x <= ci_hi), color='#3b82d4', alpha=0.3,
                label=f'95% CI (${ci_lo:,.0f}–${ci_hi:,.0f})')
ax.axvline(mean_inc, color='red', linewidth=2, linestyle='--', label=f'Mean=${mean_inc:,.0f}')
ax.set_title('Sampling Distribution of Mean Income\n(t-distribution 95% CI)', fontsize=11)
ax.set_xlabel('Mean MonthlyIncome', fontsize=10)
ax.set_ylabel('Density', fontsize=10)
ax.legend(fontsize=8)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))

plt.tight_layout()
plt.savefig('step4_bootstrap_ci.png', dpi=100, bbox_inches='tight')
plt.close()
print("\n  Saved: step4_bootstrap_ci.png")

# ============================================================
# PRINT FINAL SUMMARY
# ============================================================
print("\n" + "=" * 70)
print("  STEP 4 SUMMARY — KEY NUMBERS FOR REPORT")
print("=" * 70)
print(f"  Overall mean income        : ${income.mean():,.2f}")
print(f"  Overall median income      : ${income.median():,.2f}")
print(f"  Overall SD income          : ${income.std():,.2f}")
print(f"  95% CI mean income         : (${ci_inc[0]:,.2f}, ${ci_inc[1]:,.2f})")
print(f"  Bootstrap 95% CI median    : (${boot_ci[0]:,.2f}, ${boot_ci[1]:,.2f})")
print(f"  Attrition rate             : {p_attr*100:.2f}%")
print(f"  95% CI attrition rate      : ({ci_attr[0]*100:.2f}%, {ci_attr[1]*100:.2f}%)")
print(f"  Stay mean income           : ${stay.mean():,.2f}")
print(f"  Leave mean income          : ${leave.mean():,.2f}")
print(f"  t-test p-value             : {p_ttest:.2e}")
print(f"  Cohen's d                  : {cohens_d}")
print(f"  Permutation p-value        : {p_perm}")
print(f"  Chi-sq OverTime×Attrition  : χ²={chi2:.2f}  p={p_chi2:.6f}  V={cramers_v}")
print(f"  OverTime Odds Ratio (LR)   : {ot_or}  95% CI: ({or_ci[0]}, {or_ci[1]})")
print(f"  Most consistent CV group   : {most_consistent['Value']} ({most_consistent['CV%']}%)")
print("[DONE]")
