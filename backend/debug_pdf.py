#!/usr/bin/env python3
"""
Debug script to analyze PDF structure and help understand how to parse it.
Usage: python debug_pdf.py <path_to_pdf>
"""

import sys
import pdfplumber
import json


def analyze_pdf(pdf_path):
    """Analyze PDF structure and print detailed information."""
    print(f"\n{'='*80}")
    print(f"Analyzing PDF: {pdf_path}")
    print(f"{'='*80}\n")

    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total Pages: {len(pdf.pages)}\n")

            for page_num, page in enumerate(pdf.pages, 1):
                print(f"\n{'-'*80}")
                print(f"PAGE {page_num}")
                print(f"{'-'*80}\n")

                # Extract and display text
                text = page.extract_text()
                if text:
                    print("TEXT CONTENT (first 500 chars):")
                    print(text[:500])
                    print("...\n")

                # Extract and display tables
                tables = page.extract_tables()
                print(f"\nNumber of tables found: {len(tables) if tables else 0}\n")

                if tables:
                    for table_num, table in enumerate(tables, 1):
                        print(f"TABLE {table_num}:")
                        print(f"  Rows: {len(table)}")
                        print(f"  Columns: {len(table[0]) if table and table[0] else 0}")
                        print("\n  First 5 rows:")

                        for i, row in enumerate(table[:5]):
                            print(f"    Row {i}: {row}")

                        print()

                # Check for words that might help identify structure
                if text:
                    text_lower = text.lower()
                    keywords = ['date', 'transaction', 'debit', 'credit', 'balance',
                               'description', 'amount', 'withdrawal', 'deposit']
                    found_keywords = [kw for kw in keywords if kw in text_lower]

                    if found_keywords:
                        print(f"Found keywords: {', '.join(found_keywords)}")
                        print()

                # Look for bank identifiers
                if text:
                    banks = {
                        'ICICI': ['icici', 'www.icicibank.com'],
                        'HDFC': ['hdfc', 'www.hdfcbank.com'],
                        'SBI': ['state bank', 'sbi', 'www.sbi.co.in'],
                        'Axis': ['axis', 'www.axisbank.com'],
                        'Kotak': ['kotak', 'www.kotak.com'],
                    }

                    detected_bank = None
                    for bank, patterns in banks.items():
                        if any(pattern in text.lower() for pattern in patterns):
                            detected_bank = bank
                            break

                    if detected_bank:
                        print(f"Detected Bank: {detected_bank}\n")

    except Exception as e:
        print(f"Error analyzing PDF: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python debug_pdf.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    analyze_pdf(pdf_path)
