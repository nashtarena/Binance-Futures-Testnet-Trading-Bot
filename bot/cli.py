"""
trading_bot CLI — place orders on Binance Futures Testnet

Usage examples:
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
  python -m bot.cli --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 58000
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from .client import BinanceAPIError, BinanceClient, NetworkError
from .logging_config import get_logger, setup_logging
from .orders import format_order_response, place_order
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()
setup_logging()
logger = get_logger("cli")

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"


def print_banner():
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════╗
║     Binance Futures Testnet Bot      ║
║         USDT-M Perpetuals            ║
╚══════════════════════════════════════╝{RESET}
""")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place orders on Binance Futures Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type", dest="order_type", required=True, help="MARKET, LIMIT, or STOP_MARKET"
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT)")
    parser.add_argument(
        "--stop-price", dest="stop_price", default=None,
        help="Stop price (required for STOP_MARKET)"
    )
    parser.add_argument(
        "--api-key", default=None,
        help="Binance API key (or set BINANCE_API_KEY env var)"
    )
    parser.add_argument(
        "--api-secret", default=None,
        help="Binance API secret (or set BINANCE_API_SECRET env var)"
    )
    return parser


def get_credentials(args) -> tuple[str, str]:
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")
    if not api_key or not api_secret:
        print(f"{RED}Error: API key and secret are required.{RESET}")
        print("Set them via --api-key / --api-secret flags, or in a .env file:")
        print("  BINANCE_API_KEY=your_key")
        print("  BINANCE_API_SECRET=your_secret")
        sys.exit(1)
    return api_key, api_secret


def main():
    print_banner()
    parser = build_parser()
    args = parser.parse_args()

    # --- Validate inputs ---
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as e:
        print(f"{RED}Validation Error: {e}{RESET}")
        logger.error("Validation failed: %s", e)
        sys.exit(1)

    # --- Print order summary ---
    print(f"{BOLD}Order Request Summary{RESET}")
    print(f"  Symbol     : {CYAN}{symbol}{RESET}")
    print(f"  Side       : {GREEN if side == 'BUY' else RED}{side}{RESET}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print()

    # --- Get credentials and connect ---
    api_key, api_secret = get_credentials(args)
    client = BinanceClient(api_key, api_secret)

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # --- Place order ---
    try:
        order = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except BinanceAPIError as e:
        print(f"{RED}API Error [{e.code}]: {e.message}{RESET}")
        logger.error("API error: code=%s message=%s", e.code, e.message)
        sys.exit(1)
    except NetworkError as e:
        print(f"{RED}Network Error: {e}{RESET}")
        logger.error("Network error: %s", e)
        sys.exit(1)
    except Exception as e:
        print(f"{RED}Unexpected error: {e}{RESET}")
        logger.exception("Unexpected error during order placement")
        sys.exit(1)

    # --- Print result ---
    print(f"{GREEN}{BOLD}Order placed successfully!{RESET}")
    print(format_order_response(order))
    print()


if __name__ == "__main__":
    main()
