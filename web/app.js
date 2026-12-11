const nf = new Intl.NumberFormat('fr-FR');
const A = '#4f6bff', B = '#a855f7';
const DAYS = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'];

fetch('data.json').then((r) => r.json()).then(render);

function render(d) {
  const k = d.kpis;
  document.getElementById('k-total').textContent = nf.format(k.total);
  document.getElementById('k-counters').textContent = k.counters;
  document.getElementById('k-period').textContent = `${k.first_day} → ${k.last_day}`;
  document.getElementById('k-record').textContent = nf.format(k.record_total);
  document.querySelector('#k-record').insertAdjacentHTML('afterend', `<span>${k.record_day}</span>`);

  Chart.defaults.font.family = 'system-ui, sans-serif';
  Chart.defaults.color = '#6b7280';
  const grid = { color: '#eef0f5' };

  new Chart('daily', {
    type: 'line',
    data: {
      labels: d.daily.map((x) => x.d),
      datasets: [
        { label: 'Par jour', data: d.daily.map((x) => x.total), borderColor: A + '55', pointRadius: 0, borderWidth: 1 },
        { label: 'Moyenne 7 jours', data: d.daily.map((x) => x.avg7), borderColor: B, pointRadius: 0, borderWidth: 2.5 },
      ],
    },
    options: { interaction: { mode: 'index', intersect: false }, scales: { x: { ticks: { maxTicksLimit: 8 }, grid: { display: false } }, y: { grid } } },
  });

  const kinds = ['semaine', 'weekend'];
  new Chart('hourly', {
    type: 'line',
    data: {
      labels: [...Array(24).keys()].map((h) => h + ' h'),
      datasets: kinds.map((kd, i) => ({
        label: kd, borderColor: [A, B][i], backgroundColor: [A, B][i] + '22', fill: true, tension: .35, pointRadius: 0,
        data: d.hourly.filter((x) => x.kind === kd).map((x) => x.avg_total),
      })),
    },
    options: { scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 12 } }, y: { grid } } },
  });

  new Chart('monthly', {
    type: 'bar',
    data: { labels: d.monthly.map((x) => x.month), datasets: [{ data: d.monthly.map((x) => x.total), backgroundColor: A, borderRadius: 6 }] },
    options: { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid } } },
  });

  new Chart('top', {
    type: 'bar',
    data: { labels: d.top.map((x) => x.name), datasets: [{ data: d.top.map((x) => x.total), backgroundColor: B, borderRadius: 4 }] },
    options: { indexAxis: 'y', plugins: { legend: { display: false } }, scales: { y: { ticks: { font: { size: 10 } }, grid: { display: false } }, x: { grid } } },
  });

  heatmap(d.heatmap);

  if (window.L) {
    const map = L.map('map').setView([48.8566, 2.3522], 12);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap' }).addTo(map);
    const max = Math.max(...d.top.map((x) => x.total));
    d.top.filter((x) => x.lat).forEach((x) =>
      L.circleMarker([x.lat, x.lon], { radius: 6 + 16 * Math.sqrt(x.total / max), color: B, fillColor: A, fillOpacity: .55, weight: 1 })
        .bindTooltip(`${x.name}<br>${nf.format(x.total)} passages`).addTo(map));
  }
}

function heatmap(cells) {
  const el = document.getElementById('heat');
  const max = Math.max(...cells.map((c) => c.avg_total));
  const at = (dow, h) => cells.find((c) => c.dow === dow && c.hour === h)?.avg_total ?? 0;
  el.innerHTML = '<span></span>' + [...Array(24).keys()].map((h) => `<span>${h % 3 === 0 ? h : ''}</span>`).join('');
  DAYS.forEach((name, dow) => {
    el.insertAdjacentHTML('beforeend', `<span>${name}</span>`);
    for (let h = 0; h < 24; h++) {
      const v = at(dow, h);
      el.insertAdjacentHTML('beforeend', `<i title="${name} ${h} h : ${nf.format(v)}" style="background:rgba(79,107,255,${(v / max).toFixed(2)})"></i>`);
    }
  });
}
