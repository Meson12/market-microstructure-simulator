"""Minimal price-time-priority limit order book."""

from dataclasses import dataclass, field


@dataclass
class Order:
    order_id: int
    side: str
    price: float
    quantity: int
    timestamp: int
    remaining: int = field(init=False)

    def __post_init__(self):
        if self.side not in ("buy", "sell"):
            raise ValueError("side must be 'buy' or 'sell'")
        if self.price <= 0 or self.quantity <= 0:
            raise ValueError("price and quantity must be positive")
        self.remaining = self.quantity


class OrderBook:
    def __init__(self):
        self.bids = []
        self.asks = []
        self.orders = {}
        self.trades = []
        self._clock = 0

    def _sort(self):
        self.bids.sort(key=lambda o: (-o.price, o.timestamp))
        self.asks.sort(key=lambda o: (o.price, o.timestamp))

    def _crosses(self, incoming):
        opposite = self.asks if incoming.side == "buy" else self.bids
        if not opposite:
            return False
        return incoming.price >= opposite[0].price if incoming.side == "buy" else incoming.price <= opposite[0].price

    def submit_limit(self, order_id, side, price, quantity):
        if order_id in self.orders:
            raise ValueError("duplicate order_id")
        self._clock += 1
        incoming = Order(order_id, side, float(price), int(quantity), self._clock)
        opposite = self.asks if side == "buy" else self.bids
        resting = self.bids if side == "buy" else self.asks
        fills = []
        while incoming.remaining and self._crosses(incoming):
            maker = opposite[0]
            qty = min(incoming.remaining, maker.remaining)
            incoming.remaining -= qty
            maker.remaining -= qty
            fills.append({"price": maker.price, "quantity": qty,
                          "maker_order_id": maker.order_id, "taker_order_id": order_id})
            self.trades.append(fills[-1])
            if maker.remaining == 0:
                opposite.pop(0)
                self.orders.pop(maker.order_id, None)
        if incoming.remaining:
            resting.append(incoming)
            self.orders[order_id] = incoming
            self._sort()
        return fills

    def submit_market(self, side, quantity):
        if side not in ("buy", "sell") or quantity <= 0:
            raise ValueError("invalid market order")
        remaining, fills = int(quantity), []
        book = self.asks if side == "buy" else self.bids
        while remaining and book:
            maker = book[0]
            qty = min(remaining, maker.remaining)
            remaining -= qty
            maker.remaining -= qty
            fill = {"price": maker.price, "quantity": qty, "maker_order_id": maker.order_id}
            fills.append(fill)
            self.trades.append(fill)
            if maker.remaining == 0:
                book.pop(0)
                self.orders.pop(maker.order_id, None)
        return {"fills": fills, "unfilled_quantity": remaining}

    def cancel(self, order_id):
        order = self.orders.pop(order_id, None)
        if order is None:
            return False
        book = self.bids if order.side == "buy" else self.asks
        book.remove(order)
        return True

    @property
    def best_bid(self):
        return self.bids[0].price if self.bids else None

    @property
    def best_ask(self):
        return self.asks[0].price if self.asks else None

    @property
    def mid_price(self):
        if self.best_bid is None or self.best_ask is None:
            return None
        return (self.best_bid + self.best_ask) / 2

    def depth(self, side):
        book = self.bids if side == "buy" else self.asks if side == "sell" else None
        if book is None:
            raise ValueError("side must be buy or sell")
        totals = {}
        for order in book:
            totals[order.price] = totals.get(order.price, 0) + order.remaining
        return sorted(totals.items(), reverse=(side == "buy"))
