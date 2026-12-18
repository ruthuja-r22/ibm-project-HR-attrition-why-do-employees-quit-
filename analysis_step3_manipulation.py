# ============================================================
# PROJECT P11 — HR ATTRITION ANALYSIS
# STEP 3 — DATA MANIPULATION (Feature Engineering + Aggregation)
# Input : cleaned_data.csv (df_cleaned, 1470 × 32)
# Output: df_final.parquet + printed tables for report
# ============================================================

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

CLEANED_FILE = 'cleaned_data.csv'
OUTPUT_FILE  = 'df_final.parquet'

# ── Load df_cleaned ──────────────────────────────────────────
df = pd.read_csv(CLEANED_FILE)

# Re-infer category columns (CSV strips dtype info)
cat_cols = [
    'Attrition', 'BusinessTravel', 'Department', 'EducationField',
    'Gender', 'JobRole', 'MaritalStatus', 'OverTime',
    'Education', 'EnvironmentSatisfaction', 'JobInvolvement', 'JobLevel',
    'JobSatisfaction', 'PerformanceRating', 'RelationshipSatisfaction',
    'StockOptionLevel', 'WorkLifeBalance',
]
for c in cat_cols:
    if c in df.columns:
        df[c] = df[c].astype('category')

print("=" * 70)
print(f"  LOADED df_cleaned: {df.shape[0]} rows × {df.shape[1]} columns")
print("=" * 70)

# ── Numeric Attrition flag (needed for aggregation) ──────────
df['Attrition_Yes'] = (df['Attrition'].astype(str) == 'Yes').astype(int)

# ── Ordinal satisfaction scores (numeric for aggregation) ────
# JobSatisfaction/WorkLifeBalance were mapped to "1-Low" etc.
def extract_num(series):
    """Extract leading integer from labels like '1-Low', '2-Medium'."""
    return series.astype(str).str.extract(r'^(\d+)')[0].astype(float)

df['JobSat_Num']  = extract_num(df['JobSatisfaction'])
df['EnvSat_Num']  = extract_num(df['EnvironmentSatisfaction'])
df['WLB_Num']     = extract_num(df['WorkLifeBalance'])

# ============================================================
# STEP 3.1 — DERIVED FEATURES
# ============================================================
print("\n-- STEP 3.1: Derived Features --------------------------------------")

# (a) Income per year at company (productivity proxy)
df['IncomePerYearAtCompany'] = np.where(
    df['YearsAtCompany'] > 0,
    (df['MonthlyIncome'] / df['YearsAtCompany']).round(2),
    df['MonthlyIncome'].astype(float)   # employees < 1 yr → keep raw income
)

# (b) External experience before joining (years worked elsewhere)
df['ExternalExperience'] = (df['TotalWorkingYears'] - df['YearsAtCompany']).clip(lower=0)

# (c) IsManager flag
manager_roles = {'Manager', 'Research Director', 'Manufacturing Director'}
df['IsManager'] = df['JobRole'].astype(str).isin(manager_roles).astype(int)

# (d) LowSatisfaction flag (JobSatisfaction numeric <= 2)
df['LowSatisfaction'] = (df['JobSat_Num'] <= 2).astype(int)

# (e) HighOvertime_LowWLB — works OT AND poor work-life balance
df['HighOT_LowWLB'] = (
    (df['OverTime'].astype(str) == 'Yes') &
    (df['WLB_Num'] <= 2)
).astype(int)

print(f"  IncomePerYearAtCompany : min={df['IncomePerYearAtCompany'].min():.0f}  "
      f"median={df['IncomePerYearAtCompany'].median():.0f}  "
      f"max={df['IncomePerYearAtCompany'].max():.0f}")
print(f"  ExternalExperience     : min={df['ExternalExperience'].min()}  "
      f"median={df['ExternalExperience'].median()}  "
      f"max={df['ExternalExperience'].max()}")
print(f"  IsManager              : {df['IsManager'].sum()} managers "
      f"({df['IsManager'].mean()*100:.1f}%)")
print(f"  LowSatisfaction        : {df['LowSatisfaction'].sum()} employees "
      f"({df['LowSatisfaction'].mean()*100:.1f}%)")
print(f"  HighOT_LowWLB          : {df['HighOT_LowWLB'].sum()} employees "
      f"({df['HighOT_LowWLB'].mean()*100:.1f}%)")

# ============================================================
# STEP 3.2 — DATE PARTS (skip — no date columns in this dataset)
# ============================================================
print("\n-- STEP 3.2: Date Parts --------------------------------------------")
date_cols = [c for c in df.columns if df[c].dtype == 'datetime64[ns]']
if date_cols:
    for c in date_cols:
        df[f'{c}_Year']    = df[c].dt.year
        df[f'{c}_Month']   = df[c].dt.month
        df[f'{c}_Weekday'] = df[c].dt.day_name()
        print(f"  {c}: Year, Month, Weekday extracted.")
else:
    print("  No datetime columns found in df_cleaned — Step 3.2 SKIPPED.")

# ============================================================
# STEP 3.3 — BINNING
# ============================================================
print("\n-- STEP 3.3: Binning -----------------------------------------------")

# (a) IncomeBand
income_bins   = [0, 3000, 6000, 10000, float('inf')]
income_labels = ['Low (<$3K)', 'Medium ($3K–$6K)', 'High ($6K–$10K)', 'Very High (>$10K)']
df['IncomeBand'] = pd.cut(
    df['MonthlyIncome'],
    bins=income_bins, labels=income_labels, right=True
)

# (b) AgeBand
age_bins   = [17, 25, 35, 45, 100]
age_labels = ['18–25', '26–35', '36–45', '46+']
df['AgeBand'] = pd.cut(
    df['Age'],
    bins=age_bins, labels=age_labels, right=True
)

# (c) TenureBand (YearsAtCompany)
tenure_bins   = [-1, 2, 5, 100]
tenure_labels = ['0–2 yrs', '3–5 yrs', '6+ yrs']
df['TenureBand'] = pd.cut(
    df['YearsAtCompany'],
    bins=tenure_bins, labels=tenure_labels, right=True
)

for band_col in ['IncomeBand', 'AgeBand', 'TenureBand']:
    print(f"\n  {band_col} distribution:")
    vc = df[band_col].value_counts(sort=False)
    for lbl, cnt in vc.items():
        print(f"    {str(lbl):<22}: {cnt:>5} ({cnt/len(df)*100:.1f}%)")

# ============================================================
# STEP 3.4 — GROUPBY + AGGREGATION
# ============================================================
print("\n-- STEP 3.4: GroupBy + Aggregation ---------------------------------")

def agg_table(groupby_col, label):
    """Standard aggregation: count, attrition rate, mean + median income."""
    tbl = df.groupby(groupby_col, observed=True).agg(
        Count        = ('Attrition_Yes', 'count'),
        AttritionRate= ('Attrition_Yes', 'mean'),
        MeanIncome   = ('MonthlyIncome', 'mean'),
        MedianIncome = ('MonthlyIncome', 'median'),
    ).reset_index()
    tbl['AttritionRate'] = (tbl['AttritionRate'] * 100).round(1)
    tbl['MeanIncome']    = tbl['MeanIncome'].round(0).astype(int)
    tbl = tbl.sort_values('AttritionRate', ascending=False)
    print(f"\n  Attrition by {label}:")
    print(tbl.to_string(index=False))
    return tbl

agg_dept      = agg_table('Department',  'Department')
agg_jobrole   = agg_table('JobRole',     'JobRole')
agg_overtime  = agg_table('OverTime',    'OverTime')
agg_incomeband= agg_table('IncomeBand',  'IncomeBand')
agg_ageband   = agg_table('AgeBand',     'AgeBand')

# ============================================================
# STEP 3.5 — PIVOT TABLES
# ============================================================
print("\n-- STEP 3.5: Pivot Tables ------------------------------------------")

# Pivot 1: Department × OverTime → AttritionRate
pivot1 = df.pivot_table(
    values='Attrition_Yes',
    index='Department',
    columns='OverTime',
    aggfunc='mean',
    observed=True
).round(3) * 100
pivot1.columns = [f'OT_{c}' for c in pivot1.columns]
pivot1 = pivot1.round(1)
print("\n  Pivot 1 — AttritionRate%  (Department × OverTime):")
print(pivot1.to_string())

# Pivot 2: JobRole × IncomeBand → AttritionRate
pivot2 = df.pivot_table(
    values='Attrition_Yes',
    index='JobRole',
    columns='IncomeBand',
    aggfunc='mean',
    observed=True
).round(3) * 100
pivot2 = pivot2.round(1)
print("\n  Pivot 2 — AttritionRate%  (JobRole × IncomeBand):")
print(pivot2.to_string())

# ============================================================
# STEP 3.6 — SATISFACTION SUMMARY
# ============================================================
print("\n-- STEP 3.6: Satisfaction Summary ----------------------------------")

sat_by_attrition = df.groupby('Attrition', observed=True).agg(
    Count         = ('Attrition_Yes', 'count'),
    JobSat_Mean   = ('JobSat_Num',  'mean'),
    EnvSat_Mean   = ('EnvSat_Num',  'mean'),
    WLB_Mean      = ('WLB_Num',     'mean'),
).round(2).reset_index()
print("\n  Satisfaction by Attrition:")
print(sat_by_attrition.to_string(index=False))

sat_by_dept = df.groupby('Department', observed=True).agg(
    Count         = ('Attrition_Yes', 'count'),
    AttritionRate = ('Attrition_Yes', 'mean'),
    JobSat_Mean   = ('JobSat_Num',  'mean'),
    EnvSat_Mean   = ('EnvSat_Num',  'mean'),
    WLB_Mean      = ('WLB_Num',     'mean'),
).round(2).reset_index()
sat_by_dept['AttritionRate'] = (sat_by_dept['AttritionRate'] * 100).round(1)
print("\n  Satisfaction by Department:")
print(sat_by_dept.to_string(index=False))

sat_by_attrition_dept = df.groupby(['Department', 'Attrition'], observed=True).agg(
    Count       = ('Attrition_Yes', 'count'),
    JobSat_Mean = ('JobSat_Num', 'mean'),
    EnvSat_Mean = ('EnvSat_Num', 'mean'),
    WLB_Mean    = ('WLB_Num',    'mean'),
).round(2).reset_index()
print("\n  Satisfaction by Department × Attrition:")
print(sat_by_attrition_dept.to_string(index=False))

# ============================================================
# STEP 3.7 — MERGE (skip — no extra file found)
# ============================================================
print("\n-- STEP 3.7: External Merge ----------------------------------------")
import os
extra_files = [f for f in os.listdir('.') if f.endswith('.csv') and
               f not in ('WA_Fn-UseC_-HR-Employee-Attrition.csv', 'cleaned_data.csv')]
if extra_files:
    print(f"  Found extra CSV(s): {extra_files}")
    for ef in extra_files:
        try:
            df_extra = pd.read_csv(ef)
            if 'EmployeeNumber' in df_extra.columns:
                df = df.merge(df_extra, on='EmployeeNumber', how='left')
                print(f"  Merged {ef} on EmployeeNumber → shape now {df.shape}")
            else:
                print(f"  {ef} has no EmployeeNumber column — skipped.")
        except Exception as e:
            print(f"  Could not merge {ef}: {e}")
else:
    print("  No extra CSV files found — Step 3.7 SKIPPED.")

# ============================================================
# STEP 3.8 — SAVE df_final AS PARQUET
# ============================================================
print("\n-- STEP 3.8: Save df_final -----------------------------------------")

# Drop helper numeric cols before saving (optional — keep for modelling)
df_final = df.copy()
df_final.to_parquet(OUTPUT_FILE, index=False)
print(f"  Saved: {OUTPUT_FILE}  ({df_final.shape[0]} rows × {df_final.shape[1]} cols)")

# ============================================================
# SUMMARY TABLE — NEW COLUMNS ADDED
# ============================================================
print("\n" + "=" * 70)
print("  STEP 3 SUMMARY — New Columns Added")
print("=" * 70)
new_cols = [
    'IncomePerYearAtCompany', 'ExternalExperience', 'IsManager',
    'LowSatisfaction', 'HighOT_LowWLB',
    'IncomeBand', 'AgeBand', 'TenureBand',
    'Attrition_Yes', 'JobSat_Num', 'EnvSat_Num', 'WLB_Num',
]
summary_rows = []
for c in new_cols:
    if c in df_final.columns:
        s = df_final[c]
        if str(s.dtype) in ('int64', 'int32', 'int16', 'float64', 'float32'):
            desc = f"min={s.min():.0f}  median={s.median():.0f}  max={s.max():.0f}"
        else:
            desc = str(s.value_counts(sort=False, normalize=True).round(2).to_dict())[:80]
        summary_rows.append({'Column': c, 'Dtype': str(s.dtype), 'Description': desc})
print(pd.DataFrame(summary_rows).to_string(index=False))

# ============================================================
# KEY INSIGHTS
# ============================================================
print("\n" + "=" * 70)
print("  KEY INSIGHTS FROM STEP 3 MANIPULATION")
print("=" * 70)

# Insight 1: LowSatisfaction attrition rate
ls_rate  = df_final[df_final['LowSatisfaction']==1]['Attrition_Yes'].mean() * 100
hls_rate = df_final[df_final['LowSatisfaction']==0]['Attrition_Yes'].mean() * 100
print(f"\n  [1] LowSatisfaction employees leave at {ls_rate:.1f}%  vs  "
      f"{hls_rate:.1f}% for satisfied employees "
      f"({ls_rate/hls_rate:.1f}× higher risk).")

# Insight 2: HighOT_LowWLB attrition rate
hot_rate  = df_final[df_final['HighOT_LowWLB']==1]['Attrition_Yes'].mean() * 100
nhot_rate = df_final[df_final['HighOT_LowWLB']==0]['Attrition_Yes'].mean() * 100
n_hot     = df_final['HighOT_LowWLB'].sum()
print(f"\n  [2] HighOT+LowWLB employees ({n_hot} people, "
      f"{n_hot/len(df_final)*100:.1f}% of workforce) leave at "
      f"{hot_rate:.1f}%  vs  {nhot_rate:.1f}% otherwise "
      f"({hot_rate/nhot_rate:.1f}× higher risk).")

# Insight 3: IncomeBand attrition
low_band_rate  = df_final[df_final['IncomeBand'].astype(str)=='Low (<$3K)']['Attrition_Yes'].mean() * 100
high_band_rate = df_final[df_final['IncomeBand'].astype(str)=='Very High (>$10K)']['Attrition_Yes'].mean() * 100
print(f"\n  [3] Low Income band (<$3K/mo) attrition: {low_band_rate:.1f}%  vs  "
      f"Very High (>$10K): {high_band_rate:.1f}%  "
      f"({low_band_rate/high_band_rate:.1f}× gap).")

print("\n[DONE] Step 3 Manipulation complete. df_final saved to:", OUTPUT_FILE)
