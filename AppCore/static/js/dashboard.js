// Reads chart data sent by the Django view via {{ chart_data|json_script }}
(function () {
  const data = JSON.parse(document.getElementById('chart-data').textContent);
  const primary = '#4f46e5', teal = '#14b8a6', grid = '#eef1f7';
  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = '#64748b';
  const base = { responsive: true, maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: { x: { grid: { display: false } }, y: { grid: { color: grid }, beginAtZero: true } } };

  const line = (id, labels, values, color) => new Chart(document.getElementById(id), {
    type: 'line',
    data: { labels, datasets: [{ data: values, borderColor: color, backgroundColor: color + '22',
      fill: true, tension: .4, pointRadius: 0, borderWidth: 2.5 }] },
    options: base });

  line('growthChart', data.labels, data.growth, primary);
  line('apiChart', data.labels, data.api, teal);
  new Chart(document.getElementById('loginChart'), {
    type: 'bar',
    data: { labels: data.labels, datasets: [{ data: data.logins, backgroundColor: primary, borderRadius: 6 }] },
    options: base });
})();
