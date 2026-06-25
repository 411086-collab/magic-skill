import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from services.weatherService import fetchWeather

ROOT = os.path.dirname(__file__)
STATIC_DIR = os.path.join(ROOT, "static")


class WeatherHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/":
            self._serve_file("index.html")
            return

        if path.startswith("/static/"):
            self._serve_file(path.lstrip("/"))
            return

        if path == "/api/cities":
            self._send_json(self._load_cities())
            return

        if path == "/api/weather":
            lat = query.get("lat", [None])[0]
            lon = query.get("lon", [None])[0]
            if not lat or not lon:
                self._send_json({"error": "Missing lat or lon"}, status=HTTPStatus.BAD_REQUEST)
                return
            try:
                weather = self._run_weather(lat, lon)
                self._send_json(weather)
            except Exception as exc:  # noqa: BLE001
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_GATEWAY)
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def _serve_file(self, relative_path: str) -> None:
        file_path = os.path.join(ROOT, relative_path)
        if not file_path.startswith(STATIC_DIR) and not file_path == os.path.join(ROOT, "index.html"):
            self._send_json({"error": "Forbidden"}, status=HTTPStatus.FORBIDDEN)
            return

        if not os.path.exists(file_path):
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        content_type = "text/html; charset=utf-8"
        if file_path.endswith(".css"):
            content_type = "text/css; charset=utf-8"
        elif file_path.endswith(".js"):
            content_type = "application/javascript; charset=utf-8"

        with open(file_path, "rb") as handle:
            body = handle.read()

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _load_cities(self) -> list[dict]:
        with open(os.path.join(ROOT, "data", "cities.json"), encoding="utf-8") as handle:
            return json.load(handle)

    def _run_weather(self, lat: str, lon: str) -> dict:
        import asyncio

        return asyncio.run(fetchWeather(float(lat), float(lon)))

    def _send_json(self, payload: object, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", 8000), WeatherHandler)
    print("Weather web app running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
