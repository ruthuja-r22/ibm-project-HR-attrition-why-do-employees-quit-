import base64, pandas as pd

def img_b64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

# ── Load dataset ──────────────────────────────────────────────────────────────
df = pd.read_csv('cleaned_data.csv')

def build_data_table(df):
    cols = df.columns.tolist()
    thead = '<tr>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr>'
    rows = []
    for _, row in df.iterrows():
        cells = ''.join(f'<td>{v}</td>' for v in row)
        rows.append(f'<tr>{cells}</tr>')
    return f'<thead>{thead}</thead><tbody>{"".join(rows)}</tbody>'

data_table_html = build_data_table(df)
total_rows = len(df)
total_cols = len(df.columns)

charts = {
    'chart1':  'chart1_attrition_pie.png',
    'chart2':  'chart2_dept_attrition.png',
    'chart3':  'chart3_jobrole_attrition.png',
    'chart4':  'chart4_overtime_attrition.png',
    'chart5':  'chart5_income_distribution.png',
    'chart6':  'chart6_age_distribution.png',
    'chart7':  'chart7_years_company.png',
    'chart8':  'chart8_marital_attrition.png',
    'chart9':  'chart9_jobsatisfaction_attrition.png',
    'chart10': 'chart10_correlation_heatmap.png',
}
imgs = {k: img_b64(v) for k, v in charts.items()}

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>HR Employee Attrition — Story Report</title>
<style>
/* ── RESET ───────────────────────────────────────────────────────── */
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;background:#f0f2f5;
      color:#1f2328;font-size:14px;line-height:1.6;min-height:100vh}}

/* ── TOP HEADER ─────────────────────────────────────────────────── */
.top-header{{
  position:fixed;top:0;left:0;right:0;z-index:100;
  background:#1f2328;color:#fff;
  display:flex;align-items:center;justify-content:space-between;
  padding:0 24px;height:52px;border-bottom:2px solid #3b82d4
}}
.top-header .brand{{font-size:16px;font-weight:700;letter-spacing:.3px}}
.top-header .brand span{{color:#3b82d4}}
.top-header .meta{{font-size:11px;color:#a0aab4}}

/* ── 3-PANEL WRAPPER ─────────────────────────────────────────────── */
.app{{display:flex;min-height:100vh;padding-top:52px}}

/* ── LEFT PANEL — Navigation (20%) ──────────────────────────────── */
.left-panel{{
  position:fixed;top:52px;left:0;bottom:0;
  width:20%;min-width:180px;max-width:260px;
  background:#fff;border-right:1px solid #e5e7eb;
  overflow-y:auto;z-index:90;
  display:flex;flex-direction:column
}}
.left-panel .panel-header{{
  padding:16px 16px 10px;
  font-size:10px;font-weight:700;color:#57606a;
  text-transform:uppercase;letter-spacing:.8px;
  border-bottom:1px solid #f0f2f5
}}
.nav-story{{padding:10px 0}}
.nav-item{{
  display:flex;align-items:center;gap:10px;
  padding:9px 16px;cursor:pointer;
  font-size:12.5px;color:#57606a;
  border-left:3px solid transparent;
  transition:all .15s;text-decoration:none
}}
.nav-item:hover{{background:#f7f8fa;color:#1f2328;border-left-color:#3b82d4}}
.nav-item.active{{background:#e8f0fe;color:#3b82d4;font-weight:600;border-left-color:#3b82d4}}
.nav-item .nav-icon{{font-size:14px;width:18px;text-align:center;flex-shrink:0}}
.nav-item .nav-num{{
  font-size:9px;font-weight:700;background:#e5e7eb;color:#57606a;
  border-radius:10px;padding:1px 6px;margin-left:auto;flex-shrink:0
}}
.nav-item.active .nav-num{{background:#3b82d4;color:#fff}}
.nav-divider{{height:1px;background:#f0f2f5;margin:6px 12px}}
.nav-section-label{{
  padding:6px 16px 2px;
  font-size:9.5px;font-weight:700;color:#a0aab4;text-transform:uppercase;letter-spacing:.7px
}}
.left-bottom{{
  margin-top:auto;padding:12px 14px;
  border-top:1px solid #f0f2f5;font-size:10px;color:#a0aab4;line-height:1.5
}}
.progress-bar-wrap{{margin-top:6px}}
.progress-label{{display:flex;justify-content:space-between;font-size:9px;color:#a0aab4;margin-bottom:3px}}
.progress-track{{height:4px;background:#f0f2f5;border-radius:4px;overflow:hidden}}
.progress-fill{{height:100%;background:linear-gradient(90deg,#3b82d4,#7c5cd8);border-radius:4px;width:0%}}

/* ── CENTER PANEL — Content (60%) ───────────────────────────────── */
.center-panel{{
  margin-left:20%;margin-right:20%;
  min-width:0;padding:28px 28px 48px;
  max-width:none;width:60%
}}

/* ── RIGHT PANEL — Controls (20%) ───────────────────────────────── */
.right-panel{{
  position:fixed;top:52px;right:0;bottom:0;
  width:20%;min-width:180px;max-width:260px;
  background:#fff;border-left:1px solid #e5e7eb;
  overflow-y:auto;z-index:90;
  display:flex;flex-direction:column
}}
.right-panel .panel-header{{
  padding:16px 16px 10px;
  font-size:10px;font-weight:700;color:#57606a;
  text-transform:uppercase;letter-spacing:.8px;
  border-bottom:1px solid #f0f2f5
}}
.rp-block{{padding:12px 14px;border-bottom:1px solid #f0f2f5}}
.rp-block-title{{font-size:11px;font-weight:700;color:#1f2328;margin-bottom:8px}}
.stat-row{{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}}
.stat-row .s-label{{font-size:11px;color:#57606a}}
.stat-row .s-val{{font-size:12px;font-weight:700;color:#1f2328}}
.stat-row .s-val.red{{color:#c0392b}}
.stat-row .s-val.green{{color:#2e7d32}}
.stat-row .s-val.blue{{color:#3b82d4}}
.stat-row .s-val.purple{{color:#7c5cd8}}
.mini-bar-wrap{{margin-bottom:7px}}
.mini-bar-label{{display:flex;justify-content:space-between;font-size:10px;color:#57606a;margin-bottom:2px}}
.mini-bar-track{{height:6px;background:#f0f2f5;border-radius:3px;overflow:hidden}}
.mini-bar-fill{{height:100%;border-radius:3px}}
.alert-card{{
  background:#fff8f8;border:1px solid #f5c0c0;border-left:3px solid #e05c5c;
  border-radius:0 6px 6px 0;padding:8px 10px;margin-bottom:7px;font-size:11px
}}
.alert-card.blue{{background:#f0f5ff;border-color:#b8d0f5;border-left-color:#3b82d4}}
.alert-card.green{{background:#f0faf3;border-color:#b2dfbe;border-left-color:#2e7d32}}
.alert-card strong{{display:block;font-size:11px;color:#1f2328;margin-bottom:2px}}
.alert-card span{{color:#57606a;font-size:10.5px}}
.context-box{{
  background:#f7f8fa;border:1px solid #e5e7eb;border-radius:6px;
  padding:10px;font-size:11px;color:#57606a;line-height:1.5;margin-bottom:7px
}}
.context-box strong{{color:#1f2328}}
.section-active-label{{
  font-size:10px;font-weight:700;color:#3b82d4;text-transform:uppercase;
  letter-spacing:.5px;margin-bottom:4px
}}

/* ── SECTION STYLES ─────────────────────────────────────────────── */
.section{{margin-bottom:36px;scroll-margin-top:72px}}
.section-title{{
  font-size:17px;font-weight:700;color:#1f2328;
  margin-bottom:4px;padding-bottom:10px;
  border-bottom:2px solid #e5e7eb;
  display:flex;align-items:center;gap:10px
}}
.section-title .s-num{{
  background:#3b82d4;color:#fff;font-size:11px;font-weight:700;
  width:24px;height:24px;border-radius:50%;
  display:inline-flex;align-items:center;justify-content:center;flex-shrink:0
}}
.section-sub{{font-size:12px;color:#57606a;margin-bottom:14px}}
.story-intro{{
  background:#f7f8fa;border-left:3px solid #3b82d4;
  border-radius:0 8px 8px 0;padding:10px 14px;
  font-size:12.5px;color:#57606a;line-height:1.6;margin-bottom:16px
}}
.story-intro strong{{color:#1f2328}}

/* ── KPI CARDS ──────────────────────────────────────────────────── */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:4px}}
.kpi{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:14px 16px}}
.kpi .label{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.6px;margin-bottom:5px}}
.kpi .value{{font-size:22px;font-weight:700;color:#1f2328}}
.kpi .sub{{font-size:10px;color:#57606a;margin-top:2px}}
.kpi.red .value{{color:#c0392b}} .kpi.blue .value{{color:#3b82d4}} .kpi.purple .value{{color:#7c5cd8}}

/* ── CHART GRIDS ────────────────────────────────────────────────── */
.chart-grid-2{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}}
.chart-grid-1{{display:grid;grid-template-columns:1fr;gap:14px;margin-bottom:14px}}
.chart-card{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:14px}}
.chart-card img{{width:100%;border-radius:6px;display:block}}
.chart-card .caption{{font-size:11px;color:#57606a;margin-top:8px;text-align:center;font-style:italic}}

/* ── DATA TABLE ─────────────────────────────────────────────────── */
.data-table-wrap{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;margin-bottom:14px}}
.data-table-scroll{{overflow:auto;max-height:360px}}
.data-table-scroll table{{width:max-content;min-width:100%;border-collapse:collapse;font-size:12px}}
.data-table-scroll thead tr th{{
  position:sticky;top:0;z-index:2;
  background:#1f2328;color:#fff;font-weight:600;
  padding:9px 12px;border-right:1px solid #3b3f45;white-space:nowrap
}}
.data-table-scroll tbody tr td{{
  padding:7px 12px;white-space:nowrap;
  border-bottom:1px solid #f0f2f5;border-right:1px solid #f0f2f5
}}
.data-table-scroll tbody tr:nth-child(even) td{{background:#f7f8fa}}
.data-table-scroll tbody tr:hover td{{background:#e8f0fe}}
.data-meta{{
  padding:8px 14px;font-size:11px;color:#57606a;
  border-top:1px solid #e5e7eb;background:#f7f8fa;
  display:flex;justify-content:space-between;align-items:center
}}

/* ── STATS TABLE ─────────────────────────────────────────────────── */
.stats-wrap{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:0;overflow:hidden;margin-bottom:14px}}
.stats-wrap table{{width:100%;border-collapse:collapse;font-size:12px}}
.stats-wrap th{{background:#f7f8fa;color:#57606a;font-weight:600;padding:9px 14px;text-align:left;border-bottom:2px solid #e5e7eb;white-space:nowrap}}
.stats-wrap td{{padding:8px 14px;border-bottom:1px solid #f0f2f5;color:#1f2328}}
.stats-wrap tr:last-child td{{border-bottom:none}}
.stats-wrap tr:hover td{{background:#f7f8fa}}
.badge{{display:inline-block;padding:2px 9px;border-radius:12px;font-size:11px;font-weight:600}}
.badge.red{{background:#fce8e8;color:#c0392b}}
.badge.green{{background:#e8f5e9;color:#2e7d32}}
.badge.blue{{background:#e8f0fe;color:#3b82d4}}
.badge.orange{{background:#fff3e0;color:#e65100}}

/* ── FINDINGS ────────────────────────────────────────────────────── */
.findings-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-bottom:14px}}
.finding{{background:#fff;border:1px solid #e5e7eb;border-left:4px solid #3b82d4;border-radius:0 10px 10px 0;padding:12px 14px}}
.finding.warn{{border-left-color:#e05c5c}}
.finding.ok{{border-left-color:#2e7d32}}
.finding h4{{font-size:12.5px;font-weight:700;margin-bottom:4px}}
.finding p{{font-size:11.5px;color:#57606a}}

/* ── FOOTER ──────────────────────────────────────────────────────── */
footer{{
  text-align:center;padding:20px;font-size:11px;color:#57606a;
  border-top:1px solid #e5e7eb;background:#fff;margin-top:16px
}}

/* ── SCROLL ACTIVE NAV (JS-driven) ───────────────────────────────── */
.nav-item{{transition:background .15s,color .15s,border-left-color .15s}}
</style>
</head>
<body>

<!-- TOP HEADER -->
<div class="top-header">
  <div class="brand">&#128202; HR Attrition <span>Story Report</span></div>
  <div class="meta">IBM Watson HR Dataset &nbsp;|&nbsp; 1,470 Employees &nbsp;|&nbsp; {total_cols} Features &nbsp;|&nbsp; Python Analysis</div>
</div>

<div class="app">

  <!-- ═══════════════════════════════════════════════════════════════
       LEFT PANEL — Navigation
  ═══════════════════════════════════════════════════════════════════ -->
  <div class="left-panel" id="leftPanel">
    <div class="panel-header">&#9776;&nbsp; Story Navigation</div>

    <nav class="nav-story">
      <div class="nav-section-label">The Data</div>
      <a class="nav-item active" href="#sec-dataset" onclick="setActive(this)">
        <span class="nav-icon">&#128196;</span> Dataset Preview
        <span class="nav-num">1,470</span>
      </a>

      <div class="nav-divider"></div>
      <div class="nav-section-label">The Overview</div>
      <a class="nav-item" href="#sec-kpis" onclick="setActive(this)">
        <span class="nav-icon">&#127919;</span> Key Metrics
        <span class="nav-num">8</span>
      </a>

      <div class="nav-divider"></div>
      <div class="nav-section-label">The Story</div>
      <a class="nav-item" href="#sec-attrition" onclick="setActive(this)">
        <span class="nav-icon">&#128683;</span> Who is Leaving?
        <span class="nav-num">3</span>
      </a>
      <a class="nav-item" href="#sec-factors" onclick="setActive(this)">
        <span class="nav-icon">&#128270;</span> Why They Leave
        <span class="nav-num">3</span>
      </a>
      <a class="nav-item" href="#sec-demographics" onclick="setActive(this)">
        <span class="nav-icon">&#128101;</span> Demographics
        <span class="nav-num">3</span>
      </a>
      <a class="nav-item" href="#sec-correlation" onclick="setActive(this)">
        <span class="nav-icon">&#128200;</span> Correlations
        <span class="nav-num">1</span>
      </a>

      <div class="nav-divider"></div>
      <div class="nav-section-label">The Verdict</div>
      <a class="nav-item" href="#sec-roles" onclick="setActive(this)">
        <span class="nav-icon">&#127970;</span> Role Breakdown
        <span class="nav-num">9</span>
      </a>
      <a class="nav-item" href="#sec-findings" onclick="setActive(this)">
        <span class="nav-icon">&#128161;</span> Key Findings
        <span class="nav-num">6</span>
      </a>
    </nav>

    <div class="left-bottom">
      <div>&#128197; Dec 2026 &nbsp;|&nbsp; Python + pandas</div>
      <div class="progress-bar-wrap">
        <div class="progress-label">
          <span>Reading progress</span>
          <span id="progPct">0%</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill" id="progFill"></div>
        </div>
      </div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════════════════════════
       CENTER PANEL — Content
  ═══════════════════════════════════════════════════════════════════ -->
  <main class="center-panel" id="centerPanel">

    <!-- ── SECTION 1: Dataset ───────────────────────────────────────── -->
    <div class="section" id="sec-dataset">
      <div class="section-title">
        <span class="s-num">1</span> Dataset Preview
      </div>
      <div class="story-intro">
        <strong>Where do we start?</strong> Every good analysis begins with understanding the raw data.
        Below is the full cleaned dataset — 1,470 employee records across {total_cols} features.
        Scroll vertically to browse all rows, and horizontally to explore every column.
      </div>
      <div class="data-table-wrap">
        <div class="data-table-scroll">
          <table>{data_table_html}</table>
        </div>
        <div class="data-meta">
          <span>&#128202; {total_rows:,} rows &nbsp;&times;&nbsp; {total_cols} columns &nbsp;|&nbsp; No missing values &nbsp;|&nbsp; No duplicates</span>
          <span>Cleaned &amp; ready for analysis</span>
        </div>
      </div>
    </div>

    <!-- ── SECTION 2: KPIs ──────────────────────────────────────────── -->
    <div class="section" id="sec-kpis">
      <div class="section-title">
        <span class="s-num">2</span> Key Metrics at a Glance
      </div>
      <div class="story-intro">
        <strong>The headline numbers.</strong> Before diving into details, here's what the data tells us at the highest level —
        16.1% of employees left, and those who left earned significantly less than those who stayed.
      </div>
      <div class="kpi-grid">
        <div class="kpi"><div class="label">Total Employees</div><div class="value">1,470</div><div class="sub">Records in dataset</div></div>
        <div class="kpi red"><div class="label">Attrition Rate</div><div class="value">16.1%</div><div class="sub">237 employees left</div></div>
        <div class="kpi blue"><div class="label">Avg Income (All)</div><div class="value">$6,503</div><div class="sub">Overall average</div></div>
        <div class="kpi red"><div class="label">Avg Income (Left)</div><div class="value">$4,787</div><div class="sub">Employees who left</div></div>
        <div class="kpi blue"><div class="label">Avg Income (Stayed)</div><div class="value">$6,833</div><div class="sub">Employees who stayed</div></div>
        <div class="kpi purple"><div class="label">OT Attrition</div><div class="value">30.5%</div><div class="sub">With overtime</div></div>
        <div class="kpi"><div class="label">Average Age</div><div class="value">36.9</div><div class="sub">Years old</div></div>
        <div class="kpi"><div class="label">Avg Tenure</div><div class="value">7.0 yrs</div><div class="sub">Years at company</div></div>
      </div>
    </div>

    <!-- ── SECTION 3: Who is Leaving ───────────────────────────────── -->
    <div class="section" id="sec-attrition">
      <div class="section-title">
        <span class="s-num">3</span> Who is Leaving?
      </div>
      <div class="story-intro">
        <strong>The scale of the problem.</strong> 1 in 6 employees left. Sales is the hardest-hit department,
        and certain job roles face attrition rates approaching 40% — an unsustainable level.
      </div>
      <div class="chart-grid-2">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart1']}" alt="Attrition Pie"/>
          <div class="caption">16.1% overall attrition — 237 out of 1,470 employees left</div>
        </div>
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart2']}" alt="Dept Attrition"/>
          <div class="caption">Sales leads at 20.6%, HR at 19.0%, R&amp;D at 13.8%</div>
        </div>
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart3']}" alt="Job Role Attrition"/>
          <div class="caption">Sales Representatives: 39.8% — nearly 2 in 5 leave. Research Directors: just 2.5%</div>
        </div>
      </div>
    </div>

    <!-- ── SECTION 4: Why They Leave ───────────────────────────────── -->
    <div class="section" id="sec-factors">
      <div class="section-title">
        <span class="s-num">4</span> Why They Leave
      </div>
      <div class="story-intro">
        <strong>The drivers of attrition.</strong> Three factors stand out: overtime, marital status, and job satisfaction.
        Overtime is the strongest single predictor — employees on overtime are <strong>3× more likely</strong> to leave.
      </div>
      <div class="chart-grid-2">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart4']}" alt="Overtime Attrition"/>
          <div class="caption">OT = Yes: 30.5% attrition vs OT = No: just 10.4%</div>
        </div>
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart8']}" alt="Marital Attrition"/>
          <div class="caption">Single employees face the highest attrition rate</div>
        </div>
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart9']}" alt="Job Satisfaction"/>
          <div class="caption">As job satisfaction rises from 1→4, attrition falls sharply — engagement is key</div>
        </div>
      </div>
    </div>

    <!-- ── SECTION 5: Demographics ─────────────────────────────────── -->
    <div class="section" id="sec-demographics">
      <div class="section-title">
        <span class="s-num">5</span> Demographics &amp; Income
      </div>
      <div class="story-intro">
        <strong>The profile of an employee who leaves.</strong> They tend to be younger (20–35), newer to the company
        (under 5 years), and earning significantly less than their peers who stayed.
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart5']}" alt="Income Distribution"/>
          <div class="caption">$2,046/month income gap between leavers ($4,787) and stayers ($6,833)</div>
        </div>
      </div>
      <div class="chart-grid-2">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart6']}" alt="Age Distribution"/>
          <div class="caption">Younger employees (20–35) leave far more than older staff</div>
        </div>
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart7']}" alt="Years at Company"/>
          <div class="caption">Most leavers have &lt;5 years tenure — early engagement is critical</div>
        </div>
      </div>
    </div>

    <!-- ── SECTION 6: Correlations ─────────────────────────────────── -->
    <div class="section" id="sec-correlation">
      <div class="section-title">
        <span class="s-num">6</span> Feature Correlations
      </div>
      <div class="story-intro">
        <strong>How variables relate to each other.</strong> Understanding correlations helps identify confounding factors.
        MonthlyIncome correlates strongly with TotalWorkingYears and JobLevel — seniority drives pay.
      </div>
      <div class="chart-grid-1">
        <div class="chart-card">
          <img src="data:image/png;base64,{imgs['chart10']}" alt="Correlation Heatmap"/>
          <div class="caption">Key positive correlations: TotalWorkingYears↔MonthlyIncome, YearsAtCompany↔YearsWithCurrManager</div>
        </div>
      </div>
    </div>

    <!-- ── SECTION 7: Role Breakdown ───────────────────────────────── -->
    <div class="section" id="sec-roles">
      <div class="section-title">
        <span class="s-num">7</span> Attrition by Job Role
      </div>
      <div class="story-intro">
        <strong>Not all roles are equal.</strong> Risk is highly concentrated in a few roles.
        The top 3 risky roles account for the bulk of attrition — targeted retention programs here will have the highest ROI.
      </div>
      <div class="stats-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th><th>Job Role</th><th>Dept</th><th>Attrition Rate</th><th>Risk Level</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>1</td><td>Sales Representative</td><td>Sales</td><td><strong>39.8%</strong></td><td><span class="badge red">Very High</span></td></tr>
            <tr><td>2</td><td>Laboratory Technician</td><td>R&amp;D</td><td><strong>23.9%</strong></td><td><span class="badge red">High</span></td></tr>
            <tr><td>3</td><td>Human Resources</td><td>HR</td><td><strong>23.1%</strong></td><td><span class="badge red">High</span></td></tr>
            <tr><td>4</td><td>Sales Executive</td><td>Sales</td><td>17.5%</td><td><span class="badge orange">Medium</span></td></tr>
            <tr><td>5</td><td>Research Scientist</td><td>R&amp;D</td><td>16.1%</td><td><span class="badge orange">Medium</span></td></tr>
            <tr><td>6</td><td>Healthcare Representative</td><td>R&amp;D</td><td>6.9%</td><td><span class="badge green">Low</span></td></tr>
            <tr><td>7</td><td>Manufacturing Director</td><td>R&amp;D</td><td>6.9%</td><td><span class="badge green">Low</span></td></tr>
            <tr><td>8</td><td>Manager</td><td>Mixed</td><td>4.9%</td><td><span class="badge green">Low</span></td></tr>
            <tr><td>9</td><td>Research Director</td><td>R&amp;D</td><td>2.5%</td><td><span class="badge green">Very Low</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ── SECTION 8: Key Findings ─────────────────────────────────── -->
    <div class="section" id="sec-findings">
      <div class="section-title">
        <span class="s-num">8</span> Key Findings &amp; Recommendations
      </div>
      <div class="story-intro">
        <strong>The bottom line.</strong> Five actionable insights emerge from this analysis.
        Address overtime, compensation, and early-career engagement first — these will have the greatest impact on retention.
      </div>
      <div class="findings-grid">
        <div class="finding warn">
          <h4>&#9888; Overtime is a Red Flag</h4>
          <p>30.5% of OT employees leave — 3× higher than non-OT. Reducing mandatory overtime is the single highest-impact action.</p>
        </div>
        <div class="finding warn">
          <h4>&#9888; Sales Team at Risk</h4>
          <p>Sales Reps leave at 39.8%. Combined with 20.6% dept rate, the entire sales function needs urgent retention programs.</p>
        </div>
        <div class="finding warn">
          <h4>&#9888; Compensation Gap</h4>
          <p>Leavers earn $4,787/mo vs $6,833 for stayers — a $2,046 gap. Compensation benchmarking is overdue.</p>
        </div>
        <div class="finding">
          <h4>&#128204; Early Career is Vulnerable</h4>
          <p>Age 20–35 and &lt;5 years tenure = highest risk. Structured onboarding and mentoring programs can close this gap.</p>
        </div>
        <div class="finding">
          <h4>&#128204; Satisfaction Drives Retention</h4>
          <p>Low job satisfaction (level 1) strongly predicts exit. Regular pulse surveys and manager training are needed.</p>
        </div>
        <div class="finding ok">
          <h4>&#10003; Data Quality: Excellent</h4>
          <p>No missing values, no duplicates in 1,470 records. 3 constant columns removed. Ready for predictive modelling.</p>
        </div>
      </div>
    </div>

    <footer>
      Analysis powered by Python (pandas, matplotlib) &nbsp;|&nbsp; IBM Watson HR Dataset &nbsp;|&nbsp; Made with IBM Bob
    </footer>
  </main>

  <!-- ═══════════════════════════════════════════════════════════════
       RIGHT PANEL — Controls & Context
  ═══════════════════════════════════════════════════════════════════ -->
  <aside class="right-panel" id="rightPanel">
    <div class="panel-header">&#127919;&nbsp; Controls &amp; Context</div>

    <!-- Active Section Context -->
    <div class="rp-block">
      <div class="section-active-label" id="rpSectionLabel">&#11835; Dataset Preview</div>
      <div class="context-box" id="rpContext">
        You are viewing the <strong>raw cleaned dataset</strong>. Scroll the table vertically to browse all 1,470 rows, and horizontally to explore all {total_cols} columns.
      </div>
    </div>

    <!-- Attrition Snapshot -->
    <div class="rp-block">
      <div class="rp-block-title">&#128683; Attrition Snapshot</div>
      <div class="stat-row"><span class="s-label">Total Employees</span><span class="s-val">1,470</span></div>
      <div class="stat-row"><span class="s-label">Left (Yes)</span><span class="s-val red">237 (16.1%)</span></div>
      <div class="stat-row"><span class="s-label">Stayed (No)</span><span class="s-val green">1,233 (83.9%)</span></div>

      <div style="margin-top:10px">
        <div class="mini-bar-wrap">
          <div class="mini-bar-label"><span>Sales Dept</span><span>20.6%</span></div>
          <div class="mini-bar-track"><div class="mini-bar-fill" style="width:20.6%;background:#e05c5c"></div></div>
        </div>
        <div class="mini-bar-wrap">
          <div class="mini-bar-label"><span>HR Dept</span><span>19.0%</span></div>
          <div class="mini-bar-track"><div class="mini-bar-fill" style="width:19%;background:#e05c5c"></div></div>
        </div>
        <div class="mini-bar-wrap">
          <div class="mini-bar-label"><span>R&amp;D Dept</span><span>13.8%</span></div>
          <div class="mini-bar-track"><div class="mini-bar-fill" style="width:13.8%;background:#3b82d4"></div></div>
        </div>
      </div>
    </div>

    <!-- Top Risk Roles -->
    <div class="rp-block">
      <div class="rp-block-title">&#128683; Top Risk Roles</div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>Sales Rep</span><span style="color:#c0392b;font-weight:700">39.8%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:39.8%;background:#c0392b"></div></div>
      </div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>Lab Technician</span><span style="color:#e05c5c;font-weight:700">23.9%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:23.9%;background:#e05c5c"></div></div>
      </div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>HR</span><span style="color:#e05c5c;font-weight:700">23.1%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:23.1%;background:#e05c5c"></div></div>
      </div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>Sales Executive</span><span>17.5%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:17.5%;background:#f59e0b"></div></div>
      </div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>Research Scientist</span><span>16.1%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:16.1%;background:#f59e0b"></div></div>
      </div>
      <div class="mini-bar-wrap">
        <div class="mini-bar-label"><span>Research Director</span><span style="color:#2e7d32">2.5%</span></div>
        <div class="mini-bar-track"><div class="mini-bar-fill" style="width:2.5%;background:#2e7d32"></div></div>
      </div>
    </div>

    <!-- Key Alerts -->
    <div class="rp-block">
      <div class="rp-block-title">&#128276; Key Alerts</div>
      <div class="alert-card">
        <strong>&#9888; Overtime Risk</strong>
        <span>OT employees: 30.5% attrition vs 10.4% non-OT</span>
      </div>
      <div class="alert-card">
        <strong>&#9888; Pay Gap</strong>
        <span>Leavers earn $2,046 less/month than stayers</span>
      </div>
      <div class="alert-card blue">
        <strong>&#128204; Early Tenure</strong>
        <span>Most leavers have &lt;5 years at company</span>
      </div>
      <div class="alert-card green">
        <strong>&#10003; Data Clean</strong>
        <span>0 missing values, 0 duplicates</span>
      </div>
    </div>

    <!-- Income Comparison -->
    <div class="rp-block">
      <div class="rp-block-title">&#128181; Income Comparison</div>
      <div class="stat-row"><span class="s-label">Overall Avg</span><span class="s-val blue">$6,503</span></div>
      <div class="stat-row"><span class="s-label">Stayers Avg</span><span class="s-val green">$6,833</span></div>
      <div class="stat-row"><span class="s-label">Leavers Avg</span><span class="s-val red">$4,787</span></div>
      <div class="stat-row"><span class="s-label">Gap</span><span class="s-val red">-$2,046</span></div>
    </div>

  </aside>

</div>

<script>
// ── Active nav on click ────────────────────────────────────────────
function setActive(el) {{
  document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
  el.classList.add('active');
}}

// ── Section context map ────────────────────────────────────────────
const sectionCtx = {{
  'sec-dataset':     ['&#11835; Dataset Preview',    'You are viewing the <strong>raw cleaned dataset</strong>. Scroll vertically to browse all 1,470 rows, and horizontally to see all {total_cols} columns.'],
  'sec-kpis':        ['&#127919; Key Metrics',        'High-level KPIs. The 16.1% attrition rate and $2,046 income gap are the two headline numbers to remember.'],
  'sec-attrition':   ['&#128683; Who is Leaving?',   'Attrition by department and job role. Sales is the hardest-hit — 39.8% of Sales Representatives leave.'],
  'sec-factors':     ['&#128270; Why They Leave',     'The <strong>3 key drivers</strong>: Overtime (30.5%), marital status (single highest), and low job satisfaction.'],
  'sec-demographics':['&#128101; Demographics',       'Profile of a leaver: age 20–35, &lt;5 years tenure, earning $4,787/mo. Compensation and engagement are the levers.'],
  'sec-correlation': ['&#128200; Correlations',       'MonthlyIncome correlates strongly with TotalWorkingYears and JobLevel. Seniority is the main pay driver.'],
  'sec-roles':       ['&#127970; Role Breakdown',     'Top 3 risky roles: Sales Rep (39.8%), Lab Technician (23.9%), HR (23.1%). These 3 roles need targeted programs.'],
  'sec-findings':    ['&#128161; Key Findings',       'All 5 actionable findings. Start with <strong>overtime reduction</strong> and <strong>pay benchmarking</strong> for maximum impact.'],
}};

// ── Scroll-spy: update nav + right panel context ───────────────────
const sections = document.querySelectorAll('.section[id]');
const navItems = document.querySelectorAll('.nav-item');

function onScroll() {{
  // Progress bar
  const cp = document.getElementById('centerPanel');
  const scrollTop = window.scrollY - 52;
  const totalH = document.body.scrollHeight - window.innerHeight;
  const pct = Math.min(100, Math.round((window.scrollY / totalH) * 100));
  document.getElementById('progFill').style.width = pct + '%';
  document.getElementById('progPct').textContent = pct + '%';

  // Active section detection
  let current = '';
  sections.forEach(sec => {{
    const rect = sec.getBoundingClientRect();
    if (rect.top <= 90) current = sec.id;
  }});
  if (!current) current = 'sec-dataset';

  navItems.forEach(nav => {{
    nav.classList.remove('active');
    if (nav.getAttribute('href') === '#' + current) nav.classList.add('active');
  }});

  // Right panel context update
  if (sectionCtx[current]) {{
    document.getElementById('rpSectionLabel').innerHTML = sectionCtx[current][0];
    document.getElementById('rpContext').innerHTML      = sectionCtx[current][1];
  }}
}}

window.addEventListener('scroll', onScroll, {{passive: true}});
onScroll();
</script>

</body>
</html>"""

with open('HR_Attrition_Report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("3-panel HTML report saved: HR_Attrition_Report.html")
