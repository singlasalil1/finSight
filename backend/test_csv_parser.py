#!/usr/bin/env python3
"""Test CSV parser with Indian Bank statement."""

import sys
from app.parsers.csv_parser import CSVParser

def test_csv_parser(csv_path):
    print(f"Testing CSV parser on: {csv_path}\n")

    parser = CSVParser(csv_path)
    result = parser.parse()

    print(f"\nResults:")
    print(f"  Bank: {result['bank_name']}")
    print(f"  Total Transactions: {result['total_count']}")
    print(f"\nFirst 5 transactions:")

    for i, trans in enumerate(result['transactions'][:5], 1):
        print(f"\n{i}. {trans['date']}")
        print(f"   Description: {trans['description'][:80]}")
        print(f"   Amount: {trans['amount']}")
        print(f"   Type: {trans['type']}")
        print(f"   Balance: {trans.get('balance', 'N/A')}")
        print(f"   Person: {trans.get('person_name', 'N/A')}")
        print(f"   Phone: {trans.get('phone_number', 'N/A')}")

    print(f"\n\nSummary:")
    total_debit = sum(t['amount'] for t in result['transactions'] if t['type'] == 'debit')
    total_credit = sum(t['amount'] for t in result['transactions'] if t['type'] == 'credit')
    print(f"  Total Debit: ₹{total_debit:,.2f}")
    print(f"  Total Credit: ₹{total_credit:,.2f}")
    print(f"  Net: ₹{total_credit - total_debit:,.2f}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_csv_parser.py <csv_path>")
        sys.exit(1)

    test_csv_parser(sys.argv[1])
