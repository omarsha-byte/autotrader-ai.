import json
import time
import urllib.request
from datetime import datetime

# AUTOTRADER AI - EXPERIMENT 001
# PAPER TRADING ONLY. No real orders are placed.

START_BALANCE = 1.56
TARGET = 20.00
FEE_RATE = 0.001
INTERVAL_SECONDS = 60

COINS = {
    "BTC": "BTCEUR",
    "ETH": "ETHEUR",
    "SOL": "SOLEUR",
    "XRP": "XRPEUR",
}

cash = START_BALANCE
positions = {}
history = []


def get_closes(symbol):
    url = (
        "https://api.binance.com/api/v3/klines"
        f"?symbol={symbol}&interval=1m&limit=30"
    )
    request = urllib.request.Request(
        url, headers={"User-Agent": "AutoTraderAI/1.0"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        candles = json.loads(response.read())
    return [float(candle[4]) for candle in candles]


def analyse(closes):
    fast_average = sum(closes[-5:]) / 5
    slow_average = sum(closes[-20:]) / 20
    momentum_pct = (closes[-1] / closes[-6] - 1) * 100

    if fast_average > slow_average and momentum_pct > 0.03:
        signal = "BUY"
    elif fast_average < slow_average and momentum_pct < -0.03:
        signal = "SELL"
    else:
        signal = "HOLD"

    return signal, momentum_pct


def scan_once():
    global cash
    prices = {}
    print("\n" + "=" * 42)
    print("AUTOTRADER AI V2 — PAPER TRADING")
    print("=" * 42)

    for coin, symbol in COINS.items():
        try:
            closes = get_closes(symbol)
            price = closes[-1]
            prices[coin] = price
            signal, momentum = analyse(closes)
            print(
                f"{coin}: €{price:.8f} | "
                f"momentum {momentum:+.4f}% | {signal}"
            )

            # Small simulated position sizing; no leverage.
            if signal == "BUY" and coin not in positions and cash >= 0.20:
                spend = min(cash, 0.50)
                fee = spend * FEE_RATE
                quantity = (spend - fee) / price
                cash -= spend
                positions[coin] = {"quantity": quantity, "entry": price}
                history.append({
                    "time": datetime.utcnow().isoformat(),
                    "coin": coin, "action": "PAPER_BUY",
                    "price_eur": price, "spend_eur": spend
                })
                print(f"  Simulated buy: €{spend:.4f}")

            elif signal == "SELL" and coin in positions:
                position = positions.pop(coin)
                gross = position["quantity"] * price
                fee = gross * FEE_RATE
                proceeds = gross - fee
                cash += proceeds
                history.append({
                    "time": datetime.utcnow().isoformat(),
                    "coin": coin, "action": "PAPER_SELL",
                    "price_eur": price, "proceeds_eur": proceeds
                })
                print(f"  Simulated sell: €{proceeds:.4f}")

        except Exception as exc:
            print(f"{coin}: data unavailable ({exc})")

    holdings_value = sum(
        position["quantity"] * prices.get(coin, position["entry"])
        for coin, position in positions.items()
    )
    equity = cash + holdings_value

    print("-" * 42)
    print(f"Cash:      €{cash:.4f}")
    print(f"Holdings:  €{holdings_value:.4f}")
    print(f"Total:     €{equity:.4f}")
    print(f"Target:    €{TARGET:.2f}")
    print(f"Completed simulated trades: {len(history)}")
    print("REAL TRADING: DISABLED")
    print("-" * 42)

    with open("trade_history.json", "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)


if __name__ == "__main__":
    print("Starting with simulated balance €1.56.")
    print("This prototype uses live public prices but places NO real orders.")
    while True:
        scan_once()
        print(f"Next scan in {INTERVAL_SECONDS} seconds. Stop with Ctrl+C.")
        time.sleep(INTERVAL_SECONDS)
