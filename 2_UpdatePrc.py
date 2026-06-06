#!/usr/bin/env python3
import sys
import csv
import requests
from pathlib import Path
import time
import yfinance as yf

# Configuration
tickers = {
    "ACN", "VMFXX", "PIMIX", "VISAX", "VGIAX", "VWILX", "VTWNX",
    "XOM", "WBD", "T", "AGTHX", "VTSAX", "VDIGX", "VSEQX",
    "SPBO", "SPAXX", "PONAX", "VWIAX", "VFIAX", "VTI",
}

finnhub_key = "xxx"  # GET FREE KEY FROM https://finnhub.io/
out_csv = Path("stock_prices.csv")
rate_delay = 1

# Currently routing these through yfinance
mutual_funds = tickers


def check_dependencies():
    if not finnhub_key:
        print("WARNING: Finnhub API key is empty (yfinance will still work).")
    return True


def calculate_changes(current_price, previous_close):
    """Return absolute change and percent change."""
    if previous_close is None or previous_close == 0:
        return "", ""

    change = round(current_price - previous_close, 2)
    change_percent = round((change / previous_close) * 100, 2)

    return change, change_percent


def fetch_price_finnhub(ticker):
    """Fetch price, absolute change, and percent change from Finnhub."""
    url = f"https://finnhub.io/api/v1/quote?symbol={ticker}&token={finnhub_key}"

    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        price = data.get("c")
        previous_close = data.get("pc")

        if price is not None:
            price = round(price, 2)
            change, change_percent = calculate_changes(price, previous_close)
            return price, change, change_percent, None

        return None, "", "", "no price in response"

    except requests.exceptions.RequestException as e:
        return None, "", "", str(e)


def fetch_price_yfinance(ticker):
    """Fetch price, absolute change, and percent change from yfinance."""
    try:
        fund = yf.Ticker(ticker)
        data = fund.history(period="5d")

        if data.empty:
            return None, "", "", "No price data available"

        closes = data["Close"].dropna()

        if closes.empty:
            return None, "", "", "No close price data available"

        price = round(closes.iloc[-1], 2)

        change = ""
        change_percent = ""

        if len(closes) >= 2:
            previous_close = closes.iloc[-2]
            change, change_percent = calculate_changes(price, previous_close)

        return price, change, change_percent, None

    except Exception as e:
        return None, "", "", str(e)


def fetch_price(ticker):
    if ticker in mutual_funds:
        return fetch_price_yfinance(ticker)
    return fetch_price_finnhub(ticker)


def main():
    check_dependencies()

    with out_csv.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["TICKER", "PRICE", "CHANGE", "CHANGE_PERCENT"])

        for i, ticker in enumerate(sorted(tickers)):
            price, change, change_percent, err = fetch_price(ticker)

            if price is not None:
                writer.writerow([ticker, price, change, change_percent])
                print(f"{ticker},{price},{change},{change_percent}")
            else:
                writer.writerow([ticker, "", "", ""])
                print(f"{ticker},ERROR,{err}")

            if i < len(tickers) - 1:
                time.sleep(rate_delay)

    print(f"\nUpdated {out_csv}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        tickers = {
            x.strip().upper()
            for x in sys.argv[1].split(",")
            if x.strip()
        }
        mutual_funds = tickers

    main()"