from order_book import OrderBook


def main():
    book = OrderBook()
    book.submit_limit(1, "buy", 99.5, 10)
    book.submit_limit(2, "buy", 99.5, 5)
    book.submit_limit(3, "sell", 100.5, 8)
    print("Before:", book.best_bid, book.best_ask, book.mid_price)
    result = book.submit_market("buy", 12)
    print("Market buy fills:", result["fills"])
    print("Unfilled:", result["unfilled_quantity"])
    print("After:", book.best_bid, book.best_ask, book.mid_price)


if __name__ == "__main__":
    main()
