import pandas as pd
import json
import warnings
warnings.filterwarnings('ignore')

# ── 1. Load ──────────────────────────────────────────────────────────────────
df = pd.read_csv('WA_Fn-UseC_-HR-Employee-Attrition.csv')

# ── 2. Basic Info ─────────────────────────────────────────────────────────────
print("=== SHAPE ===")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

print("\n=== MISSING VALUES ===")
missing = df.isnull().sum()
print(missing[missing > 0] if missing.sum() > 0 else "No missing values found.")

print("\n=== DUPLICATE ROWS ===")
print(f"Duplicates: {df.duplicated().sum()}")

print("\n=== DATA TYPES ===")
print(df.dtypes.to_string())

# ── 3. Drop constant / useless columns ───────────────────────────────────────
cols_to_drop = [col for col in df.columns if df[col].nunique() == 1]
if cols_to_drop:
    df.drop(columns=cols_to_drop, inplace=True)
    print(f"\n=== DROPPED CONSTANT COLUMNS ===\n{cols_to_drop}")

# ── 4. Summary Statistics ─────────────────────────────────────────────────────
print("\n=== NUMERIC SUMMARY ===")
print(df.describe().round(2).to_string())

# ── 5. Attrition Overview ─────────────────────────────────────────────────────
print("\n=== ATTRITION DISTRIBUTION ===")
attr_counts = df['Attrition'].value_counts()
attr_pct    = df['Attrition'].value_counts(normalize=True).mul(100).round(1)
print(pd.DataFrame({'Count': attr_counts, 'Percent(%)': attr_pct}).to_string())

# ── 6. Attrition by Department ────────────────────────────────────────────────
print("\n=== ATTRITION RATE BY DEPARTMENT ===")
dept = df.groupby('Department')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100
).round(1).reset_index()
dept.columns = ['Department', 'AttritionRate(%)']
print(dept.to_string(index=False))

# ── 7. Attrition by Job Role ──────────────────────────────────────────────────
print("\n=== ATTRITION RATE BY JOB ROLE ===")
role = df.groupby('JobRole')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100
).round(1).reset_index()
role.columns = ['JobRole', 'AttritionRate(%)']
print(role.sort_values('AttritionRate(%)', ascending=False).to_string(index=False))

# ── 8. Attrition by Gender ────────────────────────────────────────────────────
print("\n=== ATTRITION RATE BY GENDER ===")
gender = df.groupby('Gender')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100
).round(1).reset_index()
gender.columns = ['Gender', 'AttritionRate(%)']
print(gender.to_string(index=False))

# ── 9. Attrition by OverTime ──────────────────────────────────────────────────
print("\n=== ATTRITION RATE BY OVERTIME ===")
ot = df.groupby('OverTime')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100
).round(1).reset_index()
ot.columns = ['OverTime', 'AttritionRate(%)']
print(ot.to_string(index=False))

# ── 10. Avg Monthly Income: Attrition Yes vs No ───────────────────────────────
print("\n=== AVG MONTHLY INCOME BY ATTRITION ===")
print(df.groupby('Attrition')['MonthlyIncome'].mean().round(2).to_string())

# ── 11. Save cleaned CSV ──────────────────────────────────────────────────────
df.to_csv('cleaned_data.csv', index=False)
print("\n=== Cleaned data saved to cleaned_data.csv ===")
