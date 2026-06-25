const citySelect = document.getElementById('citySelect');
const statusElement = document.getElementById('status');
const weatherCard = document.getElementById('weatherCard');
const cityNameElement = document.getElementById('cityName');
const conditionElement = document.getElementById('condition');
const temperatureElement = document.getElementById('temperature');
const humidityElement = document.getElementById('humidity');
const forecastGrid = document.getElementById('forecastGrid');

async function loadCities() {
  const response = await fetch('/api/cities');
  const cities = await response.json();

  citySelect.innerHTML = cities
    .map((city) => `<option value="${city.latitude},${city.longitude}" data-name="${city.city_name_en}">${city.city_name_en} · ${city.country_name}</option>`)
    .join('');

  statusElement.textContent = `已載入 ${cities.length} 個城市。`;
  if (cities.length) {
    citySelect.value = `${cities[0].latitude},${cities[0].longitude}`;
    await loadWeather(cities[0].latitude, cities[0].longitude, cities[0].city_name_en);
  }
}

async function loadWeather(lat, lon, cityName) {
  statusElement.textContent = '正在取得天氣資料...';
  weatherCard.hidden = true;

  try {
    const response = await fetch(`/api/weather?lat=${lat}&lon=${lon}`);
    const weather = await response.json();
    if (weather.error) {
      throw new Error(weather.error);
    }

    cityNameElement.textContent = cityName;
    conditionElement.textContent = weather.condition_zh;
    temperatureElement.textContent = `${weather.temperature_c ?? '--'}°C`;
    humidityElement.textContent = `濕度：${weather.humidity_pct ?? '--'}%`;

    forecastGrid.innerHTML = (weather.forecast || [])
      .map((day) => `
        <article class="forecast-card">
          <h3>${day.date}</h3>
          <p>${day.condition_zh}</p>
          <p>高溫 ${day.max_temp_c ?? '--'}°C</p>
          <p>低溫 ${day.min_temp_c ?? '--'}°C</p>
        </article>
      `)
      .join('');

    weatherCard.hidden = false;
    statusElement.textContent = '資料已更新。';
  } catch (error) {
    statusElement.textContent = `載入失敗：${error.message}`;
  }
}

citySelect.addEventListener('change', async () => {
  const [lat, lon] = citySelect.value.split(',');
  const selectedName = citySelect.options[citySelect.selectedIndex]?.dataset?.name || 'Selected City';
  await loadWeather(lat, lon, selectedName);
});

window.addEventListener('DOMContentLoaded', loadCities);
