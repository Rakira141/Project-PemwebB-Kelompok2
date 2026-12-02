const map = L.map("weather-map", {
  scrollWheelZoom: true,
  zoomControl: true,
});

L.tileLayer(
  "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
  {
    maxZoom: 18,
    attribution: "&copy; OpenStreetMap contributors",
  }
).addTo(map);

const escapeHTML = (value) => String(value ?? "-").replace(
  /[&<>"']/g,
  (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[character]
);

const toNumber = (value) =>
  value === null || value === "" ? Number.NaN : Number(value);
const temperatures = weatherPoints
  .map((point) => toNumber(point.suhu_sekarang))
  .filter(Number.isFinite);
const minimumTemperature = temperatures.length
  ? Math.min(...temperatures)
  : 0;
const maximumTemperature = temperatures.length
  ? Math.max(...temperatures)
  : 0;
const colorStops = [
  [37, 99, 235],
  [6, 182, 212],
  [245, 158, 11],
  [220, 38, 38],
];

const temperatureColor = (temperature) => {
  const ratio = maximumTemperature > minimumTemperature
    ? Math.max(
        0,
        Math.min(
          1,
          (temperature - minimumTemperature) /
            (maximumTemperature - minimumTemperature)
        )
      )
    : 0.5;
  const segment = Math.min(
    colorStops.length - 2,
    Math.floor(ratio * (colorStops.length - 1))
  );
  const progress = ratio * (colorStops.length - 1) - segment;
  const color = colorStops[segment].map((channel, index) =>
    Math.round(
      channel + (colorStops[segment + 1][index] - channel) * progress
    )
  );
  return `#${color.map((channel) => channel.toString(16).padStart(2, "0")).join("")}`;
};

const bounds = [];
weatherPoints.forEach((point) => {
  const latitude = toNumber(point.latitude);
  const longitude = toNumber(point.longitude);
  const temperature = toNumber(point.suhu_sekarang);
  const humidity = toNumber(point.kelembapan_sekarang);
  if (![latitude, longitude, temperature, humidity].every(Number.isFinite)) {
    return;
  }

  const isUnsoed = point.kecamatan === "Purwokerto Utara";
  const radius = Math.max(8, Math.min(13, 6 + humidity / 20));
  const marker = L.circleMarker([latitude, longitude], {
    radius: isUnsoed ? radius + 2 : radius,
    color: isUnsoed ? "#9edff7" : "#16171b",
    weight: isUnsoed ? 3 : 2,
    fillColor: temperatureColor(temperature),
    fillOpacity: 0.96,
  }).addTo(map);

  const district = escapeHTML(point.kecamatan);
  const area = escapeHTML(`${point.kabupaten} · ${point.wilayah}`);
  const coverage = escapeHTML(point.kelurahan_utama);
  const rain = toNumber(point.hujan_sekarang);
  const wind = toNumber(point.angin_sekarang);

  marker.bindTooltip(`${district} · ${temperature.toFixed(1)} °C`);
  marker.bindPopup(`
    <div class="weather-popup">
      <h3>${district}</h3>
      <div class="popup-area">${area}</div>
      <div class="popup-temperature">${temperature.toFixed(1)} °C</div>
      <div class="popup-detail">
        Kelembapan: ${humidity.toFixed(0)}%<br>
        Hujan saat ini: ${Number.isFinite(rain) ? rain.toFixed(1) : "-"} mm<br>
        Angin: ${Number.isFinite(wind) ? wind.toFixed(1) : "-"} km/jam<br>
        Area: ${coverage}
      </div>
    </div>
  `);
  bounds.push([latitude, longitude]);
});

if (bounds.length > 1) {
  map.fitBounds(bounds, { padding: [35, 35], maxZoom: 11 });
} else if (bounds.length === 1) {
  map.setView(bounds[0], 12);
} else {
  map.setView([-7.42, 109.23], 9);
}

if (temperatures.length) {
  document.getElementById("temperature-min").textContent =
    `${minimumTemperature.toFixed(1)} °C`;
  document.getElementById("temperature-max").textContent =
    `${maximumTemperature.toFixed(1)} °C`;
}

setTimeout(() => map.invalidateSize(), 100);
