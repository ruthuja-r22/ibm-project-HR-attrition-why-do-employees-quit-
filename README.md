# HR Employee Attrition Analysis

A complete end-to-end data analysis project on the IBM HR Analytics Employee Attrition dataset. The project covers data loading and exploration, data cleaning, statistical analysis, distribution analysis, and correlation analysis — with over 20 visualisations generated throughout.

---

## Dataset

**Source:** [IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)  
**File:** `WA_Fn-UseC_-HR-Employee-Attrition.csv`  
**Size:** 1,470 employees × 35 features

The dataset contains demographic, role, compensation, and satisfaction attributes for employees, along with a binary `Attrition` label (Yes/No) indicating whether the employee left the company.

---

## Project Structure

```
├── WA_Fn-UseC_-HR-Employee-Attrition.csv   # Raw dataset
├── cleaned_data.csv                         # Cleaned dataset (output of Step 3)
├── df_final.parquet                         # Final prepared dataset (output of Step 3)
│
├── analysis_step1.py                        # Step 1 — Initial Exploration & EDA
├── analysis_step2.py                        # Step 2 — Visualisation (10 charts)
├── analysis_step3_cleaning.py               # Step 3 — Data Cleaning Pipeline
├── analysis_step3_manipulation.py           # Step 3 — Data Manipulation & Feature Engineering
├── analysis_step3_report.py                 # Step 3 — Cleaning Summary Report
├── analysis_step4_statistics.py             # Step 4 — Statistical Analysis
├── analysis_step5_distribution.py           # Step 5 — Distribution Analysis
├── analysis_step6_correlation.py            # Step 6 — Correlation Analysis
│
├── inject_step5_charts.py                   # Helper — injects Step 5 charts into HTML report
├── HR_Attrition_Report.html                 # Full HTML report
│
├── chart1_attrition_pie.png                 # Overall attrition split
├── chart2_dept_attrition.png                # Attrition rate by department
├── chart3_jobrole_attrition.png             # Attrition rate by job role
├── chart4_overtime_attrition.png            # Attrition by overtime status
├── chart5_income_distribution.png           # Monthly income distribution by attrition
├── chart6_age_distribution.png              # Age distribution by attrition
├── chart7_years_company.png                 # Years at company by attrition
├── chart8_marital_attrition.png             # Attrition rate by marital status
├── chart9_jobsatisfaction_attrition.png     # Attrition rate by job satisfaction
├── chart10_correlation_heatmap.png          # Correlation heatmap (numeric features)
│
├── step4_3_sampling.png                     # Sampling distributions (n=30 vs n=300)
├── step4_7_permutation.png                  # Permutation test: income stay vs leave
├── step4_bootstrap_ci.png                   # Bootstrap & confidence intervals
│
├── step5_1_histograms_boxplots.png          # Histograms & boxplots for all numeric cols
├── step5_2_qq_plots.png                     # Q-Q plots — normality check
├── step5_4_transformations.png              # Before vs after skew transformations
├── step5_5_categorical_bars.png             # Categorical column distributions
├── step5_6_attrition_target.png             # Target variable: attrition distribution
├── step5_7_group_comparisons.png            # Overlaid histograms & violin plots
├── step5_8a_monthlyincome_skew.png          # MonthlyIncome right-skew verification
│
├── step6_1a_pearson.png                     # Pearson correlation matrix
├── step6_1b_spearman.png                    # Spearman correlation matrix
├── step6_3_scatter.png                      # Scatter plots — key numeric pairs
├── step6_4_boxviolin.png                    # Box/violin plots — numeric vs attrition
├── step6_5_catcat.png                       # Categorical vs categorical analysis
└── step6_6_pairplot.png                     # Pair plot of key features
```

---

## Analysis Steps

### Step 1 — Initial Exploration (`analysis_step1.py`)
- Load raw CSV and inspect shape, dtypes, missing values, and duplicates
- Drop constant/useless columns
- Compute summary statistics for all numeric features
- Attrition distribution overview
- Attrition rates by department, job role, gender, and overtime
- Average monthly income grouped by attrition status
- Save initial `cleaned_data.csv`

### Step 2 — Visualisation (`analysis_step2.py`)
Generates 10 publication-quality charts:

| Chart | Description |
|-------|-------------|
| `chart1` | Overall attrition split (pie chart — 83.9% No / 16.1% Yes) |
| `chart2` | Attrition rate by department (Sales 20.6%, HR 19.0%, R&D 13.8%) |
| `chart3` | Attrition rate by job role, colour-coded by risk level (≥20% = High) |
| `chart4` | Attrition by overtime status (employees on overtime: 30.5% left) |
| `chart5` | Monthly income distribution — leavers mean $4,787 vs stayers $6,833 |
| `chart6` | Age distribution split by attrition (younger employees leave more) |
| `chart7` | Years at company split by attrition (most leavers have < 5 years) |
| `chart8` | Attrition by marital status (single: 25.5%, married: 12.5%, divorced: 10.1%) |
| `chart9` | Attrition by job satisfaction level (lower satisfaction → higher attrition) |
| `chart10` | Correlation heatmap of all numeric features |

### Step 3 — Data Cleaning (`analysis_step3_cleaning.py`)
Full 8-step cleaning pipeline:
1. **Fix dtypes** — cast columns to `int8/int16/int32/category` for correct semantics and memory efficiency
2. **Missing values** — impute with median (numeric) or mode (categorical); drop columns >50% missing
3. **Duplicate removal** — remove exact duplicates and duplicate `EmployeeNumber` entries
4. **Text standardisation** — strip whitespace, apply canonical mappings for all categorical columns
5. **Valid range checks** — validate 23 columns against business-sensible bounds, replace violations with median/mode
6. **Outlier handling** — IQR flagging; keep real business variation, cap only genuine data errors (Age)
7. **Drop constants + map ordinal labels** — remove `EmployeeCount`, `Over18`, `StandardHours`; map integer ordinal codes to descriptive labels
8. **Save** — output `cleaned_data.csv` with before/after comparison report

### Step 4 — Statistical Analysis (`analysis_step4_statistics.py`)
- **4.1** Descriptive statistics for `MonthlyIncome` (overall, by attrition, department, overtime)
- **4.2** Coefficient of variation (CV) by department and job role
- **4.3** Sampling distributions — 1,000 samples at n=30 vs n=300, Central Limit Theorem demonstration
- **4.4** Stratified sample by department (10% sample preserving department proportions)
- **4.5** 95% confidence intervals for mean income and attrition rate
- **4.6** Bootstrap 95% CI for median income (1,000 bootstraps)
- **4.7** Permutation test — income difference stay vs leave (5,000 shuffles, p ≈ 0.000)
- **4.8** Hypothesis tests:
  - Chi-square: OverTime × Attrition (significant, Cramér's V computed)
  - Welch t-test: MonthlyIncome stay vs leave (significant, Cohen's d ≈ 0.49)
  - t-test: Age — HR vs Sales (not significant — illustrative example)
- **4.9** Logistic regression — predict attrition from OverTime, Income, Job Satisfaction, Age
- **4.10** Manual t-test verification from first principles + Welch–Satterthwaite df

### Step 5 — Distribution Analysis (`analysis_step5_distribution.py`)
- Histograms and boxplots for all numeric columns
- Q-Q plots (normality check) for all numeric columns
- D'Agostino-Pearson normality test
- Skewness identification and log1p / sqrt transformation comparison
- Categorical column distributions with rare-category grouping (<3% → Other)
- Target variable visualisation (pie + bar)
- Overlaid histograms and violin plots for key variables vs attrition
- Right-skew verification and log transformation for `MonthlyIncome`

### Step 6 — Correlation Analysis (`analysis_step6_correlation.py`)
- Pearson and Spearman correlation matrices for all numeric features
- Scatter plots for key numeric pairs
- Box/violin plots — numeric features vs attrition
- Categorical vs categorical analysis (Cramér's V)
- Pair plot of selected key features

---

## Key Findings

| Finding | Detail |
|---------|--------|
| Overall attrition rate | **16.1%** (237 of 1,470 employees) |
| Highest-risk role | Sales Representative — **39.8%** attrition |
| Overtime impact | Employees on overtime are **~3×** more likely to leave (30.5% vs 10.4%) |
| Income gap | Leavers earn on average **$2,046 less** than stayers (p < 0.001) |
| Marital status | Single employees have the highest attrition at **25.5%** |
| Job satisfaction | Low-satisfaction employees (level 1) have **22.8%** attrition vs 11.3% at level 4 |
| Tenure | Most leavers have fewer than **5 years** at the company |

---

## Technologies Used

| Library | Purpose |
|---------|---------|
| `pandas` | Data loading, cleaning, manipulation |
| `numpy` | Numerical computing, bootstrapping, permutation tests |
| `matplotlib` | Chart generation |
| `seaborn` | Distribution plots, violin plots, pair plots |
| `scipy` | Statistical tests (t-test, chi-square, Q-Q plots, normality test) |
| `scikit-learn` | Logistic regression, standard scaling |

**Python version:** 3.8+

---

## Getting Started

1. Clone the repository and navigate into the project folder.

2. Install dependencies:
   ```bash
   pip install pandas numpy matplotlib seaborn scipy scikit-learn pyarrow
   ```

3. Run the analysis steps in order:
   ```bash
   python analysis_step1.py
   python analysis_step2.py
   python analysis_step3_cleaning.py
   python analysis_step4_statistics.py
   python analysis_step5_distribution.py
   python analysis_step6_correlation.py
   ```

Each script reads from the outputs of the previous steps (`cleaned_data.csv` or `df_final.parquet`) and writes charts and updated data files to the same directory.

---

## Output

- **`cleaned_data.csv`** — fully cleaned dataset ready for modelling
- **`df_final.parquet`** — final feature-engineered dataset
- **`HR_Attrition_Report.html`** — self-contained HTML report with all embedded charts
- **20+ `.png` chart files** — individual visualisation outputs for each analysis step
  ## Author

**Name:** Ruthuja R  
**Project:** HR Employee Attrition Analysis — *Why do Employees Quit?*  
**College:** St Aloysius (Deemed to be University) — AIMIT, Mangalore

