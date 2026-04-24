/* ═══════════════════════════════════════════════════════════════════════
   Gig Economy Rider Dashboard — Main Application
   ═══════════════════════════════════════════════════════════════════════ */

// Chart.js defaults
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 11;
Chart.defaults.plugins.legend.labels.padding = 12;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15,23,42,0.95)';
Chart.defaults.plugins.tooltip.titleFont = { weight: '600' };
Chart.defaults.plugins.tooltip.padding = 10;
Chart.defaults.plugins.tooltip.cornerRadius = 8;
Chart.defaults.plugins.tooltip.borderColor = 'rgba(255,255,255,0.1)';
Chart.defaults.plugins.tooltip.borderWidth = 1;

const COLORS = {
  blue: '#3b82f6', orange: '#f97316', green: '#10b981',
  red: '#ef4444', purple: '#8b5cf6', cyan: '#06b6d4',
  amber: '#f59e0b', pink: '#ec4899', teal: '#14b8a6',
  palette: ['#3b82f6','#f97316','#10b981','#ef4444','#8b5cf6','#06b6d4','#f59e0b','#ec4899'],
  likert5: ['#10b981','#6ee7b7','#fcd34d','#f97316','#ef4444'],
  likert5r: ['#ef4444','#f97316','#fcd34d','#6ee7b7','#10b981'],
};

let DATA = null;

// ── NAV ──────────────────────────────────────────────────────────────────
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('sec-' + btn.dataset.section).classList.add('active');
  });
});

// ── DATA LOAD ────────────────────────────────────────────────────────────
fetch('data/dashboard_data.json')
  .then(r => r.json())
  .then(d => { DATA = d; buildDashboard(); })
  .catch(e => console.error('Data load failed:', e));

// ── HELPERS ──────────────────────────────────────────────────────────────
function makeBar(id, labels, data, color, horizontal = false) {
  const short = labels.map(l => l.length > 25 ? l.slice(0,22)+'...' : l);
  return new Chart(document.getElementById(id), {
    type: 'bar',
    data: {
      labels: short,
      datasets: [{ data, backgroundColor: color, borderRadius: 6, borderSkipped: false, maxBarThickness: 40 }]
    },
    options: {
      indexAxis: horizontal ? 'y' : 'x',
      responsive: true, maintainAspectRatio: true, aspectRatio: horizontal ? 1.4 : 1.6,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: !horizontal } },
        y: { grid: { display: horizontal }, beginAtZero: true }
      }
    }
  });
}

function makeDoughnut(id, labels, data, colors) {
  const short = labels.map(l => l.length > 30 ? l.slice(0,27)+'...' : l);
  return new Chart(document.getElementById(id), {
    type: 'doughnut',
    data: {
      labels: short,
      datasets: [{ data, backgroundColor: colors || COLORS.palette, borderColor: '#111827', borderWidth: 2 }]
    },
    options: {
      responsive: true, maintainAspectRatio: true, aspectRatio: 1.4,
      cutout: '55%',
      plugins: {
        legend: { position: 'bottom', labels: { padding: 10 } }
      }
    }
  });
}

function makeGroupedBar(id, labels, datasets, aspect) {
  return new Chart(document.getElementById(id), {
    type: 'bar',
    data: { labels, datasets },
    options: {
      responsive: true, maintainAspectRatio: true, aspectRatio: aspect || 1.6,
      plugins: { legend: { position: 'top' } },
      scales: { y: { beginAtZero: true } }
    }
  });
}

function pFmt(p) {
  if (p < 0.001) return '<0.001';
  if (p < 0.01) return p.toFixed(3);
  return p.toFixed(4);
}
function pClass(p) { return p < 0.05 ? 'p-sig' : 'p-nonsig'; }

// ── BUILD ────────────────────────────────────────────────────────────────
function buildDashboard() {
  const d = DATA;

  // KPIs
  const kpis = [
    { label: 'Total Respondents', value: d.total_respondents, sub: 'Unique survey responses' },
    { label: 'Avg Monthly Income', value: 'PKR ' + d.kpi.avg_income.toLocaleString(), sub: 'After platform fees' },
    { label: 'Avg Daily Hours', value: d.kpi.avg_hours_day + 'h', sub: 'Per working day' },
    { label: 'Satisfied (%)', value: d.kpi.pct_satisfied + '%', sub: 'Scored 4-5 / 5' },
    { label: 'High Stress (%)', value: d.kpi.pct_high_stress + '%', sub: 'Stress index >= 0.6' },
    { label: 'In Deficit (%)', value: d.kpi.pct_deficit + '%', sub: 'Income < Expenditure' },
  ];
  const kpiGrid = document.getElementById('kpi-grid');
  kpis.forEach(k => {
    kpiGrid.innerHTML += `<div class="kpi-card"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.value}</div><div class="kpi-sub">${k.sub}</div></div>`;
  });

  // ── OVERVIEW ───────────────────────────────────────────────────────────
  makeDoughnut('ch-emp-overview', d.employment_type.labels, d.employment_type.values,
    [COLORS.blue, COLORS.orange]);
  makeBar('ch-sat-overview', d.job_satisfaction.labels, d.job_satisfaction.values, COLORS.likert5r);
  makeBar('ch-health-overview', d.health_prevalence.labels, d.health_prevalence.values, COLORS.red, true);
  makeDoughnut('ch-suf-overview', d.income_sufficient.labels, d.income_sufficient.values,
    [COLORS.green, COLORS.amber, COLORS.red]);

  // ── DEMOGRAPHICS ──────────────────────────────────────────────────────
  makeBar('ch-age', d.age.labels, d.age.values, COLORS.blue);
  makeDoughnut('ch-edu', d.education.labels, d.education.values);
  makeDoughnut('ch-marital', d.marital_status.labels, d.marital_status.values,
    [COLORS.blue, COLORS.orange, COLORS.green]);
  makeBar('ch-migration', d.migration.labels, d.migration.values,
    [COLORS.blue, COLORS.orange]);

  // ── WORKING CONDITIONS ────────────────────────────────────────────────
  // Hours histogram (approximate with bar)
  const hourBins = {};
  d.daily_hours.values.forEach(v => {
    const bin = Math.floor(v);
    hourBins[bin] = (hourBins[bin] || 0) + 1;
  });
  const hKeys = Object.keys(hourBins).sort((a,b) => a-b);
  makeBar('ch-hours', hKeys.map(k => k+'h'), hKeys.map(k => hourBins[k]), COLORS.blue);
  makeBar('ch-days', d.days_per_week.labels.map(String), d.days_per_week.values, COLORS.orange);
  makeBar('ch-autonomy', d.schedule_autonomy.labels, d.schedule_autonomy.values, COLORS.green);
  makeBar('ch-jobtype', d.job_type.labels, d.job_type.values,
    [COLORS.green, COLORS.orange, COLORS.purple]);

  // ── FINANCE ────────────────────────────────────────────────────────────
  makeDoughnut('ch-sufficient', d.income_sufficient.labels, d.income_sufficient.values,
    [COLORS.green, COLORS.amber, COLORS.red]);
  makeBar('ch-savings', d.savings_frequency.labels, d.savings_frequency.values, COLORS.likert5r);
  makeDoughnut('ch-variability', d.income_variability.labels, d.income_variability.values);

  // Benefits grouped bar
  makeGroupedBar('ch-benefits', d.benefits.labels, [
    { label: 'Platform Worker', data: d.benefits.platform, backgroundColor: COLORS.blue, borderRadius: 4, maxBarThickness: 30 },
    { label: 'Formally Employed', data: d.benefits.employed, backgroundColor: COLORS.orange, borderRadius: 4, maxBarThickness: 30 },
  ]);

  // Mann-Whitney table
  const mwTbl = document.getElementById('tbl-mw');
  let mwHtml = '<thead><tr><th>Variable</th><th>Median (Platform)</th><th>Median (Employed)</th><th>U</th><th>p-value</th></tr></thead><tbody>';
  for (const [k, v] of Object.entries(d.mann_whitney)) {
    const name = k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    mwHtml += `<tr><td>${name}</td><td>${v.median_platform}</td><td>${v.median_employed}</td><td>${v.U}</td><td class="${pClass(v.p)}">${pFmt(v.p)}</td></tr>`;
  }
  mwTbl.innerHTML = mwHtml + '</tbody>';

  // ── HEALTH ─────────────────────────────────────────────────────────────
  makeBar('ch-health-prev', d.health_prevalence.labels, d.health_prevalence.values, COLORS.red, true);

  // WBI grouped
  const wbiTypes = Object.keys(d.wellbeing_stress_index.by_type);
  makeGroupedBar('ch-wbi', ['Mean', 'Median'], wbiTypes.map((t, i) => ({
    label: t,
    data: [d.wellbeing_stress_index.by_type[t].mean, d.wellbeing_stress_index.by_type[t].median],
    backgroundColor: [COLORS.blue, COLORS.orange][i],
    borderRadius: 4, maxBarThickness: 40,
  })));

  makeBar('ch-exhaust', d.physical_exhaustion.labels, d.physical_exhaustion.values, COLORS.likert5);
  makeBar('ch-stress', d.mental_stress.labels, d.mental_stress.values, COLORS.likert5);
  makeBar('ch-burnout', d.burnout.labels, d.burnout.values, COLORS.likert5);

  // ── PERCEPTIONS ────────────────────────────────────────────────────────
  makeBar('ch-satisfaction', d.job_satisfaction.labels, d.job_satisfaction.values, COLORS.likert5r);
  makeBar('ch-security', d.job_security.labels, d.job_security.values, COLORS.likert5r);
  makeBar('ch-tenure', d.tenure.labels, d.tenure.values, COLORS.palette);
  if (d.prefers_fixed_job) {
    makeDoughnut('ch-fixedjob', d.prefers_fixed_job.labels, d.prefers_fixed_job.values,
      [COLORS.blue, COLORS.orange, COLORS.green]);
  }

  // Chi-square table
  const chiTbl = document.getElementById('tbl-chi');
  let chiHtml = '<thead><tr><th>Variable</th><th>&chi;&sup2;</th><th>df</th><th>N</th><th>p-value</th></tr></thead><tbody>';
  for (const [k, v] of Object.entries(d.chi_square)) {
    const name = k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    chiHtml += `<tr><td>${name}</td><td>${v.chi2}</td><td>${v.dof}</td><td>${v.n}</td><td class="${pClass(v.p)}">${pFmt(v.p)}</td></tr>`;
  }
  chiTbl.innerHTML = chiHtml + '</tbody>';

  // ── MODELS ─────────────────────────────────────────────────────────────
  // AUC comparison
  const cvAuc = d.model_results.cross_val_auc;
  const modelNames = Object.keys(cvAuc.job_satisfaction);
  makeGroupedBar('ch-model-auc', modelNames, [
    { label: 'Job Satisfaction', data: modelNames.map(m => cvAuc.job_satisfaction[m].auc_mean),
      backgroundColor: COLORS.blue, borderRadius: 4, maxBarThickness: 40 },
    { label: 'Physical Exhaustion', data: modelNames.map(m => cvAuc.exhaustion[m].auc_mean),
      backgroundColor: COLORS.orange, borderRadius: 4, maxBarThickness: 40 },
  ], 2.2);

  // Feature importance
  const fi = d.model_results.feature_importance;
  function makeFI(id, fiData) {
    const entries = Object.entries(fiData).sort((a,b) => a[1] - b[1]);
    const labels = entries.map(e => e[0].replace(/_/g, ' '));
    const values = entries.map(e => +(e[1]*100).toFixed(1));
    const colors = values.map(v => {
      const max = Math.max(...values);
      const t = v / max;
      return `rgba(59,130,246,${0.3 + t*0.7})`;
    });
    makeBar(id, labels, values, colors, true);
  }
  makeFI('ch-fi-sat', fi['High Job Satisfaction']);
  makeFI('ch-fi-exh', fi['High Physical Exhaustion']);

  console.log('Dashboard loaded successfully.');
}
