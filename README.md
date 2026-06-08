# Binance Futures Testnet Trading Bot

A Python CLI tool to place orders on the Binance Futures Testnet (USDT-M perpetuals).

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Go to **API Key** section and generate a key pair
4. Copy the API Key and Secret

### 2. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Set Your Credentials

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

Alternatively, pass keys directly via flags (see examples below).

---

## How to Run

Run from the `trading_bot/` directory:

```bash
python -m bot.cli [options]
```

### Required Flags

| Flag | Description |
|------|-------------|
| `--symbol` | Trading pair, e.g. `BTCUSDT` |
| `--side` | `BUY` or `SELL` |
| `--type` | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | Amount to trade |
| `--price` | Required for `LIMIT` orders |
| `--stop-price` | Required for `STOP_MARKET` orders |

### Optional Flags

| Flag | Description |
|------|-------------|
| `--api-key` | Binance API key (overrides .env) |
| `--api-secret` | Binance API secret (overrides .env) |

---

## Examples

### Market Order — Buy BTC

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit Order — Sell ETH at a specific price

```bash
python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
```

### Stop Market Order — Sell BTC if price drops to 58000

```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 58000
```

### With explicit API keys (no .env needed)

```bash
python -m bot.cli \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

---

## Output Example

```
╔══════════════════════════════════════╗
║     Binance Futures Testnet Bot      ║
║         USDT-M Perpetuals            ║
╚══════════════════════════════════════╝

Order Request Summary
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001

Order placed successfully!

  Order ID      : 3426789234
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.001
  Executed Qty  : 0.001
  Avg Price     : 67243.50
  Price         : 0
  Time in Force : GTC
  Created At    : 1718123456789
```

---

## Logs

All API requests, responses, and errors are logged to:

```
logs/trading_bot.log
```

Log entries include timestamps, log level, and full request/response detail. The log file rotates at 5MB.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py         # Binance API client (signing, HTTP)
│   ├── orders.py         # Order placement logic
│   ├── validators.py     # Input validation
│   ├── logging_config.py # Logging setup
│   └── cli.py            # CLI entry point
├── logs/                 # Auto-created on first run
├── .env.example
├── .env                  # Your credentials (not committed)
├── requirements.txt
└── README.md
```

---

## Assumptions

- Only USDT-M perpetual futures are supported (not COIN-M)
- `timeInForce` for LIMIT orders is set to `GTC` (Good Till Cancelled)
- Quantity precision must match Binance's symbol rules — if you get a precision error, adjust your quantity (e.g. use `0.001` not `0.0001234`)
- The bot uses the testnet base URL: `https://testnet.binancefuture.com`

---

## Error Handling

| Error Type | What happens |
|------------|--------------|
| Invalid input | Printed immediately, logged, exits with code 1 |
| API error (e.g. wrong price precision) | Error code and message printed |
| Network failure / timeout | Clear message printed, logged |
| Missing credentials | Instructions printed |
