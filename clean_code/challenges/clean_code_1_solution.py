class TransactionHandlingError(Exception):
    pass


class NoTransactionsError(TransactionHandlingError):
    pass


class InvalidTransactionTypeError(TransactionHandlingError):
    pass


class InvalidTransactionMethodError(TransactionHandlingError):
    pass


class InvalidTransactionStatusError(TransactionHandlingError):
    pass


def main():
    transactions = [
        {
            "id": "t1",
            "type": "PAYMENT",
            "status": "OPEN",
            "method": "CREDIT_CARD",
            "amount": "23.99",
        },
        {
            "id": "t2",
            "type": "PAYMENT",
            "status": "OPEN",
            "method": "PAYPAL",
            "amount": "100.43",
        },
        {
            "id": "t3",
            "type": "REFUND",
            "status": "OPEN",
            "method": "CREDIT_CARD",
            "amount": "10.99",
        },
        {
            "id": "t4",
            "type": "PAYMENT",
            "status": "CLOSED",
            "method": "PLAN",
            "amount": "15.99",
        },
    ]

    try:
        process_transactions(transactions)
    except TransactionHandlingError as e:
        _show_error_message("Error processing transactions: " + str(e))


def process_transactions(transactions):
    if _is_empty(transactions):
        raise NoTransactionsError("No transactions provided!")
    for transaction in transactions:
        try:
            _process_transaction(transaction)
        except TransactionHandlingError as e:
            _show_error_message("Error processing transaction: " + str(e))


def _process_transaction(transaction):
    if not is_open(transaction):
        raise InvalidTransactionStatusError(
            "Invalid transaction status! " + transaction["status"]
        )
    handler = _get_handler(transaction)
    if handler:
        return handler(transaction)


def _get_handler(transaction):
    method_handler_map = _get_type_handler_map(transaction)
    if not method_handler_map:
        raise InvalidTransactionTypeError(
            "Invalid transaction type! " + transaction["type"]
        )
    return _get_method_handler(transaction, method_handler_map)


def _get_method_handler(transaction, method_handler_map):
    handler = method_handler_map.get(transaction["method"])
    if not handler:
        raise InvalidTransactionMethodError(
            "Invalid transaction method! " + transaction["method"]
        )
    return handler


def _get_type_handler_map(transaction):
    return PROCESS_HANDLERS.get(transaction["type"], {})


def is_open(transaction):
    return transaction["status"] == "OPEN"


def process_credit_card_payment(transaction):
    print("Processing credit card payment for amount: " + transaction["amount"])


def process_credit_card_refund(transaction):
    print("Processing credit card refund for amount: " + transaction["amount"])


def process_pay_pal_payment(transaction):
    print("Processing PayPal payment for amount: " + transaction["amount"])


def process_pay_pal_refund(transaction):
    print("Processing PayPal refund for amount: " + transaction["amount"])


def process_plan_payment(transaction):
    print("Processing plan payment for amount: " + transaction["amount"])


def process_plan_refund(transaction):
    print("Processing plan refund for amount: " + transaction["amount"])


PROCESS_HANDLERS = {
    "PAYMENT": {
        "CREDIT_CARD": process_credit_card_payment,
        "PAYPAL": process_pay_pal_payment,
        "PLAN": process_plan_payment,
    },
    "REFUND": {
        "CREDIT_CARD": process_credit_card_refund,
        "PAYPAL": process_pay_pal_refund,
        "PLAN": process_plan_refund,
    },
}


def _show_error_message(msg, *args):
    print(msg, *args)


def _is_empty(transactions):
    has_transactions = transactions and len(transactions) > 0
    return not has_transactions


if __name__ == "__main__":
    main()
