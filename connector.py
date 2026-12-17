"""A read-only OpenBB Workspace connector for local Fear & Greed dataset exports."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from wsgiref.simple_server import make_server

ORIGIN = "https://pro.openbb.co"
LABELS = {"Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"}


def summarize(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 10000:
        raise ValueError("Expected 1 to 10,000 rows in an Apify JSON array.")
    days = {}
    for row in rows:
        try:
            day = datetime.fromtimestamp(int(str(row["timestamp"])), timezone.utc).date()
            score = int(str(row["value"]))
            label = row["value_classification"]
            if not 0 <= score <= 100 or label not in LABELS:
                raise ValueError
        except (KeyError, ValueError, TypeError, OSError, OverflowError) as exc:
            raise ValueError("Invalid timestamp, index value or classification.") from exc
        if days.setdefault(day, (score, label)) != (score, label):
            raise ValueError(f"Conflicting readings for {day}.")
    latest = max(days)
    score, label = days[latest]
    lines = [f"**{score}/100 · {label}** on {latest} UTC", "",
             "| Change | Points |", "| --- | ---: |"]
    for gap in (1, 7, 30):
        past = days.get(latest - timedelta(days=gap))
        delta = f"{score - past[0]:+d}" if past else "Missing date"
        lines.append(f"| {gap} day{'s' if gap > 1 else ''} | {delta} |")
    lines += ["", f"{len(days)} distinct UTC dates in this export.",
              "Source · [Alternative.me](https://alternative.me/crypto/fear-and-greed-index/) via "
              "[Apify](https://apify.com/benthepythondev/crypto-fear-greed-index-scraper)"]
    return "\n".join(lines)


def application(path):
    widgets = json.loads(Path(__file__).with_name("widgets.json").read_text())

    def app(env, start_response):
        origin = env.get("HTTP_ORIGIN")
        headers = [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                   ("Vary", "Origin")]
        status, value = "200 OK", {}
        if origin and origin != ORIGIN:
            status = "403 Forbidden"
        elif env["REQUEST_METHOD"] == "OPTIONS":
            headers.extend([("Access-Control-Allow-Methods", "GET, OPTIONS"),
                            ("Access-Control-Allow-Headers", "Content-Type")])
        elif env["REQUEST_METHOD"] != "GET":
            status = "405 Method Not Allowed"
        elif env["PATH_INFO"] == "/widgets.json":
            value = widgets
        elif env["PATH_INFO"] == "/sentiment":
            try:
                value = summarize(json.loads(path.read_text(encoding="utf-8-sig")))
            except (OSError, ValueError):
                status, value = "422 Unprocessable Entity", {"error": "Check the dataset export."}
        elif env["PATH_INFO"] != "/":
            status = "404 Not Found"
        if origin == ORIGIN:
            headers.append(("Access-Control-Allow-Origin", ORIGIN))
        start_response(status, headers)
        return [json.dumps(value).encode()]

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("--check", action="store_true", help="Print the widget text, then exit.")
    args = parser.parse_args()
    print(summarize(json.loads(args.export.read_text(encoding="utf-8-sig"))))
    if not args.check:
        with make_server("127.0.0.1", 6922, application(args.export)) as server:
            print("Add http://127.0.0.1:6922 in OpenBB Workspace. Ctrl+C stops the connector.")
            server.serve_forever()
