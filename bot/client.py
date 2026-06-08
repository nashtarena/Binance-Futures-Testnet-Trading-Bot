import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import get_logger

logger = get_logger("client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class NetworkError(Exception):
    pass


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _post(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = self._timestamp()
        params = self._sign(params)
        url = f"{BASE_URL}{endpoint}"

        logger.debug("POST %s | params: %s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            response = self.session.post(url, data=params, timeout=10)
        except requests.exceptions.ConnectionError as e:
            logger.error("Network connection error: %s", e)
            raise NetworkError(f"Could not connect to Binance: {e}") from e
        except requests.exceptions.Timeout:
            logger.error("Request timed out for %s", url)
            raise NetworkError("Request timed out. Check your internet connection.")

        logger.debug("Response %s | body: %s", response.status_code, response.text)

        try:
            data = response.json()
        except Exception:
            logger.error("Non-JSON response: %s", response.text)
            raise BinanceAPIError(-1, f"Unexpected response: {response.text}")

        if "code" in data and data["code"] != 200 and response.status_code != 200:
            logger.error("API error: %s", data)
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        params = params or {}
        url = f"{BASE_URL}{endpoint}"
        logger.debug("GET %s | params: %s", url, params)

        try:
            response = self.session.get(url, params=params, timeout=10)
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Could not connect to Binance: {e}") from e
        except requests.exceptions.Timeout:
            raise NetworkError("Request timed out.")

        logger.debug("Response %s | body: %s", response.status_code, response.text)

        try:
            data = response.json()
        except Exception:
            raise BinanceAPIError(-1, f"Unexpected response: {response.text}")

        return data

    def get_server_time(self) -> int:
        data = self._get("/fapi/v1/time")
        return data["serverTime"]

    def ping(self) -> bool:
        try:
            self._get("/fapi/v1/ping")
            return True
        except Exception:
            return False
