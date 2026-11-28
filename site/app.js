const GEO_URL = "https://geocoding-api.open-meteo.com/v1/search";
const AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality";
const POLLUTANTS = ["us_aqi", "pm2_5", "pm10", "ozone", "nitrogen_dioxide"];
const CATEGORIES = [
  [50, "Good", "good"], [100, "Moderate", "moderate"],
  [150, "Unhealthy for Sensitive Groups", "sensitive"], [200, "Unhealthy", "unhealthy"],
  [300, "Very Unhealthy", "very-unhealthy"], [10000, "Hazardous", "hazardous"],
];

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => (
  { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
));

function category(aqi) {
  return CATEGORIES.find(([ceiling]) => aqi <= ceiling).slice(1);
}

function advise(aqi, group) {
  const [level] = category(aqi);
  if (level === "Good") return ["Air quality is good. It's a fine day to be outside."];
  if (level === "Moderate") {
    const lines = ["Air quality is acceptable for most people."];
    if (group === "asthma") lines.push("If you have asthma, limit long or intense outdoor exertion and keep your inhaler with you.");
    else if (group === "active") lines.push("For long or intense workouts, consider a shorter session or a park away from traffic.");
    else if (group === "household") lines.push("No special precautions needed, but watch for unusual symptoms.");
    return lines;
  }
  if (level === "Unhealthy for Sensitive Groups") {
    const lines = ["Children, older adults and people with heart or lung disease should reduce prolonged outdoor exertion."];
    if (group === "asthma") lines.push("Keep your rescue inhaler nearby and move activity indoors if you feel tightness or coughing.");
    if (group === "active") lines.push("Move your workout indoors or shorten it substantially.");
    if (group === "household") lines.push("Keep children's outdoor play shorter today, especially near busy roads.");
    return lines;
  }
  if (level === "Unhealthy") return [
    "Everyone should reduce time outdoors and avoid strenuous activity.",
    "Sensitive groups should stay indoors with windows closed.",
  ];
  if (level === "Very Unhealthy") return [
    "Avoid outdoor exertion. Keep windows and doors closed.",
    "Use air filtration indoors if you have it, and check on vulnerable neighbours.",
  ];
  return [
    "Stay indoors and avoid all outdoor activity.",
    "Keep indoor air filtered, follow local health authority instructions, and seek medical advice if symptoms appear.",
  ];
}

async function geocode(name) {
  const url = `${GEO_URL}?name=${encodeURIComponent(name)}&count=5&language=en`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("Could not search for that city");
  const data = await response.json();
  return data.results || [];
}

async function fetchAir(place) {
  const params = new URLSearchParams({
    latitude: place.latitude, longitude: place.longitude,
    current: POLLUTANTS.join(","), hourly: "us_aqi", forecast_days: "2", timezone: "auto",
  });
  const response = await fetch(`${AIR_URL}?${params}`);
  if (!response.ok) throw new Error("Air quality data is unavailable right now");
  return response.json();
}

function render(data, place, group) {
  const aqi = Math.round(data.current?.us_aqi ?? 0);
  const [label, level] = category(aqi);
  $("aqi").textContent = aqi;
  $("badge").textContent = label;
  $("badge").className = `badge ${level}`;
  $("place").textContent = `${place.name}${place.country ? ", " + place.country : ""}`;
  $("observed").textContent = `Reading ${data.current?.time || ""} · ${data.timezone || ""} · profile: ${$("group").selectedOptions[0].text}`;
  $("advice").innerHTML = advise(aqi, group).map((line) => `<p>${esc(line)}</p>`).join("");
  $("pollutants").innerHTML = POLLUTANTS.slice(1).map((key) => `
    <div class="pollutant"><span class="name">${esc(key.replace("_", " ").toUpperCase())}</span>
    <span class="value">${data.current?.[key] ?? "—"}</span><span class="units">µg/m³</span></div>`).join("");

  const times = data.hourly?.time || [];
  const values = data.hourly?.us_aqi || [];
  const start = times.findIndex((t) => t >= (data.current?.time || ""));
  const hours = [];
  for (let i = Math.max(start, 0); i < Math.min(start + 12, times.length); i++) {
    const value = values[i] ?? 0;
    hours.push(`<div class="hour" title="${esc(times[i])}: AQI ${value}">
      <div class="bar ${category(value)[1]}" style="height:${Math.max(6, Math.min(100, value / 3))}%"></div>
      <span>${esc(times[i]?.slice(11) || "")}</span></div>`);
  }
  $("hours").innerHTML = hours.join("");
  $("result").hidden = false;
  $("result").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function check(place) {
  $("status").textContent = `Loading air quality for ${place.name}…`;
  $("suggestions").hidden = true;
  try {
    const data = await fetchAir(place);
    render(data, place, $("group").value);
    $("status").textContent = "Live data from Open-Meteo.";
    localStorage.setItem("aircheck", JSON.stringify({ place, group: $("group").value }));
  } catch (error) {
    $("status").textContent = error.message;
  }
}

let timer;
$("city").addEventListener("input", () => {
  clearTimeout(timer);
  const name = $("city").value.trim();
  if (name.length < 2) { $("suggestions").hidden = true; return; }
  timer = setTimeout(async () => {
    try {
      const places = await geocode(name);
      if (!places.length) { $("suggestions").hidden = true; return; }
      $("suggestions").innerHTML = places.map((p, i) =>
        `<button type="button" data-index="${i}">${esc(p.name)}${p.admin1 ? ", " + esc(p.admin1) : ""} · ${esc(p.country)}</button>`
      ).join("");
      $("suggestions").hidden = false;
      $("suggestions").querySelectorAll("button").forEach((button) => {
        button.addEventListener("click", () => {
          $("city").value = button.textContent;
          $("suggestions").hidden = true;
          check(places[Number(button.dataset.index)]);
        });
      });
    } catch (_) { $("suggestions").hidden = true; }
  }, 350);
});

$("search").addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = $("city").value.trim();
  if (!name) return;
  $("status").textContent = `Finding ${name}…`;
  try {
    const places = await geocode(name);
    if (!places.length) { $("status").textContent = "No city found. Try a different spelling."; return; }
    check(places[0]);
  } catch (error) { $("status").textContent = error.message; }
});

document.querySelectorAll(".ac-examples button").forEach((button) => {
  button.addEventListener("click", async () => {
    const name = button.dataset.city;
    $("city").value = name;
    $("status").textContent = `Finding ${name}…`;
    try {
      const places = await geocode(name);
      if (places.length) check(places[0]);
      else $("status").textContent = "No city found. Try a different spelling.";
    } catch (error) { $("status").textContent = error.message; }
  });
});

$("group").addEventListener("change", () => {
  const saved = localStorage.getItem("aircheck");
  if (!saved) return;
  const { place } = JSON.parse(saved);
  check(place);
});

(async () => {
  const params = new URLSearchParams(location.search);
  const name = params.get("city");
  if (name) {
    $("city").value = name;
    if (params.get("group")) $("group").value = params.get("group");
    const places = await geocode(name);
    if (places.length) check(places[0]);
    return;
  }
  const saved = localStorage.getItem("aircheck");
  if (!saved) return;
  const { place, group } = JSON.parse(saved);
  $("city").value = place.name;
  $("group").value = group;
  check(place);
})();
