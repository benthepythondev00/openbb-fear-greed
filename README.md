# Crypto Fear & Greed history for OpenBB Workspace

Compare an Alternative.me index reading with the exact readings one day, one week and one month (30 days) earlier. This local Python connector reads an exported JSON file. It makes no API calls and needs no API token. You can also use it from the command line without OpenBB.

## Try it with four synthetic observations

Use Python 3.11 or newer. No packages to install.

```sh
git clone https://github.com/benthepythondev00/openbb-fear-greed.git
cd openbb-fear-greed
python connector.py --check example.json
```

The example ends on January 31, 2024 at 55. The changes from the previous day, January 24 and January 1 are +5, +23 and +35 index points.

## Load your own data

1. Export a dataset from [Crypto Fear Greed Index Scraper](https://apify.com/benthepythondev/crypto-fear-greed-index-scraper) as a JSON array. For custom date ranges use [Alternative.me FNG History](https://apify.com/benthepythondev/alternative-me-fng-history-scraper). For 30-day comparisons request at least 31 consecutive daily readings, for example `{"maxResults": 31}`. Check the Actor's current price before running it. An existing export works offline.
2. Keep the original `timestamp` (Unix seconds), `value` (0–100), and `value_classification` fields. Save the export as `history.json` in this folder.
3. Run `python connector.py history.json`. In [OpenBB Workspace](https://docs.openbb.co/workspace/developers/data-integration), add a custom data connector pointing to `http://127.0.0.1:6922`. Test the connection and search for **Crypto Fear & Greed · Historical changes**. If your browser blocks local connections, use `python connector.py --check history.json` to print the same summary.
4. Replace the file and refresh the widget for new observations. Ctrl+C stops the local service. The server exposes the summary and widget definition, never the raw export. Only the OpenBB Workspace web origin is allowed through CORS. Other processes on your machine can read the local summary.

## Why compare dates instead of row numbers?

A three-row export from December 15–17, 2026 contained 5, 6 and 8. The connector reported 8 on December 17 and a one-day increase of 2. It marked the week and month comparisons as missing. If December 16 were absent it would also mark the daily change as missing, even though a previous row exists. Dates are UTC. Identical observations for the same day count once. Conflicting readings stop the import.

Data source and classification labels come from [Alternative.me](https://alternative.me/crypto/fear-and-greed-index/). Keep source attribution next to the values when reusing them. The MIT license covers the connector code. The included sample is fictional. This independent project has no affiliation with OpenBB or Alternative.me.

Run `python -m unittest -v` to check exact date matching, missing days, duplicate handling, the widget endpoint and browser origin restrictions.
