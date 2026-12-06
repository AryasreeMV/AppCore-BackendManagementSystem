// API Monitoring charts - data comes from {{ chart_data|json_script:"mon-data" }}
(function () {
  const d = JSON.parse(document.getElementById('mon-data').textContent);
  Chart.defaults.font.family = "'Inter', sans-serif"; Chart.defaults.color = '#64748b';
  const grid = { color: '#eef1f7' };
  new Chart(document.getElementById('reqChart'), { type: 'line', data: { labels: d.hours, datasets: [
    { label: 'Requests', data: d.requests, borderColor: '#4f46e5', backgroundColor: '#4f46e522', fill: true, tension: .4, pointRadius: 0, borderWidth: 2.5 },
    { label: 'Errors', data: d.errors, borderColor: '#ef4444', tension: .4, pointRadius: 0, borderWidth: 2 }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } }, scales: { x: { grid: { display: false } }, y: { grid, beginAtZero: true } } } });
  new Chart(document.getElementById('epChart'), { type: 'bar', data: { labels: d.endpoints, datasets: [{ data: d.endpoint_counts, backgroundColor: '#14b8a6', borderRadius: 6 }] },
    options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid }, y: { grid: { display: false } } } } });
})();
