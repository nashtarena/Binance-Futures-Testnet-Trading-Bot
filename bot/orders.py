from typing import Any, Dict, Optional

from .client import BinanceClient
from .logging_config import get_logger

logger = get_logger("orders")


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Place a futures order on Binance testnet.

    Supported types:
      - MARKET: executes immediately at current price
      - LIMIT: executes when market reaches your price (needs timeInForce)
      - STOP_MARKET: triggers a market order when stop price is hit
    """
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price required for LIMIT order.")
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good Till Cancelled

    elif order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValueError("Stop price required for STOP_MARKET order.")
        params["stopPrice"] = stop_price

    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stopPrice=%s",
        side,
        order_type,
        symbol,
        quantity,
        price,
        stop_price,
    )

    result = client._post("/fapi/v1/order", params)

    logger.info(
        "Order placed | orderId=%s status=%s executedQty=%s avgPrice=%s",
        result.get("orderId"),
        result.get("status"),
        result.get("executedQty"),
        result.get("avgPrice"),
    )

    return result


def format_order_response(order: Dict[str, Any]) -> str:
    lines = [
        "",
        "  Order ID      : " + str(order.get("orderId", "N/A")),
        "  Symbol        : " + str(order.get("symbol", "N/A")),
        "  Side          : " + str(order.get("side", "N/A")),
        "  Type          : " + str(order.get("type", "N/A")),
        "  Status        : " + str(order.get("status", "N/A")),
        "  Orig Qty      : " + str(order.get("origQty", "N/A")),
        "  Executed Qty  : " + str(order.get("executedQty", "N/A")),
        "  Avg Price     : " + str(order.get("avgPrice", "N/A")),
        "  Price         : " + str(order.get("price", "N/A")),
    ]
    if order.get("stopPrice") and order.get("stopPrice") != "0":
        lines.append("  Stop Price    : " + str(order.get("stopPrice")))
    lines.append("  Time in Force : " + str(order.get("timeInForce", "N/A")))
    lines.append("  Created At    : " + str(order.get("updateTime", "N/A")))
    return "\n".join(lines)
