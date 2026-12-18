import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('cleaned_data.csv')

COLORS   = ['#3b82d4', '#e05c5c']
BG       = '#f7f8fa'
GRID_COL = '#e5e7eb'

def save(fig, name):
    fig.savefig(name, dpi=130, bbox_inches='tight', facecolor=BG)
    plt.close(fig)
    print(f"Saved {name}")

# ── Chart 1: Attrition Pie ────────────────────────────────────────────────────
counts = df['Attrition'].value_counts()
fig, ax = plt.subplots(figsize=(5, 4), facecolor=BG)
ax.set_facecolor(BG)
wedges, texts, autotexts = ax.pie(
    counts, labels=counts.index, autopct='%1.1f%%',
    colors=COLORS, startangle=140,
    wedgeprops=dict(edgecolor='white', linewidth=2)
)
for at in autotexts:
    at.set_fontsize(11); at.set_color('white'); at.set_fontweight('bold')
ax.set_title('Overall Attrition Split', fontsize=13, fontweight='bold', pad=12)
save(fig, 'chart1_attrition_pie.png')

# ── Chart 2: Attrition Rate by Department ─────────────────────────────────────
dept = df.groupby('Department')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).round(1)
fig, ax = plt.subplots(figsize=(7, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.barh(dept.index, dept.values, color='#3b82d4', edgecolor='white', height=0.5)
for bar, val in zip(bars, dept.values):
    ax.text(val + 0.3, bar.get_y() + bar.get_height()/2,
            f'{val}%', va='center', fontsize=10, fontweight='bold', color='#1f2328')
ax.set_xlabel('Attrition Rate (%)', fontsize=10)
ax.set_title('Attrition Rate by Department', fontsize=13, fontweight='bold')
ax.axvline(0, color=GRID_COL); ax.grid(axis='x', color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right','left']].set_visible(False)
save(fig, 'chart2_dept_attrition.png')

# ── Chart 3: Attrition Rate by Job Role ───────────────────────────────────────
role = df.groupby('JobRole')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).round(1).sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(8, 5), facecolor=BG)
ax.set_facecolor(BG)
bar_colors = ['#e05c5c' if v >= 20 else '#3b82d4' for v in role.values]
bars = ax.barh(role.index, role.values, color=bar_colors, edgecolor='white', height=0.6)
for bar, val in zip(bars, role.values):
    ax.text(val + 0.3, bar.get_y() + bar.get_height()/2,
            f'{val}%', va='center', fontsize=9, fontweight='bold', color='#1f2328')
ax.set_xlabel('Attrition Rate (%)', fontsize=10)
ax.set_title('Attrition Rate by Job Role', fontsize=13, fontweight='bold')
ax.grid(axis='x', color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right','left']].set_visible(False)
high = mpatches.Patch(color='#e05c5c', label='High Risk (≥20%)')
low  = mpatches.Patch(color='#3b82d4', label='Lower Risk (<20%)')
ax.legend(handles=[high, low], fontsize=9)
save(fig, 'chart3_jobrole_attrition.png')

# ── Chart 4: OverTime vs Attrition ────────────────────────────────────────────
ot = df.groupby(['OverTime', 'Attrition']).size().unstack(fill_value=0)
ot_pct = ot.div(ot.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
x = np.arange(len(ot_pct.index)); w = 0.35
b1 = ax.bar(x - w/2, ot_pct['No'],  w, label='Stayed',  color='#3b82d4', edgecolor='white')
b2 = ax.bar(x + w/2, ot_pct['Yes'], w, label='Left',    color='#e05c5c', edgecolor='white')
for bar in b1: ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                        f'{bar.get_height():.1f}%', ha='center', fontsize=9)
for bar in b2: ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                        f'{bar.get_height():.1f}%', ha='center', fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(ot_pct.index, fontsize=11)
ax.set_ylabel('Percentage (%)'); ax.set_xlabel('OverTime')
ax.set_title('Attrition by OverTime Status', fontsize=13, fontweight='bold')
ax.legend(); ax.grid(axis='y', color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart4_overtime_attrition.png')

# ── Chart 5: Monthly Income Distribution ──────────────────────────────────────
yes_income = df[df['Attrition'] == 'Yes']['MonthlyIncome']
no_income  = df[df['Attrition'] == 'No']['MonthlyIncome']
fig, ax = plt.subplots(figsize=(8, 4), facecolor=BG)
ax.set_facecolor(BG)
ax.hist(no_income,  bins=30, alpha=0.65, color='#3b82d4', label='Stayed', edgecolor='white')
ax.hist(yes_income, bins=30, alpha=0.65, color='#e05c5c', label='Left',   edgecolor='white')
ax.axvline(no_income.mean(),  color='#3b82d4', linestyle='--', linewidth=1.5,
           label=f'Stayed Mean: ${no_income.mean():,.0f}')
ax.axvline(yes_income.mean(), color='#e05c5c', linestyle='--', linewidth=1.5,
           label=f'Left Mean: ${yes_income.mean():,.0f}')
ax.set_xlabel('Monthly Income ($)'); ax.set_ylabel('Number of Employees')
ax.set_title('Monthly Income Distribution by Attrition', fontsize=13, fontweight='bold')
ax.legend(fontsize=9); ax.grid(color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart5_income_distribution.png')

# ── Chart 6: Age Distribution ─────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 4), facecolor=BG)
ax.set_facecolor(BG)
ax.hist(df[df['Attrition']=='No']['Age'],  bins=25, alpha=0.65, color='#3b82d4', label='Stayed', edgecolor='white')
ax.hist(df[df['Attrition']=='Yes']['Age'], bins=25, alpha=0.65, color='#e05c5c', label='Left',   edgecolor='white')
ax.set_xlabel('Age'); ax.set_ylabel('Number of Employees')
ax.set_title('Age Distribution by Attrition', fontsize=13, fontweight='bold')
ax.legend(); ax.grid(color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart6_age_distribution.png')

# ── Chart 7: Years at Company ─────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 4), facecolor=BG)
ax.set_facecolor(BG)
ax.hist(df[df['Attrition']=='No']['YearsAtCompany'],  bins=20, alpha=0.65, color='#3b82d4', label='Stayed', edgecolor='white')
ax.hist(df[df['Attrition']=='Yes']['YearsAtCompany'], bins=20, alpha=0.65, color='#e05c5c', label='Left',   edgecolor='white')
ax.set_xlabel('Years at Company'); ax.set_ylabel('Number of Employees')
ax.set_title('Years at Company by Attrition', fontsize=13, fontweight='bold')
ax.legend(); ax.grid(color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart7_years_company.png')

# ── Chart 8: Attrition by Marital Status ─────────────────────────────────────
ms = df.groupby('MaritalStatus')['Attrition'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).round(1)
fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
bars = ax.bar(ms.index, ms.values, color=['#3b82d4','#7c5cd8','#e05c5c'], edgecolor='white', width=0.5)
for bar, val in zip(bars, ms.values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
            f'{val}%', ha='center', fontsize=11, fontweight='bold')
ax.set_ylabel('Attrition Rate (%)'); ax.set_xlabel('Marital Status')
ax.set_title('Attrition Rate by Marital Status', fontsize=13, fontweight='bold')
ax.grid(axis='y', color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart8_marital_attrition.png')

# ── Chart 9: Job Satisfaction vs Attrition ────────────────────────────────────
js = df.groupby(['JobSatisfaction', 'Attrition']).size().unstack(fill_value=0)
js_pct = (js['Yes'] / js.sum(axis=1) * 100).round(1)
fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
ax.bar(js_pct.index.astype(str), js_pct.values, color='#3b82d4', edgecolor='white', width=0.5)
for i, val in enumerate(js_pct.values):
    ax.text(i, val + 0.3, f'{val}%', ha='center', fontsize=11, fontweight='bold')
ax.set_xlabel('Job Satisfaction (1=Low → 4=High)'); ax.set_ylabel('Attrition Rate (%)')
ax.set_title('Attrition Rate by Job Satisfaction Level', fontsize=13, fontweight='bold')
ax.grid(axis='y', color=GRID_COL, linestyle='--', alpha=0.7)
ax.spines[['top','right']].set_visible(False)
save(fig, 'chart9_jobsatisfaction_attrition.png')

# ── Chart 10: Correlation Heatmap (numeric cols) ──────────────────────────────
num_df = df.select_dtypes(include='number')
corr   = num_df.corr()
fig, ax = plt.subplots(figsize=(12, 10), facecolor=BG)
ax.set_facecolor(BG)
im = ax.imshow(corr, cmap='coolwarm', vmin=-1, vmax=1)
ax.set_xticks(range(len(corr.columns))); ax.set_xticklabels(corr.columns, rotation=45, ha='right', fontsize=7)
ax.set_yticks(range(len(corr.columns))); ax.set_yticklabels(corr.columns, fontsize=7)
for i in range(len(corr)):
    for j in range(len(corr)):
        val = corr.iloc[i, j]
        ax.text(j, i, f'{val:.1f}', ha='center', va='center',
                fontsize=5.5, color='white' if abs(val) > 0.5 else '#1f2328')
plt.colorbar(im, ax=ax, shrink=0.8)
ax.set_title('Correlation Heatmap (Numeric Features)', fontsize=13, fontweight='bold', pad=12)
save(fig, 'chart10_correlation_heatmap.png')

print("\nAll 10 charts saved successfully!")
