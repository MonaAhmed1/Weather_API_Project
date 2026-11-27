"""Unit tests for main.py. All network calls are mocked."""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


def sample_json():
    """Fake API response used only for testing."""
    return {
        "name": "TestCity",
        "sys": {"country": "TC"},
        "main": {"temp": 21.5, "feels_like": 22.0, "humidity": 55},
        "weather": [{"description": "clear sky"}],
        "wind": {"speed": 3.2},
    }


def fake_response(status=200, json_data=None, json_error=False):
    response = MagicMock()
    response.status_code = status
    if json_error:
        response.json.side_effect = ValueError("bad json")
    else:
        response.json.return_value = json_data if json_data is not None else sample_json()
    return response


class TestParsing(unittest.TestCase):
    def test_successful_parsing_creates_weatherinfo(self):
        info = main.parse_weather_data(sample_json())
        self.assertIsInstance(info, main.WeatherInfo)

    def test_all_attributes_extracted(self):
        info = main.parse_weather_data(sample_json())
        self.assertEqual(info.city_name, "TestCity")
        self.assertEqual(info.country, "TC")
        self.assertEqual(info.temperature, 21.5)
        self.assertEqual(info.feels_like, 22.0)
        self.assertEqual(info.description, "clear sky")
        self.assertEqual(info.humidity, 55)
        self.assertEqual(info.wind_speed, 3.2)

    def test_invalid_structure_raises_error(self):
        with self.assertRaises(main.WeatherError):
            main.parse_weather_data({"name": "X"})

    def test_empty_weather_list_raises_error(self):
        data = sample_json()
        data["weather"] = []
        with self.assertRaises(main.WeatherError):
            main.parse_weather_data(data)

    def test_display_summary_prints_values(self):
        info = main.parse_weather_data(sample_json())
        with patch("builtins.print") as mock_print:
            info.display_summary()
        output = " ".join(str(c.args[0]) for c in mock_print.call_args_list if c.args)
        self.assertIn("TestCity", output)
        self.assertIn("Weather data retrieved successfully!", output)


class TestApiKey(unittest.TestCase):
    @patch("main.load_dotenv")
    def test_missing_key_raises_error(self, _):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(main.WeatherError):
                main.load_api_key()

    @patch("main.load_dotenv")
    def test_placeholder_key_raises_error(self, _):
        with patch.dict(os.environ, {"API_KEY": main.PLACEHOLDER_KEY}, clear=True):
            with self.assertRaises(main.WeatherError):
                main.load_api_key()

    @patch("main.load_dotenv")
    def test_valid_key_is_returned(self, _):
        with patch.dict(os.environ, {"API_KEY": "abc123"}, clear=True):
            self.assertEqual(main.load_api_key(), "abc123")


class TestFetchWeather(unittest.TestCase):
    @patch("main.requests.get")
    def test_success_returns_json(self, mock_get):
        mock_get.return_value = fake_response(200)
        self.assertEqual(main.fetch_weather("TestCity", "key")["name"], "TestCity")
        params = mock_get.call_args.kwargs["params"]
        self.assertEqual(params["units"], "metric")
        self.assertIn("timeout", mock_get.call_args.kwargs)

    @patch("main.requests.get")
    def test_invalid_api_key_401(self, mock_get):
        mock_get.return_value = fake_response(401)
        with self.assertRaises(main.WeatherError) as ctx:
            main.fetch_weather("TestCity", "secret-key")
        self.assertIn("Invalid API key", str(ctx.exception))
        self.assertNotIn("secret-key", str(ctx.exception))

    @patch("main.requests.get")
    def test_city_not_found_404(self, mock_get):
        mock_get.return_value = fake_response(404)
        with self.assertRaises(main.WeatherError) as ctx:
            main.fetch_weather("Nowhere", "key")
        self.assertIn("not found", str(ctx.exception))

    @patch("main.requests.get")
    def test_other_http_error(self, mock_get):
        mock_get.return_value = fake_response(500)
        with self.assertRaises(main.WeatherError):
            main.fetch_weather("TestCity", "key")

    @patch("main.requests.get")
    def test_invalid_json_response(self, mock_get):
        mock_get.return_value = fake_response(200, json_error=True)
        with self.assertRaises(main.WeatherError):
            main.fetch_weather("TestCity", "key")

    @patch("main.requests.get", side_effect=requests.exceptions.ConnectionError("secret-key"))
    def test_connection_failure(self, _):
        with self.assertRaises(main.WeatherError) as ctx:
            main.fetch_weather("TestCity", "secret-key")
        self.assertNotIn("secret-key", str(ctx.exception))

    @patch("main.requests.get", side_effect=requests.exceptions.Timeout())
    def test_timeout(self, _):
        with self.assertRaises(main.WeatherError):
            main.fetch_weather("TestCity", "key")


if __name__ == "__main__":
    unittest.main()
