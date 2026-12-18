# ============================================================
# PROJECT P11 — HR ATTRITION ANALYSIS
# DATA CLEANING — Full Pipeline
# Dataset: WA_Fn-UseC_-HR-Employee-Attrition.csv (1470 × 35)
# Output : cleaned_data.csv (df_cleaned)
# ============================================================

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

RAW_FILE     = 'WA_Fn-UseC_-HR-Employee-Attrition.csv'
CLEANED_FILE = 'cleaned_data.csv'

# ── Cleaning log accumulator ─────────────────────────────────
log = []   # each entry: {Step, Problem, Fix, Rows_Affected}

def log_step(step, problem, fix, rows):
    log.append({'Step': step, 'Problem': problem, 'Fix': fix, 'Rows Affected': rows})
    print(f"  [{step}] {problem} --> {fix}  ({rows} rows)")

# ============================================================
# LOAD RAW DATA
# ============================================================
df = pd.read_csv(RAW_FILE)
print("=" * 70)
print(f"  LOADED: {df.shape[0]} rows × {df.shape[1]} columns")
print("=" * 70)

# Snapshot for Before/After comparison
before = {
    'Rows'          : df.shape[0],
    'Columns'       : df.shape[1],
    'Missing Values': int(df.isnull().sum().sum()),
    'Exact Dups'    : int(df.duplicated().sum()),
    'Object Cols'   : len(df.select_dtypes(include='object').columns),
    'Constant Cols' : int(sum(df[c].nunique() == 1 for c in df.columns)),
}

# ============================================================
# STEP 1 — FIX DTYPES
# ============================================================
print("\n-- STEP 1: Fix Data Types ------------------------------------------")

dtype_before = df.dtypes.to_dict()

# Categorical columns that should be pandas 'category' (saves memory + correct semantics)
cat_cols = [
    'Attrition', 'BusinessTravel', 'Department', 'EducationField',
    'Gender', 'JobRole', 'MaritalStatus', 'OverTime', 'Over18'
]

# Ordinal rating columns (1–4 or 1–5): keep as int8 for now, map later in Step 7
ordinal_int_cols = [
    'Education', 'EnvironmentSatisfaction', 'JobInvolvement',
    'JobLevel', 'JobSatisfaction', 'PerformanceRating',
    'RelationshipSatisfaction', 'StockOptionLevel', 'WorkLifeBalance'
]

# Truly continuous/count numerics: use int16/int32 as appropriate
small_int_cols = [
    'Age', 'DistanceFromHome', 'NumCompaniesWorked', 'PercentSalaryHike',
    'TrainingTimesLastYear', 'TotalWorkingYears', 'YearsAtCompany',
    'YearsInCurrentRole', 'YearsSinceLastPromotion', 'YearsWithCurrManager',
    'JobLevel', 'StockOptionLevel'
]

for c in cat_cols:
    if c in df.columns:
        df[c] = df[c].astype('category')

for c in ordinal_int_cols:
    if c in df.columns:
        df[c] = df[c].astype('int8')

for c in small_int_cols:
    if c in df.columns:
        df[c] = df[c].astype('int16')

# Large ints
df['MonthlyIncome']  = df['MonthlyIncome'].astype('int32')
df['DailyRate']      = df['DailyRate'].astype('int32')
df['HourlyRate']     = df['HourlyRate'].astype('int32')
df['MonthlyRate']    = df['MonthlyRate'].astype('int32')
df['EmployeeNumber'] = df['EmployeeNumber'].astype('int32')

dtype_after = df.dtypes.to_dict()
changed = sum(1 for c in dtype_before if str(dtype_before[c]) != str(dtype_after.get(c, '')))
log_step('1', f'{changed} columns had generic int64/object dtype',
         'Cast to int8/int16/int32/category as appropriate', changed)

print(f"\n  DTYPE BEFORE vs AFTER (selected columns):")
print(f"  {'Column':<30} {'Before':>12}  {'After':>12}")
print("  " + "-" * 56)
for c in df.columns:
    b = str(dtype_before[c])
    a = str(dtype_after[c])
    if b != a:
        print(f"  {c:<30} {b:>12}  {a:>12}")

# ============================================================
# STEP 2 — MISSING VALUES
# ============================================================
print("\n-- STEP 2: Missing Values ------------------------------------------")

missing = df.isnull().sum()
missing_total = int(missing.sum())

print(f"\n  Total missing values: {missing_total}")

if missing_total == 0:
    print("  No missing values found in this dataset — dataset is complete.")
    log_step('2', 'Missing value check', 'No missing values found — no action required', 0)
else:
    # Strategy per column type
    for col in df.columns:
        n_miss = int(df[col].isnull().sum())
        if n_miss == 0:
            continue
        pct = n_miss / len(df) * 100
        dtype = df[col].dtype

        if pct > 50:
            # Drop column if >50% missing
            df.drop(columns=[col], inplace=True)
            log_step('2', f'{col}: {n_miss} missing ({pct:.1f}%)',
                     'Dropped column (>50% missing)', n_miss)
        elif str(dtype) in ('int8', 'int16', 'int32', 'int64', 'float32', 'float64'):
            fill_val = df[col].median()
            df[col].fillna(fill_val, inplace=True)
            log_step('2', f'{col}: {n_miss} missing ({pct:.1f}%)',
                     f'Filled with median ({fill_val})', n_miss)
        else:
            fill_val = df[col].mode()[0]
            df[col].fillna(fill_val, inplace=True)
            log_step('2', f'{col}: {n_miss} missing ({pct:.1f}%)',
                     f'Filled with mode ({fill_val})', n_miss)

# ============================================================
# STEP 3 — REMOVE DUPLICATES
# ============================================================
print("\n-- STEP 3: Duplicate Removal ---------------------------------------")

# 3a. Exact duplicates
n_exact = int(df.duplicated().sum())
print(f"  Exact duplicates: {n_exact}")
if n_exact > 0:
    df.drop_duplicates(inplace=True)
    df.reset_index(drop=True, inplace=True)
log_step('3a', f'Exact duplicate rows: {n_exact}',
         'Removed exact duplicates' if n_exact > 0 else 'No exact duplicates — no action', n_exact)

# 3b. Near-duplicates by EmployeeNumber (should be unique per employee)
n_emp_dup = int(df.duplicated(subset=['EmployeeNumber']).sum())
print(f"  Duplicate EmployeeNumbers: {n_emp_dup}")
if n_emp_dup > 0:
    df.drop_duplicates(subset=['EmployeeNumber'], keep='first', inplace=True)
    df.reset_index(drop=True, inplace=True)
log_step('3b', f'Duplicate EmployeeNumber (near-duplicates): {n_emp_dup}',
         'Kept first occurrence, removed rest' if n_emp_dup > 0 else 'All EmployeeNumbers unique — no action',
         n_emp_dup)

print(f"  Rows after deduplication: {len(df)}")

# ============================================================
# STEP 4 — STANDARDISE TEXT
# ============================================================
print("\n-- STEP 4: Standardise Text ----------------------------------------")

# Convert category back to string for text operations, then re-categorise
text_cols = ['Attrition', 'BusinessTravel', 'Department', 'EducationField',
             'Gender', 'JobRole', 'MaritalStatus', 'OverTime', 'Over18']

fixes_text = 0
for col in text_cols:
    if col not in df.columns:
        continue
    df[col] = df[col].astype(str).str.strip()  # strip whitespace

    # Canonical mappings for known inconsistencies
    canon_map = {
        # Attrition
        'yes': 'Yes', 'no': 'No', 'YES': 'Yes', 'NO': 'No',
        # OverTime
        'yes': 'Yes', 'no': 'No',
        # Department (common typos/variants)
        'research & development': 'Research & Development',
        'research and development': 'Research & Development',
        'r&d': 'Research & Development',
        'human resources': 'Human Resources',
        'hr': 'Human Resources',
        'sales': 'Sales',
        # JobRole normalisation
        'sales executive': 'Sales Executive',
        'sales representative': 'Sales Representative',
        'research scientist': 'Research Scientist',
        'research director': 'Research Director',
        'laboratory technician': 'Laboratory Technician',
        'manufacturing director': 'Manufacturing Director',
        'healthcare representative': 'Healthcare Representative',
        'human resources': 'Human Resources',
        'manager': 'Manager',
        # BusinessTravel
        'travel_rarely': 'Travel_Rarely',
        'travel_frequently': 'Travel_Frequently',
        'non-travel': 'Non-Travel',
        'nontravel': 'Non-Travel',
        # MaritalStatus
        'single': 'Single', 'married': 'Married', 'divorced': 'Divorced',
        # Gender
        'male': 'Male', 'female': 'Female',
        'm': 'Male', 'f': 'Female',
    }

    before_vals = df[col].value_counts().to_dict()
    def apply_canon(x, cm=canon_map):
        if isinstance(x, str):
            return cm.get(x.lower(), x)
        return x
    df[col] = df[col].str.strip().map(apply_canon)
    after_vals = df[col].value_counts().to_dict()
    changed_rows = sum(1 for a, b in zip(
        df[col].value_counts().sort_index(),
        pd.Series(before_vals).sort_index()
    ) if a != b)
    fixes_text += changed_rows
    df[col] = df[col].astype('category')

log_step('4', 'Text: whitespace, mixed case, spelling variants',
         'strip(), canonical mappings applied to all categorical cols', fixes_text)

# Print final unique values per categorical col
print(f"\n  Standardised categorical values:")
for col in text_cols:
    if col in df.columns:
        print(f"  {col:<25}: {sorted(df[col].astype(str).unique().tolist())}")

# ============================================================
# STEP 5 — VALID RANGE CHECKS
# ============================================================
print("\n-- STEP 5: Valid Range Checks --------------------------------------")

range_rules = {
    'Age'                    : (18, 100,  'Replace with median'),
    'MonthlyIncome'          : (1,  999999,'Replace with median'),
    'DailyRate'              : (1,  9999,  'Replace with median'),
    'HourlyRate'             : (1,  999,   'Replace with median'),
    'MonthlyRate'            : (1,  99999, 'Replace with median'),
    'DistanceFromHome'       : (0,  200,   'Replace with median'),
    'PercentSalaryHike'      : (1,  100,   'Replace with median'),
    'TotalWorkingYears'      : (0,  60,    'Replace with median'),
    'YearsAtCompany'         : (0,  60,    'Replace with median'),
    'YearsInCurrentRole'     : (0,  60,    'Replace with median'),
    'YearsSinceLastPromotion': (0,  60,    'Replace with median'),
    'YearsWithCurrManager'   : (0,  60,    'Replace with median'),
    'NumCompaniesWorked'     : (0,  50,    'Replace with median'),
    'TrainingTimesLastYear'  : (0,  20,    'Replace with median'),
    # Rating columns (1–4 scale)
    'EnvironmentSatisfaction': (1, 4, 'Replace with mode'),
    'JobInvolvement'         : (1, 4, 'Replace with mode'),
    'JobSatisfaction'        : (1, 4, 'Replace with mode'),
    'RelationshipSatisfaction': (1, 4, 'Replace with mode'),
    'WorkLifeBalance'        : (1, 4, 'Replace with mode'),
    'PerformanceRating'      : (3, 4, 'Replace with mode'),   # IBM dataset: only 3 or 4 are valid
    # Education 1–5
    'Education'              : (1, 5, 'Replace with mode'),
    # JobLevel 1–5
    'JobLevel'               : (1, 5, 'Replace with mode'),
    # StockOptionLevel 0–3
    'StockOptionLevel'       : (0, 3, 'Replace with mode'),
}

total_invalid = 0
print(f"\n  {'Column':<30} {'Min':>5} {'Max':>6}  {'Invalid':>8}  Action")
print("  " + "-" * 65)

for col, (lo, hi, action) in range_rules.items():
    if col not in df.columns:
        continue
    s = df[col].astype(float)
    invalid_mask = (s < lo) | (s > hi)
    n_inv = int(invalid_mask.sum())
    total_invalid += n_inv
    flag = " <-- INVALID FOUND" if n_inv > 0 else ""
    print(f"  {col:<30} {lo:>5} {hi:>6}  {n_inv:>8}  {action}{flag}")
    if n_inv > 0:
        fill = df[col].median() if 'median' in action else df[col].mode()[0]
        df.loc[invalid_mask, col] = fill
        log_step('5', f'{col}: {n_inv} values outside [{lo}, {hi}]', action, n_inv)

if total_invalid == 0:
    print(f"\n  All {len(range_rules)} checked columns are within valid ranges — no fixes needed.")
    log_step('5', 'Valid range check on 23 columns', 'All values within valid ranges — no action', 0)

# ============================================================
# STEP 6 — OUTLIER HANDLING (KEEP IF REAL, FIX IF ERROR)
# ============================================================
print("\n-- STEP 6: Outlier Handling ----------------------------------------")
print("  Strategy: flag IQR outliers, KEEP if plausible, CAP if extreme error")

outlier_cols = {
    'MonthlyIncome'  : 'keep',   # natural income inequality — real
    'Age'            : 'cap',    # outside 18–60 for this workforce = likely data error
    'YearsAtCompany' : 'keep',   # employees genuinely stay 30–40 years
    'TotalWorkingYears': 'keep', # senior employees can have 40 yrs experience
    'YearsSinceLastPromotion': 'keep',  # stagnation is real
}

print(f"\n  {'Column':<25} {'Q1':>8} {'Q3':>8} {'IQR':>8} {'Lower':>8} {'Upper':>8} {'Count':>7}  Decision")
print("  " + "-" * 85)

for col, decision in outlier_cols.items():
    if col not in df.columns:
        continue
    s = df[col].astype(float)
    q1  = s.quantile(0.25)
    q3  = s.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    mask  = (s < lower) | (s > upper)
    n_out = int(mask.sum())

    if decision == 'keep':
        action_text = 'KEPT — real business variation'
        log_step('6', f'{col}: {n_out} IQR outliers', action_text, 0)
    elif decision == 'cap':
        # Cap Age at business-sensible bounds (18–60 for this dataset)
        cap_lo, cap_hi = 18, 60
        cap_mask = (df[col] < cap_lo) | (df[col] > cap_hi)
        n_cap = int(cap_mask.sum())
        if n_cap > 0:
            df.loc[df[col] < cap_lo, col] = cap_lo
            df.loc[df[col] > cap_hi, col] = cap_hi
            action_text = f'CAPPED to [{cap_lo}, {cap_hi}]'
            log_step('6', f'{col}: {n_cap} values outside [{cap_lo},{cap_hi}]', action_text, n_cap)
        else:
            action_text = 'No out-of-range values — KEPT'
            log_step('6', f'{col}: {n_out} IQR outliers', action_text, 0)

    print(f"  {col:<25} {q1:>8.1f} {q3:>8.1f} {iqr:>8.1f} {lower:>8.1f} {upper:>8.1f} {n_out:>7}  {decision.upper()}")

# ============================================================
# STEP 7 — DROP CONSTANTS + MAP ORDINAL LABELS
# ============================================================
print("\n-- STEP 7: Drop Constant Columns + Map Ordinal Labels -------------")

# 7a. Drop constants
const_cols = ['EmployeeCount', 'Over18', 'StandardHours']
existing_const = [c for c in const_cols if c in df.columns]
print(f"\n  Constant columns to drop: {existing_const}")
for c in existing_const:
    print(f"    {c}: only value = {df[c].unique()[0]}")
df.drop(columns=existing_const, inplace=True)
log_step('7a', f'Constant columns: {existing_const}',
         'Dropped — carry zero information', len(existing_const))

# 7b. Map ordinal integers to descriptive labels
print(f"\n  Mapping ordinal integer codes to labels...")

label_maps = {
    'Education': {
        1: '1-Below College',
        2: '2-College',
        3: '3-Bachelor',
        4: '4-Master',
        5: '5-Doctor'
    },
    'EnvironmentSatisfaction': {
        1: '1-Low', 2: '2-Medium', 3: '3-High', 4: '4-Very High'
    },
    'JobInvolvement': {
        1: '1-Low', 2: '2-Medium', 3: '3-High', 4: '4-Very High'
    },
    'JobSatisfaction': {
        1: '1-Low', 2: '2-Medium', 3: '3-High', 4: '4-Very High'
    },
    'PerformanceRating': {
        1: '1-Low', 2: '2-Good', 3: '3-Excellent', 4: '4-Outstanding'
    },
    'RelationshipSatisfaction': {
        1: '1-Low', 2: '2-Medium', 3: '3-High', 4: '4-Very High'
    },
    'WorkLifeBalance': {
        1: '1-Bad', 2: '2-Good', 3: '3-Better', 4: '4-Best'
    },
    'JobLevel': {
        1: '1-Junior', 2: '2-Mid', 3: '3-Senior',
        4: '4-Lead', 5: '5-Executive'
    },
    'StockOptionLevel': {
        0: '0-None', 1: '1-Low', 2: '2-Medium', 3: '3-High'
    },
}

for col, mapping in label_maps.items():
    if col not in df.columns:
        continue
    before_dtype = df[col].dtype
    df[col] = df[col].astype(int).map(mapping).astype('category')
    print(f"  {col:<30}: {dict(list(mapping.items())[:3])} ...")
    log_step('7b', f'{col}: integer codes {list(mapping.keys())}',
             f'Mapped to labels e.g. {list(mapping.values())[:2]}', 0)

# ============================================================
# STEP 8 — SAVE + BEFORE/AFTER SUMMARY
# ============================================================
print("\n-- STEP 8: Save + Summary ------------------------------------------")

df_cleaned = df.copy()
df_cleaned.to_csv(CLEANED_FILE, index=False)
print(f"  Saved: {CLEANED_FILE}  ({df_cleaned.shape[0]} rows × {df_cleaned.shape[1]} cols)")

after = {
    'Rows'          : df_cleaned.shape[0],
    'Columns'       : df_cleaned.shape[1],
    'Missing Values': int(df_cleaned.isnull().sum().sum()),
    'Exact Dups'    : int(df_cleaned.duplicated().sum()),
    'Object Cols'   : len(df_cleaned.select_dtypes(include=['object', 'str']).columns),
    'Constant Cols' : int(sum(df_cleaned[c].nunique() == 1 for c in df_cleaned.columns)),
}

# ============================================================
# PRINT CLEANING LOG
# ============================================================
print("\n" + "=" * 70)
print("  CLEANING LOG — All Changes Made")
print("=" * 70)
log_df = pd.DataFrame(log)
print(log_df.to_string(index=False))

# ============================================================
# PRINT BEFORE vs AFTER TABLE
# ============================================================
print("\n" + "=" * 70)
print("  BEFORE vs AFTER SUMMARY")
print("=" * 70)
comparison = pd.DataFrame({
    'Metric' : list(before.keys()),
    'Before' : list(before.values()),
    'After'  : list(after.values()),
})
comparison['Change'] = comparison.apply(
    lambda r: f"{r['After'] - r['Before']:+d}" if isinstance(r['Before'], int) else '—',
    axis=1
)
print(comparison.to_string(index=False))

# ============================================================
# FINAL COLUMN OVERVIEW
# ============================================================
print("\n" + "=" * 70)
print("  FINAL df_cleaned — Column Summary")
print("=" * 70)
col_summary = pd.DataFrame({
    'Column'   : df_cleaned.columns,
    'Dtype'    : [str(df_cleaned[c].dtype) for c in df_cleaned.columns],
    'Non-Null' : [df_cleaned[c].count() for c in df_cleaned.columns],
    'Unique'   : [df_cleaned[c].nunique() for c in df_cleaned.columns],
    'Sample'   : [str(df_cleaned[c].iloc[0]) for c in df_cleaned.columns],
})
print(col_summary.to_string(index=False))

print("\n[DONE] Data Cleaning complete. df_cleaned saved to:", CLEANED_FILE)
