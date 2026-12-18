"""
Injects Step 5 Distribution Analysis section into HR_Attrition_Report.html
Embeds all 8 Step 5 PNG charts as base64 inline images.
"""
import base64, os, re

REPORT = 'HR_Attrition_Report.html'

# ── Load the report ──────────────────────────────────────────────────────────
with open(REPORT, 'r', encoding='utf-8') as f:
    html = f.read()

# ── Helper: embed PNG as base64 src ─────────────────────────────────────────
def b64(filename):
    path = filename
    if not os.path.exists(path):
        return f'[MISSING: {filename}]'
    with open(path, 'rb') as f:
        data = base64.b64encode(f.read()).decode('utf-8')
    return f'data:image/png;base64,{data}'

# ── Build base64 strings for each chart ─────────────────────────────────────
charts = {
    'hist_box'   : b64('step5_1_histograms_boxplots.png'),
    'qq'         : b64('step5_2_qq_plots.png'),
    'transform'  : b64('step5_4_transformations.png'),
    'cat_bars'   : b64('step5_5_categorical_bars.png'),
    'attrition'  : b64('step5_6_attrition_target.png'),
    'groups'     : b64('step5_7_group_comparisons.png'),
    'mi_skew'    : b64('step5_8a_monthlyincome_skew.png'),
    'age_groups' : b64('step5_8b_age_leavers_stayers.png'),
}

# ── Build the new HTML section ───────────────────────────────────────────────
new_section = f"""
    <!-- ── SECTION 9: Step 5 Distribution Analysis ──────────────────── -->
    <div class="section" id="sec-distribution">
      <div class="section-title">
        <span class="s-num">9</span> Step 5 &mdash; Distribution Analysis
      </div>
      <div class="story-intro">
        <strong>Understanding the shape of the data.</strong> Step 5 deep-dives into every
        numeric and categorical column &mdash; examining distributions, normality, outliers,
        transformations, and how key variables split across Attrition Yes vs No.
      </div>

      <!-- 5.1 Histograms + Boxplots -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:0 0 6px">
        5.1 &mdash; Histograms &amp; Boxplots (All 24 Numeric Columns)
      </h3>
      <p style="font-size:12px;color:#57606a;margin-bottom:10px">
        Each numeric column is shown with its histogram (mean = red dashed, median = green dashed)
        and boxplot. Skewness type is labelled: <em>Symmetric / Right-skewed / Left-skewed</em>.
      </p>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['hist_box']}" alt="Histograms and Boxplots for all numeric columns" />
          <div class="caption">All 24 numeric columns &mdash; histogram + boxplot with mean/median lines and skewness label</div>
        </div>
      </div>

      <!-- Table 1: Descriptive Stats -->
      <h3 style="font-size:13px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        Table 1 &mdash; Descriptive Statistics
      </h3>
      <div class="data-table-wrap">
        <div class="data-table-scroll">
          <table>
            <thead><tr>
              <th class="col-cat">Column</th>
              <th class="col-num">Mean</th><th class="col-num">Median</th><th class="col-num">Mode</th>
              <th class="col-num">SD</th><th class="col-num">IQR</th>
              <th class="col-num">Min</th><th class="col-num">Max</th>
              <th class="col-num">Skewness</th><th class="col-num">Kurtosis</th>
              <th class="col-cat">Skew Type</th>
            </tr></thead>
            <tbody>
              <tr><td class="col-cat">Age</td><td class="col-num">36.92</td><td class="col-num">36.0</td><td class="col-num">35</td><td class="col-num">9.14</td><td class="col-num">13.00</td><td class="col-num">18</td><td class="col-num">60</td><td class="col-num">0.413</td><td class="col-num">-0.404</td><td class="col-cat">Symmetric</td></tr>
              <tr><td class="col-cat">DailyRate</td><td class="col-num">802.49</td><td class="col-num">802.0</td><td class="col-num">691</td><td class="col-num">403.51</td><td class="col-num">692.00</td><td class="col-num">102</td><td class="col-num">1499</td><td class="col-num">-0.004</td><td class="col-num">-1.204</td><td class="col-cat">Symmetric</td></tr>
              <tr><td class="col-cat">DistanceFromHome</td><td class="col-num">9.19</td><td class="col-num">7.0</td><td class="col-num">2</td><td class="col-num">8.11</td><td class="col-num">12.00</td><td class="col-num">1</td><td class="col-num">29</td><td class="col-num">0.958</td><td class="col-num">-0.225</td><td class="col-cat">Right-skewed</td></tr>
              <tr><td class="col-cat">Education</td><td class="col-num">2.91</td><td class="col-num">3.0</td><td class="col-num">3</td><td class="col-num">1.02</td><td class="col-num">2.00</td><td class="col-num">1</td><td class="col-num">5</td><td class="col-num">-0.290</td><td class="col-num">-0.559</td><td class="col-cat">Symmetric</td></tr>
              <tr><td class="col-cat">HourlyRate</td><td class="col-num">65.89</td><td class="col-num">66.0</td><td class="col-num">66</td><td class="col-num">20.33</td><td class="col-num">35.75</td><td class="col-num">30</td><td class="col-num">100</td><td class="col-num">-0.032</td><td class="col-num">-1.196</td><td class="col-cat">Symmetric</td></tr>
              <tr><td class="col-cat">JobLevel</td><td class="col-num">2.06</td><td class="col-num">2.0</td><td class="col-num">1</td><td class="col-num">1.11</td><td class="col-num">2.00</td><td class="col-num">1</td><td class="col-num">5</td><td class="col-num">1.025</td><td class="col-num">0.399</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">JobSatisfaction</td><td class="col-num">2.73</td><td class="col-num">3.0</td><td class="col-num">4</td><td class="col-num">1.10</td><td class="col-num">2.00</td><td class="col-num">1</td><td class="col-num">4</td><td class="col-num">-0.330</td><td class="col-num">-1.222</td><td class="col-cat">Symmetric</td></tr>
              <tr><td class="col-cat">MonthlyIncome</td><td class="col-num">6,502.93</td><td class="col-num">4,919.0</td><td class="col-num">2342</td><td class="col-num">4707.96</td><td class="col-num">5468.00</td><td class="col-num">1009</td><td class="col-num">19999</td><td class="col-num">1.370</td><td class="col-num">1.005</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">NumCompaniesWorked</td><td class="col-num">2.69</td><td class="col-num">2.0</td><td class="col-num">1</td><td class="col-num">2.50</td><td class="col-num">3.00</td><td class="col-num">0</td><td class="col-num">9</td><td class="col-num">1.026</td><td class="col-num">0.010</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">PercentSalaryHike</td><td class="col-num">15.21</td><td class="col-num">14.0</td><td class="col-num">11</td><td class="col-num">3.66</td><td class="col-num">6.00</td><td class="col-num">11</td><td class="col-num">25</td><td class="col-num">0.821</td><td class="col-num">-0.301</td><td class="col-cat">Right-skewed</td></tr>
              <tr><td class="col-cat">TotalWorkingYears</td><td class="col-num">11.28</td><td class="col-num">10.0</td><td class="col-num">10</td><td class="col-num">7.78</td><td class="col-num">9.00</td><td class="col-num">0</td><td class="col-num">40</td><td class="col-num">1.117</td><td class="col-num">0.918</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">YearsAtCompany</td><td class="col-num">7.01</td><td class="col-num">5.0</td><td class="col-num">5</td><td class="col-num">6.13</td><td class="col-num">6.00</td><td class="col-num">0</td><td class="col-num">40</td><td class="col-num">1.765</td><td class="col-num">3.936</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">YearsInCurrentRole</td><td class="col-num">4.23</td><td class="col-num">3.0</td><td class="col-num">2</td><td class="col-num">3.62</td><td class="col-num">5.00</td><td class="col-num">0</td><td class="col-num">18</td><td class="col-num">0.917</td><td class="col-num">0.477</td><td class="col-cat">Right-skewed</td></tr>
              <tr><td class="col-cat">YearsSinceLastPromotion</td><td class="col-num">2.19</td><td class="col-num">1.0</td><td class="col-num">0</td><td class="col-num">3.22</td><td class="col-num">3.00</td><td class="col-num">0</td><td class="col-num">15</td><td class="col-num">1.984</td><td class="col-num">3.613</td><td class="col-cat" style="color:#c0392b;font-weight:700">Right-skewed</td></tr>
              <tr><td class="col-cat">YearsWithCurrManager</td><td class="col-num">4.12</td><td class="col-num">3.0</td><td class="col-num">2</td><td class="col-num">3.57</td><td class="col-num">5.00</td><td class="col-num">0</td><td class="col-num">17</td><td class="col-num">0.833</td><td class="col-num">0.171</td><td class="col-cat">Right-skewed</td></tr>
            </tbody>
          </table>
        </div>
        <div class="data-meta">
          <span>24 numeric columns &nbsp;|&nbsp; Skew &gt; 1 highlighted in red = needs transformation</span>
        </div>
      </div>

      <!-- 5.2 Normality -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.2 &mdash; Normality Check (Q-Q Plots + D&rsquo;Agostino Test)
      </h3>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['qq']}" alt="Q-Q Plots for all numeric columns" />
          <div class="caption">Q-Q plots for all 24 numeric columns &mdash; points deviating from the red line indicate non-normality</div>
        </div>
      </div>

      <!-- Table 2: Normality -->
      <h3 style="font-size:13px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        Table 2 &mdash; D&rsquo;Agostino Normality Test Results
      </h3>
      <div class="data-table-wrap">
        <div class="data-table-scroll">
          <table>
            <thead><tr>
              <th class="col-cat">Column</th>
              <th class="col-num">p-value</th>
              <th class="col-cat">Normal? (p &gt; 0.05)</th>
            </tr></thead>
            <tbody>
              <tr><td class="col-cat">Age</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">DailyRate</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">DistanceFromHome</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">MonthlyIncome</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">YearsAtCompany</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">YearsSinceLastPromotion</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">TotalWorkingYears</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
              <tr><td class="col-cat">All other columns (17)</td><td class="col-num">0.0</td><td class="col-cat"><span class="badge red">No</span></td></tr>
            </tbody>
          </table>
        </div>
        <div class="data-meta">
          <span>ALL 24 numeric columns fail normality (p &asymp; 0.000) &mdash; use non-parametric tests for group comparisons</span>
        </div>
      </div>

      <!-- 5.3 Outliers Table -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.3 &mdash; Outlier Detection (IQR Rule &mdash; Flagged Only, NOT Deleted)
      </h3>
      <div class="data-table-wrap">
        <div class="data-table-scroll">
          <table>
            <thead><tr>
              <th class="col-cat">Column</th>
              <th class="col-num">Q1</th><th class="col-num">Q3</th><th class="col-num">IQR</th>
              <th class="col-num">Lower Fence</th><th class="col-num">Upper Fence</th>
              <th class="col-num">Outlier Count</th><th class="col-num">Outlier %</th>
            </tr></thead>
            <tbody>
              <tr><td class="col-cat">MonthlyIncome</td><td class="col-num">2,911</td><td class="col-num">8,379</td><td class="col-num">5,468</td><td class="col-num">-5,291</td><td class="col-num">16,581</td><td class="col-num"><strong>114</strong></td><td class="col-num"><span class="badge red">7.76%</span></td></tr>
              <tr><td class="col-cat">TrainingTimesLastYear</td><td class="col-num">2</td><td class="col-num">3</td><td class="col-num">1</td><td class="col-num">0.5</td><td class="col-num">4.5</td><td class="col-num"><strong>238</strong></td><td class="col-num"><span class="badge red">16.19%</span></td></tr>
              <tr><td class="col-cat">PerformanceRating</td><td class="col-num">3</td><td class="col-num">3</td><td class="col-num">0</td><td class="col-num">3</td><td class="col-num">3</td><td class="col-num"><strong>226</strong></td><td class="col-num"><span class="badge red">15.37%</span></td></tr>
              <tr><td class="col-cat">StockOptionLevel</td><td class="col-num">0</td><td class="col-num">1</td><td class="col-num">1</td><td class="col-num">-1.5</td><td class="col-num">2.5</td><td class="col-num"><strong>85</strong></td><td class="col-num"><span class="badge orange">5.78%</span></td></tr>
              <tr><td class="col-cat">TotalWorkingYears</td><td class="col-num">6</td><td class="col-num">15</td><td class="col-num">9</td><td class="col-num">-7.5</td><td class="col-num">28.5</td><td class="col-num"><strong>63</strong></td><td class="col-num"><span class="badge orange">4.29%</span></td></tr>
              <tr><td class="col-cat">YearsSinceLastPromotion</td><td class="col-num">0</td><td class="col-num">3</td><td class="col-num">3</td><td class="col-num">-4.5</td><td class="col-num">7.5</td><td class="col-num"><strong>107</strong></td><td class="col-num"><span class="badge orange">7.28%</span></td></tr>
              <tr><td class="col-cat">YearsAtCompany</td><td class="col-num">3</td><td class="col-num">9</td><td class="col-num">6</td><td class="col-num">-6</td><td class="col-num">18</td><td class="col-num"><strong>104</strong></td><td class="col-num"><span class="badge orange">7.07%</span></td></tr>
              <tr><td class="col-cat">NumCompaniesWorked</td><td class="col-num">1</td><td class="col-num">4</td><td class="col-num">3</td><td class="col-num">-3.5</td><td class="col-num">8.5</td><td class="col-num"><strong>52</strong></td><td class="col-num"><span class="badge orange">3.54%</span></td></tr>
              <tr><td class="col-cat">All others (16 cols)</td><td class="col-num">&mdash;</td><td class="col-num">&mdash;</td><td class="col-num">&mdash;</td><td class="col-num">&mdash;</td><td class="col-num">&mdash;</td><td class="col-num">0</td><td class="col-num"><span class="badge green">0%</span></td></tr>
            </tbody>
          </table>
        </div>
        <div class="data-meta">
          <span>Outliers flagged for reference only &mdash; NO rows deleted &nbsp;|&nbsp; PerformanceRating outliers due to IQR=0 (all values = 3 or 4)</span>
        </div>
      </div>

      <!-- 5.4 Transformations -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.4 &mdash; Transformations (Before vs After for |Skew| &gt; 1 Columns)
      </h3>
      <p style="font-size:12px;color:#57606a;margin-bottom:10px">
        7 columns with |skewness| &gt; 1 were transformed using <strong>Log1p</strong> and <strong>Sqrt</strong>.
        The best transform (lowest |skew|) is highlighted.
      </p>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['transform']}" alt="Before vs After transformation histograms" />
          <div class="caption">Original &rarr; Log1p &rarr; Sqrt transformation for 7 right-skewed columns</div>
        </div>
      </div>

      <!-- Table 4 -->
      <div class="data-table-wrap" style="margin-top:10px">
        <div class="data-table-scroll">
          <table>
            <thead><tr>
              <th class="col-cat">Column</th>
              <th class="col-num">Original Skew</th>
              <th class="col-num">Log1p Skew</th>
              <th class="col-num">Sqrt Skew</th>
              <th class="col-cat">Best Transform</th>
            </tr></thead>
            <tbody>
              <tr><td class="col-cat">JobLevel</td><td class="col-num">1.025</td><td class="col-num">0.448</td><td class="col-num">0.594</td><td class="col-cat"><span class="badge blue">Log1p</span></td></tr>
              <tr><td class="col-cat">MonthlyIncome</td><td class="col-num">1.370</td><td class="col-num">0.286</td><td class="col-num">0.862</td><td class="col-cat"><span class="badge blue">Log1p</span></td></tr>
              <tr><td class="col-cat">NumCompaniesWorked</td><td class="col-num">1.026</td><td class="col-num">0.093</td><td class="col-num">0.031</td><td class="col-cat"><span class="badge green">Sqrt</span></td></tr>
              <tr><td class="col-cat">PerformanceRating</td><td class="col-num">1.922</td><td class="col-num">1.922</td><td class="col-num">1.922</td><td class="col-cat"><span class="badge orange">Neither (discrete)</span></td></tr>
              <tr><td class="col-cat">TotalWorkingYears</td><td class="col-num">1.117</td><td class="col-num">-0.622</td><td class="col-num">0.176</td><td class="col-cat"><span class="badge green">Sqrt</span></td></tr>
              <tr><td class="col-cat">YearsAtCompany</td><td class="col-num">1.765</td><td class="col-num">-0.208</td><td class="col-num">0.427</td><td class="col-cat"><span class="badge blue">Log1p</span></td></tr>
              <tr><td class="col-cat">YearsSinceLastPromotion</td><td class="col-num">1.984</td><td class="col-num">0.719</td><td class="col-num">0.739</td><td class="col-cat"><span class="badge blue">Log1p</span></td></tr>
            </tbody>
          </table>
        </div>
        <div class="data-meta"><span>Table 4 &mdash; Transformation Results &nbsp;|&nbsp; Log1p wins for most income/tenure columns</span></div>
      </div>

      <!-- 5.5 Categorical -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.5 &mdash; Categorical Column Distributions (Rare &lt;3% &rarr; &ldquo;Other&rdquo;)
      </h3>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['cat_bars']}" alt="Bar charts for all categorical columns" />
          <div class="caption">All 8 categorical columns &mdash; value counts &amp; % labels (rare categories &lt;3% grouped as &ldquo;Other&rdquo;)</div>
        </div>
      </div>

      <!-- 5.6 Target -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.6 &mdash; Target Variable: Attrition (Yes / No)
      </h3>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['attrition']}" alt="Attrition target variable distribution" />
          <div class="caption">1,233 stayed (83.88%) vs 237 left (16.12%) &mdash; class imbalance must be handled in predictive modelling</div>
        </div>
      </div>

      <!-- 5.7 Group Comparisons -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.7 &mdash; Key Variables vs Attrition (Overlaid Histogram + Violin)
      </h3>
      <p style="font-size:12px;color:#57606a;margin-bottom:10px">
        MonthlyIncome, Age, YearsAtCompany, and JobSatisfaction split by Attrition Yes (red) vs No (green).
      </p>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['groups']}" alt="Group comparisons vs Attrition" />
          <div class="caption">Leavers cluster at lower income, younger ages, fewer years at company, and lower job satisfaction</div>
        </div>
      </div>

      <!-- 5.8 P11 Special -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.8a &mdash; P11 Special: Is MonthlyIncome Right-Skewed?
      </h3>
      <div class="kpi-grid" style="margin-bottom:12px">
        <div class="kpi blue"><div class="label">Mean Income</div><div class="value">$6,503</div><div class="sub">Pulled up by high earners</div></div>
        <div class="kpi"><div class="label">Median Income</div><div class="value">$4,919</div><div class="sub">Typical employee</div></div>
        <div class="kpi red"><div class="label">Skewness</div><div class="value">1.370</div><div class="sub">Right-skewed (Mean &gt; Median)</div></div>
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['mi_skew']}" alt="MonthlyIncome skew verification" />
          <div class="caption">Left: original right-skewed distribution (mean $6,503 &gt; median $4,919). Right: Log1p transform nearly normalises it</div>
        </div>
      </div>

      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        5.8b &mdash; P11 Special: Age &mdash; Leavers vs Stayers
      </h3>
      <div class="kpi-grid" style="margin-bottom:12px">
        <div class="kpi red"><div class="label">Mean Age &mdash; Leavers</div><div class="value">33.6 yrs</div><div class="sub">Attrition = Yes (237 people)</div></div>
        <div class="kpi green"><div class="label">Mean Age &mdash; Stayers</div><div class="value">37.6 yrs</div><div class="sub">Attrition = No (1,233 people)</div></div>
        <div class="kpi purple"><div class="label">Age Gap</div><div class="value">4.0 yrs</div><div class="sub">Leavers are younger</div></div>
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="{charts['age_groups']}" alt="Age distribution leavers vs stayers" />
          <div class="caption">Leavers (red, mean 33.6 yrs) are ~4 years younger than Stayers (green, mean 37.6 yrs) on average</div>
        </div>
      </div>

      <!-- HR 4-Line Summary -->
      <h3 style="font-size:14px;font-weight:700;color:#1f2328;margin:14px 0 6px">
        Step 5 &mdash; HR Summary (Plain Language)
      </h3>
      <div class="findings-grid">
        <div class="finding warn">
          <h4>Income is Unequal</h4>
          <p>Monthly Income is right-skewed (mean $6,503 &gt; median $4,919). Most employees earn <strong>below the average</strong> &mdash; a small group of high earners pulls it up.</p>
        </div>
        <div class="finding warn">
          <h4>Young Employees Leave More</h4>
          <p>Leavers average <strong>33.6 years</strong> vs Stayers at <strong>37.6 years</strong> &mdash; 4 years younger. Early-career staff are at highest risk.</p>
        </div>
        <div class="finding">
          <h4>Attrition is Imbalanced</h4>
          <p>Only 16.1% of employees left. Any ML model <strong>must handle class imbalance</strong> (e.g., SMOTE, class weights) or it will just predict &ldquo;No&rdquo; every time.</p>
        </div>
        <div class="finding ok">
          <h4>Data is Non-Normal</h4>
          <p>All 24 numeric features fail normality tests. Use <strong>Mann-Whitney</strong> (not t-test) for group comparisons in statistical testing.</p>
        </div>
      </div>

    </div>
"""

# ── 1. Insert nav item in left panel ────────────────────────────────────────
nav_insert = '''      <div class="nav-divider"></div>
      <div class="nav-section-label">Step 5 Analysis</div>
      <a class="nav-item" href="#sec-distribution" onclick="setActive(this)">
        <span class="nav-icon">&#128200;</span> Distribution
        <span class="nav-num">8</span>
      </a>

'''
# Insert before "The Verdict" nav section
html = html.replace(
    '      <div class="nav-divider"></div>\n      <div class="nav-section-label">The Verdict</div>',
    nav_insert + '      <div class="nav-divider"></div>\n      <div class="nav-section-label">The Verdict</div>'
)

# ── 2. Update section numbers: "Key Findings" becomes section 10, "Role Breakdown" becomes section 9 ──
# Wait — we're inserting as section 9. Existing sections 7 (Roles) and 8 (Findings) keep their numbers
# We just add the new section between section 8 (Key Findings) and the footer.
# Actually insert BEFORE the Key Findings footer - between sec-roles and sec-findings would be odd
# Let's insert it BEFORE the footer closing tag (after sec-findings)

html = html.replace(
    '    <footer>',
    new_section + '\n    <footer>'
)

# ── 3. Add section context entry for JS ─────────────────────────────────────
html = html.replace(
    "  'sec-findings':    ['&#128161; Key Findings',",
    "  'sec-distribution':['&#128200; Distribution',    'Step 5: Distribution analysis of all numeric &amp; categorical columns. Normality tests, outlier detection, transformations, and group comparisons vs Attrition.'],\n  'sec-findings':    ['&#128161; Key Findings',",
)

# ── Save ─────────────────────────────────────────────────────────────────────
with open(REPORT, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"[DONE] Step 5 section injected into {REPORT}")
print(f"Charts embedded: {sum(1 for v in charts.values() if not v.startswith('[MISSING'))}/8")
for name, val in charts.items():
    status = 'OK' if not val.startswith('[MISSING') else 'MISSING'
    print(f"  {name:15s}: {status}")
