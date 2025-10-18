#!/usr/bin/env python3
"""Direct test of PDF parser without going through API."""

import sys
from app.parsers.pdf_parser import PDFParser

def test_parser(pdf_path):
    print(f"Testing parser on: {pdf_path}\n")

    parser = PDFParser(pdf_path)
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

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_parser_direct.py <pdf_path>")
        sys.exit(1)

    test_parser(sys.argv[1])
