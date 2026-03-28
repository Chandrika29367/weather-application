const container = document.querySelector('.container');
const search = document.querySelector('.search-box button');
const weatherBox = document.querySelector('.weather-box');
const weatherDetails = document.querySelector('.weather-details');
const error404 = document.querySelector('.not-found');

search.addEventListener('click', () => {

    const APIKey = 'd6fb050a932a583ef93713c25538da4c';
    const city = document.querySelector('.search-box input').value;

    if (city === '')
        return;

    fetch(`https://api.openweathermap.org/data/2.5/weather?q=${city}&units=metric&appid=${APIKey}`)
        .then(response => response.json())
        .then(data => {
            console.log(data);

            if (data.cod === '404') {
                container.style.height = '400px';
                weatherBox.style.display = 'none';
                weatherDetails.style.display = 'none';
                error404.style.display = 'block';
                error404.classList.add('fadeIn');
                return;
            }

            error404.style.display = 'none';
            error404.classList.remove('fadeIn');

            const image = document.querySelector('.weather-box img');
            const temperature = document.querySelector('.weather-box .temperature');
            const description = document.querySelector('.weather-box .description');
            const humidity = document.querySelector('.weather-details .humidity span');
            const wind = document.querySelector('.weather-details .wind span');

            switch (data.weather[0].main) {
                case 'Clear':
                    image.src = 'static/clear.png';
                    break;
                case 'Rain':
                    image.src = 'static/rain.png';
                    break;
                case 'Snow':
                    image.src = 'static/snow.png';
                    break;
                case 'Clouds':
                    image.src = 'static/cloud.png';
                    break;
                case 'Haze':
                    image.src = 'static/haze.png';
                    break;
                case 'Mist':
                    image.src = 'static/mist.png';
                    break;
                case 'Smoke':
                    image.src = 'static/smoke.png';
                    break;
                default:
                    image.src = '';
            }

            temperature.innerHTML = `${parseInt(data.main.temp)}<span>°C</span>`;
            description.innerHTML = `${data.weather[0].description}`;
            humidity.innerHTML = `${data.main.humidity}%`;
            wind.innerHTML = `${parseInt(data.wind.speed)}Km/h`;

            weatherBox.style.display = '';
            weatherDetails.style.display = '';
            weatherBox.classList.add('fadeIn');
            weatherDetails.classList.add('fadeIn');
            container.style.height = '590px';

            // Send weather data to backend
            const sunrise = new Date(data.sys.sunrise * 1000).toLocaleTimeString();
            const sunset = new Date(data.sys.sunset * 1000).toLocaleTimeString();
            const today = new Date().toISOString().split("T")[0];

            fetch('/save_weather', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    city: city,
                    date: today,
                    sunrise: sunrise,
                    sunset: sunset,
                    temperature: data.main.temp,
                    humidity: data.main.humidity,
                    pressure: data.main.pressure
                })
            })
            .then(res => res.json())
            .then(response => console.log("Saved to database:", response))
            .catch(err => console.error("Error saving to backend:", err));
        });
});
