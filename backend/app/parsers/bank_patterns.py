import re
from typing import Dict, List, Pattern, Optional
from fuzzywuzzy import fuzz

# Bank identification patterns
BANK_PATTERNS = {
    "ICICI": [
        r"ICICI\s+Bank",
        r"www\.icicibank\.com",
    ],
    "HDFC": [
        r"HDFC\s+Bank",
        r"www\.hdfcbank\.com",
    ],
    "SBI": [
        r"State\s+Bank\s+of\s+India",
        r"www\.sbi\.co\.in",
    ],
    "AXIS": [
        r"Axis\s+Bank",
        r"www\.axisbank\.com",
    ],
    "KOTAK": [
        r"Kotak\s+Mahindra\s+Bank",
        r"www\.kotak\.com",
    ],
    "INDIAN_BANK": [
        r"INDIAN\s+BANK",
        r"www\.indianbank\.in",
    ],
}

# Common date patterns for Indian banks
DATE_PATTERNS = [
    r"\d{2}[/-]\d{2}[/-]\d{4}",  # DD-MM-YYYY or DD/MM/YYYY
    r"\d{2}\s+[A-Za-z]{3}\s+\d{4}",  # DD MMM YYYY
    r"\d{4}[/-]\d{2}[/-]\d{2}",  # YYYY-MM-DD
]

# Amount patterns (Indian format with commas)
AMOUNT_PATTERNS = [
    r"₹?\s*[\d,]+\.\d{2}",  # ₹1,234.56 or 1,234.56
    r"[\d,]+\.\d{2}\s*(?:Cr|Dr)?",  # 1,234.56 Cr/Dr
]

# Transaction description cleanup patterns
CLEANUP_PATTERNS = [
    (r"UPI/\d+/", "UPI - "),  # Clean UPI transaction IDs
    (r"NEFT/\w+/", "NEFT - "),  # Clean NEFT references
    (r"IMPS/\w+/", "IMPS - "),  # Clean IMPS references
    (r"\s+", " "),  # Multiple spaces to single space
]

# Person/vendor name extraction patterns
# These patterns help extract meaningful names from transaction descriptions
# Order matters - more specific patterns first
PERSON_EXTRACTION_PATTERNS = [
    # UPI patterns - Indian Bank format
    r"TRANSFER/\d+/([A-Za-z][A-Za-z\s]+?)(?:\s*TRANSFER|\s*TO|\s*FROM|$)",  # /123456/Swiggy...TRANSFER
    r"Oid\d+@([A-Za-z]+)",  # Oid10568311515@PaytmAddM
    r"Payment\s+(?:from|to)\s+([A-Za-z][A-Za-z\s]+?)(?:TRANSFER|$)",  # Payment from PhonePe
    r"/([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:payment|order)",  # /Zomato payment, /Swiggy order

    # Standard UPI/NEFT/IMPS patterns
    r"(?:UPI|NEFT|IMPS)[/-](?:\w+[/-])*([A-Z][A-Za-z\s]+?)(?:/|TRANSFER|\d|$)",
    r"(?:TO|FROM)\s+([A-Z][A-Za-z\s]+?)(?:\s+A/C|\s*\d|TRANSFER|$)",
]

# Known merchant/vendor patterns (case-insensitive)
KNOWN_MERCHANTS = [
    "swiggy", "zomato", "amazon", "flipkart", "paytm", "phonepe", "googlepay",
    "uber", "ola", "rapido", "netflix", "spotify", "hotstar", "prime",
    "myntra", "ajio", "bigbasket", "grofers", "blinkit", "dunzo",
    "makemytrip", "goibibo", "oyo", "airbnb", "bookmyshow",
    "zerodha", "groww", "upstox", "cred", "razorpay",
]

# Vendor normalization rules - exact mappings
VENDOR_NORMALIZATION_MAP = {
    # PhonePe variations
    "phonepe": "PhonePe",
    "phone pe": "PhonePe",
    "phonpe": "PhonePe",

    # Swiggy variations
    "swiggy": "Swiggy",
    "swigy": "Swiggy",
    "swiggyorder": "Swiggy",
    "swiggy food": "Swiggy",

    # Zomato variations
    "zomato": "Zomato",
    "zomatoonline": "Zomato",
    "zomatoonlineorder": "Zomato",
    "zomato payment": "Zomato",

    # Paytm variations
    "paytm": "Paytm",
    "paytmaddm": "Paytm",
    "paytmairl": "Paytm",
    "paytm wallet": "Paytm",

    # Amazon variations
    "amazon": "Amazon",
    "amazon purchase": "Amazon",
    "amazonpay": "Amazon",

    # Groww variations
    "groww": "Groww",
    "grow": "Groww",

    # UPI generic
    "upi": "UPI Payment",
    "upitransfer": "UPI Payment",
    "upi transfer": "UPI Payment",

    # Google Pay
    "googlepay": "Google Pay",
    "google pay": "Google Pay",
    "gpay": "Google Pay",

    # Uber
    "uber": "Uber",
    "uber india": "Uber",

    # Ola
    "ola": "Ola",
    "ola cabs": "Ola",

    # Rapido
    "rapido": "Rapido",
    "rapidorecharge": "Rapido",
    "rapidorechargewallet": "Rapido",

    # Flipkart
    "flipkart": "Flipkart",
    "flipkart india": "Flipkart",

    # Generic payment types
    "merchant": "Merchant Payment",
    "merchant inc": "Merchant Payment",
    "verified merchant": "Merchant Payment",

    # ATM/Charges
    "charge": "Service Charge",
    "charges": "Service Charge",
}

# Categories for generic grouping
VENDOR_CATEGORIES = {
    "Food Delivery": ["swiggy", "zomato", "uber eats", "dunzo"],
    "Transport": ["uber", "ola", "rapido"],
    "E-commerce": ["amazon", "flipkart", "myntra", "ajio"],
    "Payments": ["phonepe", "paytm", "googlepay", "google pay", "upi payment"],
    "Investments": ["groww", "zerodha", "upstox"],
    "Entertainment": ["netflix", "spotify", "hotstar", "prime", "bookmyshow"],
}

# Category keyword mapping
CATEGORY_KEYWORDS = {
    "Food & Dining": [
        "swiggy", "zomato", "restaurant", "cafe", "food", "pizza", "burger",
        "dominos", "mcdonald", "kfc", "subway", "starbucks"
    ],
    "Transportation": [
        "uber", "ola", "rapido", "metro", "petrol", "fuel", "parking",
        "fastag", "toll", "car", "bike"
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra", "ajio", "shopping", "mall",
        "supermarket", "bigbasket", "grofers", "blinkit"
    ],
    "Bills & Utilities": [
        "electricity", "water", "gas", "internet", "broadband", "mobile",
        "recharge", "postpaid", "bill payment", "airtel", "jio", "vi"
    ],
    "Entertainment": [
        "netflix", "prime", "hotstar", "spotify", "youtube", "movie",
        "cinema", "bookmyshow", "paytm movies"
    ],
    "Healthcare": [
        "hospital", "pharmacy", "medicine", "doctor", "clinic", "apollo",
        "netmeds", "1mg", "health", "medical"
    ],
    "Education": [
        "school", "college", "university", "course", "tuition", "books",
        "udemy", "coursera", "education"
    ],
    "Travel": [
        "flight", "hotel", "makemytrip", "goibibo", "cleartrip", "booking",
        "airbnb", "oyo", "travel", "ticket"
    ],
    "Investment": [
        "mutual fund", "sip", "stock", "zerodha", "groww", "upstox",
        "investment", "trading"
    ],
    "Rent": [
        "rent", "lease", "housing", "accommodation"
    ],
    "Salary": [
        "salary", "wages", "payroll", "income"
    ],
    "Loan/EMI": [
        "emi", "loan", "instalment", "mortgage", "credit card bill"
    ],
    "ATM Withdrawal": [
        "atm", "withdrawal", "cash"
    ],
}


def identify_bank(text: str) -> str:
    """Identify the bank from PDF text."""
    for bank, patterns in BANK_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return bank
    return "UNKNOWN"


def normalize_vendor_name(vendor_name: Optional[str]) -> Optional[str]:
    """
    Normalize vendor name using fuzzy matching and predefined rules.
    Groups similar vendor names together (e.g., PhonePe, phonepe, Phonepe -> PhonePe)
    """
    if not vendor_name:
        return None

    # Clean the vendor name
    cleaned = vendor_name.strip()

    # Check exact match in normalization map (case-insensitive)
    cleaned_lower = cleaned.lower()
    if cleaned_lower in VENDOR_NORMALIZATION_MAP:
        return VENDOR_NORMALIZATION_MAP[cleaned_lower]

    # Remove common suffixes/prefixes for matching
    cleaned_for_matching = re.sub(r'\s+(payment|order|wallet|transfer|india|inc\.?|pvt\.?|ltd\.?)$', '', cleaned_lower, flags=re.IGNORECASE)

    # Check if cleaned version matches
    if cleaned_for_matching in VENDOR_NORMALIZATION_MAP:
        return VENDOR_NORMALIZATION_MAP[cleaned_for_matching]

    # Fuzzy match against known vendors
    best_match = None
    best_score = 0
    threshold = 85  # Similarity threshold

    for normalized_vendor in set(VENDOR_NORMALIZATION_MAP.values()):
        # Use token sort ratio for better matching (ignores word order)
        score = fuzz.token_sort_ratio(cleaned_lower, normalized_vendor.lower())

        if score > best_score and score >= threshold:
            best_score = score
            best_match = normalized_vendor

    if best_match:
        return best_match

    # If no fuzzy match, check for partial matches in known merchants
    for merchant in KNOWN_MERCHANTS:
        if merchant in cleaned_lower or cleaned_lower in merchant:
            # Find the normalized version
            if merchant in VENDOR_NORMALIZATION_MAP:
                return VENDOR_NORMALIZATION_MAP[merchant]
            # Return title case if not in map
            return merchant.capitalize()

    # Return original with proper title casing if no match found
    return cleaned.title()


def extract_person_name(description: str) -> str:
    """
    Extract person/vendor name from transaction description.
    Uses deterministic patterns to identify merchants, vendors, or people.
    """
    if not description:
        return None

    # Skip generic transaction types
    if description in ['CREDITINTEREST', 'ATM WITHDRAWAL', 'INTEREST']:
        return None

    # First, check for known merchants in the description (but ensure word boundaries)
    desc_lower = description.lower()
    for merchant in KNOWN_MERCHANTS:
        # Use word boundary check to avoid false matches like "cred" in "credit"
        pattern = r'\b' + re.escape(merchant) + r'\b'
        if re.search(pattern, desc_lower):
            # Return the merchant with proper capitalization and normalization
            return normalize_vendor_name(merchant)

    # Try pattern-based extraction
    for pattern in PERSON_EXTRACTION_PATTERNS:
        match = re.search(pattern, description, re.IGNORECASE)
        if match:
            name = match.group(1).strip()

            # Clean up the extracted name
            name = re.sub(r'\s+', ' ', name)  # Multiple spaces to single
            name = name.replace('AddM', '').replace('TRANSFER', '').strip()  # Remove common suffixes

            # Skip if too short or contains only special characters
            if len(name) < 2:
                continue

            # Skip if it's just numbers or transaction IDs
            if name.isdigit():
                continue

            # Skip common non-name words and generic terms
            skip_words = [
                'UPI', 'TO', 'FROM', 'TRANSFER', 'NA', 'MERCHANT', 'PAYMENT',
                'EXPRESS', 'ONLINE', 'ORDER', 'SERVICE', 'WORK', 'WOTK',
                'SOCIAL', 'PERSONAL', 'SELF'
            ]
            if name.upper() in skip_words:
                continue

            # Skip if it's too generic (single common word)
            generic_words = ['express', 'work', 'social', 'payment', 'order']
            if name.lower() in generic_words:
                continue

            # Clean up specific patterns
            # Remove transaction type prefixes
            name = re.sub(r'^(Payment|Transfer|UPI|NEFT|IMPS)\s+', '', name, flags=re.IGNORECASE)

            # Handle special cases
            if '@' in name:
                # Extract the part before @ (e.g., Paytm from Paytm@...)
                name = name.split('@')[0]

            # Format the name
            # If all caps or all lower, use title case
            if name.isupper() or name.islower():
                name = name.title()

            # Return if valid, normalized
            if len(name) >= 2:
                return normalize_vendor_name(name.strip())

    # If no pattern matched, try to extract from common structures
    # Look for "TRANSFER/number/Name" pattern
    transfer_match = re.search(r'TRANSFER/\d+/([^/TRANSFER\d]+)', description)
    if transfer_match:
        name = transfer_match.group(1).strip()
        name = re.sub(r'\s+', ' ', name)
        if len(name) > 2 and not name.isdigit():
            return normalize_vendor_name(name.title())

    return None


def extract_phone_number(description: str) -> str:
    """
    Extract phone number from transaction description.
    Primarily for UPI transactions which include phone numbers.
    """
    if not description:
        return None

    # Indian phone number patterns (10 digits, may start with country code)
    # Common patterns in UPI:
    # - TRANSFER TO97215019917
    # - TRANSFER FROM97216019916
    # - TO 9721501991
    # - /9721501991/

    patterns = [
        r'(?:TO|FROM)(\d{11})',  # TO97215019917 or FROM97216019916 (11 digits)
        r'(?:TO|FROM)\s+(\d{10})',  # TO 9721501991 or FROM 9721501991 (with space, 10 digits)
        r'/(\d{10})/',  # /9721501991/ (10 digits between slashes)
    ]

    for pattern in patterns:
        match = re.search(pattern, description)
        if match:
            phone = match.group(1)
            # Validate it looks like an Indian mobile number
            # Indian mobile numbers are 10 digits and start with 6-9
            if len(phone) == 10 and phone[0] in '6789':
                return phone
            # If 11 digits, check if first digit is 9 (mobile number without full country code)
            # OR if it starts with 91 (country code)
            elif len(phone) == 11:
                if phone.startswith('91'):
                    # Has country code 91, return 10 digits
                    return phone[1:]
                elif phone[0] in '6789':
                    # Starts with mobile prefix but has 11 digits - take last 10
                    return phone[1:]

    return None


def categorize_transaction(description: str) -> str:
    """Auto-categorize transaction based on keywords."""
    description_lower = description.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in description_lower:
                return category

    return "Miscellaneous"


def clean_amount(amount_str: str) -> float:
    """Clean and convert amount string to float."""
    # Remove currency symbols, commas, and whitespace
    cleaned = re.sub(r'[₹,\s]', '', amount_str)

    # Handle Cr/Dr suffixes
    is_credit = 'Cr' in amount_str or 'CR' in amount_str
    cleaned = re.sub(r'(Cr|Dr|CR|DR)', '', cleaned)

    try:
        return float(cleaned)
    except ValueError:
        return 0.0
