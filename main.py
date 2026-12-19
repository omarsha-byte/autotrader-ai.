import json
import urllib.request
from datetime import datetime

# AUTOTRADER AI - Experiment 001

STARTING_BALANCE = 1.56
TARGET_BALANCE = 20.00

wallet = STARTING_BALANCE
trade_history = []

COINS = ["bitcoin", "ethereum", "solana", "ripple"]

def get_market_prices():
    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        "?ids=bitcoin,ethereum,solana,ripple"
        "&vs_currencies=eur"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "AutoTraderAI/1.0"}
        )

        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read())

        return data

    except Exception as error:
        print("Market data unavailable:", error)
        return None


def show_dashboard(prices):
    print("\n==============================")
    print("       AUTOTRADER AI")
    print("==============================")
    print(f"Starting balance: €{STARTING_BALANCE:.2f}")
    print(f"Current balance:  €{wallet:.2f}")
    print(f"Target balance:   €{TARGET_BALANCE:.2f}")

    if prices:
        print("\nLIVE CRYPTO PRICES")

        for coin in COINS:
            if coin in prices:
                print(
                    f"{coin.upper()}: "
                    f"€{prices[coin]['eur']:,.2f}"
                )

    print("\nMode: PAPER TRADING")
    print("Real trades: DISABLED")
    print("==============================\n")


if __name__ == "__main__":
    print("Starting AUTOTRADER AI...")
    market = get_market_prices()

    if market:
        show_dashboard(market)
    else:
        print("Could not retrieve live prices.")
