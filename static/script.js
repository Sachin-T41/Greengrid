const $ = (id) => document.getElementById(id);
function safeText(value) { return String(value ?? ''); }
function statusClass(status) {
  const s = safeText(status).toLowerCase();
  return ['operational', 'warning', 'offline'].includes(s) ? s : 'warning';
}
function renderFacilities(facilities) {
  const body = $('facility-rows');
  body.replaceChildren();
  for (const facility of facilities) {
    const percent = facility.target_kw > 0 ? Math.max(0, Math.min(100, facility.generation_kw / facility.target_kw * 100)) : 0;
    const row = document.createElement('tr');
    const cells = [
      [facility.name, facility.location],
      [`${facility.generation_kw} kW`],
      [`${facility.target_kw} kW`],
      [`${Math.round(percent)}% of target`],
      [facility.status]
    ];
    cells.forEach((parts, i) => {
      const cell = document.createElement('td');
      if (i === 0) {
        const title = document.createElement('div'); title.className = 'facility-name'; title.textContent = safeText(parts[0]);
        const subtitle = document.createElement('div'); subtitle.className = 'facility-location'; subtitle.textContent = safeText(parts[1]);
        cell.append(title, subtitle);
      } else if (i === 3) {
        const bar = document.createElement('div'); bar.className = 'bar';
        const fill = document.createElement('div'); fill.className = `fill ${statusClass(facility.status)}`; fill.style.width = `${percent}%`; bar.append(fill);
        const label = document.createElement('span'); label.className = 'percent'; label.textContent = parts[0]; cell.append(bar, label);
      } else if (i === 4) {
        const badge = document.createElement('span'); badge.className = `status ${statusClass(facility.status)}`; badge.textContent = safeText(parts[0]); cell.append(badge);
      } else { cell.textContent = safeText(parts[0]); }
      row.append(cell);
    });
    body.append(row);
  }
}
async function refreshDashboard() {
  try {
    const [dataResponse, healthResponse] = await Promise.all([
      fetch('/api/facilities', {cache: 'no-store'}),
      fetch('/health', {cache: 'no-store'})
    ]);
    if (!dataResponse.ok) throw new Error('Facility API unavailable');
    const data = await dataResponse.json();
    renderFacilities(data.facilities);
    $('total-facilities').textContent = data.summary.total_facilities;
    $('total-generation').textContent = data.summary.total_generation_kw.toLocaleString();
    $('offline-count').textContent = data.summary.offline_facilities;
    $('target-total').textContent = `Target: ${data.summary.total_target_kw.toLocaleString()} kW`;
    $('facility-count').textContent = `${data.facilities.length} facilities`;
    $('app-version').textContent = data.version;
    const healthy = healthResponse.ok;
    $('health-status').textContent = healthy ? 'Healthy' : 'Unhealthy';
    $('health-indicator').className = `health-indicator ${healthy ? 'healthy' : 'unhealthy'}`;
    $('updated').textContent = `Updated ${new Date().toLocaleTimeString()}`;
  } catch (error) {
    $('health-status').textContent = 'Unavailable';
    $('health-indicator').className = 'health-indicator unhealthy';
    $('facility-rows').replaceChildren();
    const row = document.createElement('tr'); const cell = document.createElement('td');
    cell.colSpan = 5; cell.textContent = 'Unable to load facility data. Please try refreshing.'; row.append(cell); $('facility-rows').append(row);
    $('updated').textContent = 'Data refresh failed';
    console.error('Dashboard refresh failed:', error);
  }
}
$('refresh').addEventListener('click', refreshDashboard);
refreshDashboard();
setInterval(refreshDashboard, 30000);
