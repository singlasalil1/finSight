#!/usr/bin/env python3
"""
Test script to verify PDF upload and parsing works correctly.
Usage: python test_upload.py <path_to_pdf>
"""

import sys
import requests
from pathlib import Path


def test_upload(pdf_path: str):
    """Test uploading a PDF and check if transactions are created."""

    if not Path(pdf_path).exists():
        print(f"Error: File not found: {pdf_path}")
        return

    print(f"\n{'='*80}")
    print(f"Testing PDF Upload: {pdf_path}")
    print(f"{'='*80}\n")

    # Upload the PDF
    print("1. Uploading PDF...")
    url = "http://localhost:8000/api/uploads/"

    with open(pdf_path, 'rb') as f:
        files = {'file': (Path(pdf_path).name, f, 'application/pdf')}

        try:
            response = requests.post(url, files=files)
            response.raise_for_status()

            result = response.json()
            print(f"✓ Upload successful!")
            print(f"  - Upload ID: {result['id']}")
            print(f"  - Filename: {result['filename']}")
            print(f"  - Bank: {result['bank_name']}")
            print(f"  - Status: {result['status']}")
            print(f"  - Total Transactions: {result['total_transactions']}\n")

            upload_id = result['id']

        except requests.exceptions.RequestException as e:
            print(f"✗ Upload failed: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"  Response: {e.response.text}")
            return

    # Check transactions in database
    print("2. Checking transactions in database...")
    try:
        response = requests.get("http://localhost:8000/api/transactions/")
        response.raise_for_status()

        transactions = response.json()
        print(f"✓ Found {len(transactions)} transactions in database\n")

        if transactions:
            print("First 5 transactions:")
            for i, t in enumerate(transactions[:5], 1):
                print(f"  {i}. {t['date']} - {t['description'][:50]}... - {t['type']} ${t['amount']}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to fetch transactions: {str(e)}")

    # Get upload details
    print(f"\n3. Getting upload details...")
    try:
        response = requests.get(f"http://localhost:8000/api/uploads/{upload_id}")
        response.raise_for_status()

        upload = response.json()
        print(f"✓ Upload details:")
        print(f"  - ID: {upload['id']}")
        print(f"  - Filename: {upload['filename']}")
        print(f"  - Bank: {upload['bank_name']}")
        print(f"  - Status: {upload['status']}")
        print(f"  - Transactions: {upload['total_transactions']}")

        if upload.get('error_message'):
            print(f"  - Error: {upload['error_message']}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to fetch upload details: {str(e)}")

    # Check stats
    print(f"\n4. Getting transaction stats...")
    try:
        response = requests.get("http://localhost:8000/api/transactions/stats/summary")
        response.raise_for_status()

        stats = response.json()
        print(f"✓ Transaction statistics:")
        print(f"  - Total Transactions: {stats['total_transactions']}")
        print(f"  - Total Inflow: ${stats['total_inflow']:.2f}")
        print(f"  - Total Outflow: ${stats['total_outflow']:.2f}")
        print(f"  - Net Balance: ${stats['net_balance']:.2f}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to fetch stats: {str(e)}")

    print(f"\n{'='*80}")
    print("Test completed!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_upload.py <path_to_pdf>")
        print("\nMake sure the backend server is running on http://localhost:8000")
        sys.exit(1)

    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code != 200:
            print("Error: Backend server is not responding correctly")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("Error: Cannot connect to backend server at http://localhost:8000")
        print("Please start the server first:")
        print("  cd backend && uvicorn app.main:app --reload")
        sys.exit(1)

    pdf_path = sys.argv[1]
    test_upload(pdf_path)
