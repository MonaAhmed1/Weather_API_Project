# Weather API Project

A beginner-friendly Python program that gets **real-time weather** for any city from the
OpenWeatherMap Current Weather API and shows a neat summary in the terminal.

## 1. Project Objectives

- Practise calling a REST API with an HTTP GET request.
- Read and parse a JSON response.
- Keep secrets (the API key) out of the code by using environment variables.
- Use a custom class (`WeatherInfo`) to store data.
- Handle errors with `try` / `except`.
- Use a virtual environment and `requirements.txt`.

## 2. Technologies and Libraries

| Tool | Purpose |
|------|---------|
| Python 3.9+ | Programming language |
| `requests` | Sends the HTTP request |
| `python-dotenv` | Loads the API key from the `.env` file |
| `unittest` (built in) | Unit tests |

## 3. Folder Structure

```
Weather_API_Project/
├── main.py            # The application
├── .env               # Your private API key (never share or commit it)
├── .env.example       # Template for the .env file
├── .gitignore         # Files Git must ignore
├── requirements.txt   # External libraries
├── README.md          # This file
└── tests/
    └── test_main.py   # Unit tests (no internet or real key needed)
```

(You also create a `.venv/` folder yourself in step 7.)

## 4. The `WeatherInfo` Class

`WeatherInfo` is a `@dataclass`. It stores only the values we need, not the whole JSON:
`city_name`, `country`, `temperature`, `feels_like`, `description`, `humidity`, `wind_speed`.
Its `display_summary()` method prints them in a formatted layout.

## 5. How the REST API Works Here

1. `load_api_key()` reads `API_KEY` from `.env`.
2. `fetch_weather(city_name, api_key)` sends a GET request to
   `https://api.openweathermap.org/data/2.5/weather` with the parameters
   `q` (city), `appid` (API key) and `units=metric` (Celsius). A 10-second timeout is set.
3. The HTTP status code is checked: `200` is OK, `401` means a bad key, `404` means the city
   was not found.
4. `parse_weather_data(json_data)` builds a `WeatherInfo` object.
5. `main()` controls the whole flow and prints friendly error messages.

## 6. How the JSON Is Parsed

| Attribute | JSON path |
|-----------|-----------|
| city_name | `name` |
| country | `sys.country` |
| temperature | `main.temp` |
| feels_like | `main.feels_like` |
| description | `weather[0].description` |
| humidity | `main.humidity` |
| wind_speed | `wind.speed` |

If a field is missing, the program shows an error message instead of crashing.

## 7. Setup (Windows PowerShell)

### Get an API key
1. Create a free account at <https://openweathermap.org/api>.
2. Open **My API keys** in your profile and copy your key.
3. New keys can take up to a couple of hours to become active.

### Configure `.env`
Open `.env` and replace the placeholder:

```
API_KEY=paste_your_real_key_here
```

Do not use quotes or spaces. Never share this file or upload it to GitHub.

### Create and activate the virtual environment
```powershell
cd Weather_API_Project
python -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run once:
`Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

### Install dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 8. Run the Application
```powershell
python main.py
```
Enter a city name when asked.

## 9. Example Output

(Example values only; real output comes from the API.)

```
Enter a city name: Cairo

========================================
          WEATHER INFORMATION
========================================

City          : Cairo
Country       : EG
Temperature   : 25.0°C
Feels Like    : 27.0°C
Description   : Clear Sky
Humidity      : 40%
Wind Speed    : 3.5 m/s

========================================
Weather data retrieved successfully!
========================================
```

## 10. Run the Unit Tests
```powershell
python -m unittest discover -s tests -v
```
The tests use mocked API responses, so they need no internet connection or real API key.

## 11. Troubleshooting the `.env` File

**"python-dotenv could not parse statement" or "The .env file is not saved as UTF-8"**
The `.env` file was probably saved as UTF-16 (this happens with `echo ... > .env` in
Windows PowerShell). Fix it by re-creating the file as UTF-8:

```powershell
Set-Content -Path .env -Value "API_KEY=paste_your_real_key_here" -Encoding utf8
```

(Or in Notepad: **File → Save As**, set *Encoding* to **UTF-8**.)

The file must contain one line only: `API_KEY=yourkey` with no quotes and no spaces.

**"API key is missing"**
The placeholder was not replaced, or the file is not named exactly `.env`
(check it is not `.env.txt`), or you run the program from a different folder.
