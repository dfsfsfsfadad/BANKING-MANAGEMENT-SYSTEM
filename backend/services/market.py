import time
from datetime import datetime, timezone

import requests

SYMBOLS = ("AAPL", "NVDA", "TSLA", "MSFT")
CACHE = {"expires": 0, "data": []}


def get_market_data():
    now = time.monotonic()

    if now < CACHE["expires"]:
        return CACHE["data"]

    result = []

    for symbol in SYMBOLS:
        stock = {
            "symbol": symbol,
            "price": None,
            "change": None,
            "currency": "USD",
            "updated": None,
            "labels": [],
            "prices": [],
            "error": None,
        }

        try:
            response = requests.get(
                f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                params={"range": "1mo", "interval": "1d"},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=8,
            )
            response.raise_for_status()

            chart = response.json()["chart"]["result"][0]
            meta = chart["meta"]

            price = meta.get("regularMarketPrice")
            previous = meta.get("chartPreviousClose")
            if previous is None:
                previous = meta.get("previousClose")

            stock["price"] = price
            stock["currency"] = meta.get("currency", "USD")

            if price is not None and previous:
                stock["change"] = round(
                    (price - previous) / previous * 100, 2
                )

            timestamps = chart.get("timestamp") or []
            closes = (
                chart.get("indicators", {})
                .get("quote", [{}])[0]
                .get("close", [])
            )

            for stamp, close in zip(timestamps, closes):
                if close is not None:
                    stock["labels"].append(
                        datetime.fromtimestamp(
                            stamp, timezone.utc
                        ).strftime("%d.%m")
                    )
                    stock["prices"].append(round(close, 2))

            updated = meta.get("regularMarketTime")
            if updated:
                stock["updated"] = datetime.fromtimestamp(
                    updated, timezone.utc
                ).strftime("%Y-%m-%d %H:%M UTC")

        except (requests.RequestException, ValueError, KeyError,
                TypeError, IndexError) as exc:
            stock["error"] = type(exc).__name__

        result.append(stock)

    CACHE["data"] = result
    CACHE["expires"] = time.monotonic() + 120
    return result
