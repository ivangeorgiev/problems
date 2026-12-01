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

    process_transactions(transactions)


def process_transactions(transactions):
    if transactions and len(transactions) > 0:
        for transaction in transactions:
            if transaction["type"] == "PAYMENT":
                if transaction["status"] == "OPEN":
                    if transaction["method"] == "CREDIT_CARD":
                        process_credit_card_payment(transaction)
                    elif transaction["method"] == "PAYPAL":
                        process_pay_pal_payment(transaction)
                    elif transaction["method"] == "PLAN":
                        process_plan_payment(transaction)
                else:
                    print("Invalid transaction type!")
            elif transaction["type"] == "REFUND":
                if transaction["status"] == "OPEN":
                    if transaction["method"] == "CREDIT_CARD":
                        process_credit_card_refund(transaction)
                    elif transaction["method"] == "PAYPAL":
                        process_pay_pal_refund(transaction)
                    elif transaction["method"] == "PLAN":
                        process_plan_refund(transaction)
                else:
                    print("Invalid transaction type!", transaction)
            else:
                print("Invalid transaction type!", transaction)
    else:
        print("No transactions provided!")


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


if __name__ == "__main__":
    main()
