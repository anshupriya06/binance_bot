#!/usr/bin/env python3

import argparse
import logging
import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
import sys
from typing import Optional

# ---------- CONFIG ----------
TESTNET_BASE = "https://testnet.binancefuture.com"  # as per your assignment
ORDER_ENDPOINT = "/fapi/v1/order"
SERVER_TIME = "/fapi/v1/time"

LOG_FILENAME = "binance_bot.log"
# ----------------------------

# Configure logging
logger = logging.getLogger("BasicBot")
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(LOG_FILENAME)
fh.setLevel(logging.DEBUG)
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s")
fh.setFormatter(formatter)
ch.setFormatter(formatter)
logger.addHandler(fh)
logger.addHandler(ch)


class BasicBot:
    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE, recv_window: int = 5000):
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("")
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})
        self.recv_window = recv_window

        logger.info("BasicBot initialized with base_url=%s", self.base_url)

    def _get_server_time(self):
        url = self.base_url + SERVER_TIME
        try:
            logger.debug("GET %s", url)
            r = self.session.get(url, timeout=10)
            r.raise_for_status()
            return r.json()["serverTime"]
        except Exception as e:
            logger.exception("Failed to fetch server time: %s", e)
            # fallback to local time in ms
            return int(time.time() * 1000)

    def _sign_payload(self, params: dict) -> str:
        """
        Returns signature for a params dict and appends signature to param string.
        """
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"{query_string}&signature={signature}"

    def _post(self, path: str, params: dict) -> dict:
        """
        Signed POST helper for endpoints like /fapi/v1/order.
        """
        url = self.base_url + path
        try:
            params["timestamp"] = self._get_server_time()
            params["recvWindow"] = self.recv_window
            signed_q = self._sign_payload(params)
            full_url = f"{url}?{signed_q}"
            logger.info("POST %s", full_url)
            r = self.session.post(full_url, timeout=30)
            logger.debug("Response status: %s, body: %s", r.status_code, r.text)
            r.raise_for_status()
            return r.json()
        except requests.HTTPError as he:
            # try to show error json if any
            try:
                err = he.response.json()
            except Exception:
                err = he.response.text if he.response is not None else str(he)
            logger.error("HTTP error: %s", err)
            raise
        except Exception as e:
            logger.exception("Request failed: %s", e)
            raise

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
        reduceOnly: bool = False,
        positionSide: Optional[str] = None,
        extra_params: Optional[dict] = None,
    ) -> dict:
        """
        Place a single order (market or limit) on Binance Futures (USDT-M).
        Returns order response dict on success.
        """
        side = side.upper()
        order_type = order_type.upper()
        symbol = symbol.upper()

        # Basic input validation
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")
        if order_type not in ("MARKET", "LIMIT"):
            raise ValueError("order_type must be MARKET or LIMIT")

        if quantity <= 0:
            raise ValueError("quantity must be > 0")

        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": float(quantity),
            "reduceOnly": "true" if reduceOnly else "false",
        }
        if positionSide:
            params["positionSide"] = positionSide

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("price is required for LIMIT orders")
            params["price"] = float(price)
            params["timeInForce"] = time_in_force

        if extra_params:
            params.update(extra_params)

        logger.info("Placing order: %s %s %s qty=%s price=%s", symbol, side, order_type, quantity, price)
        resp = self._post(ORDER_ENDPOINT, params)
        logger.info("Order placed: id=%s status=%s", resp.get("orderId"), resp.get("status"))
        return resp

    def twap(self, symbol: str, side: str, total_qty: float, slices: int = 4, interval: int = 15):
        """
        Simple TWAP implementation: splits total_qty into `slices` equal parts,
        placing market orders spaced by `interval` seconds.
        """
        if slices < 1:
            raise ValueError("slices must be >=1")
        slice_qty = float(total_qty) / slices
        logger.info("Starting TWAP: %s total_qty=%s slices=%d (each=%s) interval=%ds", symbol, total_qty, slices, slice_qty, interval)
        results = []
        for i in range(slices):
            logger.info("TWAP slice %d/%d: executing market order for quantity=%s", i + 1, slices, slice_qty)
            try:
                res = self.place_order(symbol=symbol, side=side, order_type="MARKET", quantity=slice_qty)
                results.append(res)
            except Exception as e:
                logger.exception("TWAP slice failed: %s", e)
                results.append({"error": str(e)})
            if i < slices - 1:
                logger.info("Sleeping %d seconds before next slice...", interval)
                time.sleep(interval)
        logger.info("TWAP complete.")
        return results


def parse_args():
    p = argparse.ArgumentParser(description="Simplified Binance Futures Testnet Bot")
    p.add_argument("--api-key", required=True, help="Binance API key (testnet)")
    p.add_argument("--api-secret", required=True, help="Binance API secret (testnet)")
    p.add_argument("--base-url", default=TESTNET_BASE, help="Base URL (testnet default)")
    p.add_argument("--symbol", required=True, help="Trading pair symbol, e.g., BTCUSDT")
    p.add_argument("--side", required=True, choices=["BUY", "SELL"], help="BUY or SELL")
    p.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "TWAP"], help="Order type")
    p.add_argument("--quantity", type=float, required=True, help="Order quantity")
    p.add_argument("--price", type=float, help="Price for LIMIT orders")
    p.add_argument("--time-in-force", default="GTC", help="Time in force for LIMIT (GTC/FOK/IOC)")
    p.add_argument("--slices", type=int, default=4, help="TWAP slices (if type=TWAP)")
    p.add_argument("--interval", type=int, default=15, help="Seconds between TWAP slices")
    return p.parse_args()


def main():
    args = parse_args()

    # Create bot
    bot = BasicBot(api_key=args.api_key, api_secret=args.api_secret, base_url=args.base_url)

    try:
        if args.type == "TWAP":
            # TWAP validation
            if args.quantity <= 0 or args.slices < 1:
                raise ValueError("Invalid TWAP parameters")
            result = bot.twap(symbol=args.symbol, side=args.side, total_qty=args.quantity, slices=args.slices, interval=args.interval)
            logger.info("TWAP results: %s", result)
            print("TWAP completed. See log file for details:", LOG_FILENAME)
        else:
            # MARKET or LIMIT
            resp = bot.place_order(
                symbol=args.symbol,
                side=args.side,
                order_type=args.type,
                quantity=args.quantity,
                price=args.price,
                time_in_force=args.time_in_force
            )
            # Print a concise order summary to stdout
            summary = {
                "symbol": resp.get("symbol"),
                "orderId": resp.get("orderId"),
                "status": resp.get("status"),
                "transactTime": resp.get("transactTime", resp.get("updateTime")),
                "price": resp.get("price"),
                "origQty": resp.get("origQty"),
                "executedQty": resp.get("executedQty"),
                "fills": resp.get("fills"),
            }
            print("Order response summary:")
            for k, v in summary.items():
                print(f"  {k}: {v}")
            print(f"\nFull response logged to {LOG_FILENAME}")
    except Exception as e:
        logger.exception("Operation failed: %s", e)
        print("Operation failed. See log for details:", LOG_FILENAME)


if __name__ == "__main__":
    main()
