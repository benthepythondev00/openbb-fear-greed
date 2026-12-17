import json
from pathlib import Path
import unittest

from connector import application, ORIGIN, summarize

SAMPLE = Path(__file__).with_name("example.json")


class ConnectorTest(unittest.TestCase):
    def test_calendar_dates(self):
        rows = json.loads(SAMPLE.read_text())
        output = summarize(list(reversed(rows)) + rows)
        for text in ("4 distinct UTC dates", "+5", "+23", "+35"):
            self.assertIn(text, output)
        self.assertIn("1 day | Missing date", summarize(rows[::2]))
        for data in ([], [{}], rows + [dict(rows[0], value="0")], [dict(rows[0], value="-1")]):
            with self.assertRaises(ValueError):
                summarize(data)

    def test_widget(self):
        def request(path, origin=ORIGIN, method="GET"):
            response = []
            payload = application(SAMPLE)(
                {"PATH_INFO": path, "REQUEST_METHOD": method, "HTTP_ORIGIN": origin},
                lambda status, headers: response.extend([status, dict(headers)]))
            return *response, json.loads(b"".join(payload))

        status, headers, widgets = request("/widgets.json")
        self.assertEqual(headers["Access-Control-Allow-Origin"], ORIGIN)
        self.assertEqual(status, "200 OK")
        widget, = widgets.values()
        self.assertIn("+35", request("/" + widget["endpoint"])[2])
        self.assertEqual(request("/example.json")[0], "404 Not Found")
        self.assertEqual(request("/sentiment", "https://example.org")[0], "403 Forbidden")
        self.assertEqual(request("/sentiment", method="POST")[0], "405 Method Not Allowed")
