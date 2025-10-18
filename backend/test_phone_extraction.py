#!/usr/bin/env python3
"""Test phone number extraction."""

from app.parsers.bank_patterns import extract_phone_number

test_cases = [
    "WITHDRAWALTRANSFER UPITRANSFER/001211934598/NATRANSFER TO97215019917",
    "WITHDRAWALTRANSFER UPITRANSFER/001517227369/NATRANSFER TO97215019917",
    "/UPI TRANSFER003259654123ZomatoOnlineOrder TRANSFERTO 97215019917",
    "BY TRANSFERUPITRANSFER/004072694788/Payment from PhonePeTRANSFERFROM97216019916",
    "WITHDRAWALTRANSFER UPITRANSFER/006742504318/Zomato paymentTRANSFER TO97215019917",
    "ATM WDL ATMWDL SEQ NO001010217715ATM IDC0128108",
]

print("Testing Phone Number Extraction")
print("=" * 80)

for desc in test_cases:
    phone = extract_phone_number(desc)
    print(f"\nDescription: {desc[:70]}...")
    print(f"Extracted:   {phone if phone else '(None)'}")
    print("-" * 80)
