import pdfplumber
import re
from datetime import datetime
from typing import List, Dict, Any
from .bank_patterns import (
    identify_bank,
    extract_person_name,
    categorize_transaction,
    clean_amount,
    DATE_PATTERNS,
    AMOUNT_PATTERNS,
)


class PDFParser:
    """Parse bank statement PDFs and extract transactions."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.bank_name = None
        self.transactions = []

    def parse(self) -> Dict[str, Any]:
        """Main parsing method."""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                # Extract all text
                full_text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        full_text += page_text + "\n"

                # Identify bank
                self.bank_name = identify_bank(full_text)
                print(f"[DEBUG] Identified bank: {self.bank_name}")
                print(f"[DEBUG] Total pages: {len(pdf.pages)}")

                # Parse transactions based on bank
                if self.bank_name == "ICICI":
                    self.transactions = self._parse_icici(pdf)
                elif self.bank_name == "HDFC":
                    self.transactions = self._parse_hdfc(pdf)
                elif self.bank_name == "SBI":
                    self.transactions = self._parse_sbi(pdf)
                elif self.bank_name == "AXIS":
                    self.transactions = self._parse_axis(pdf)
                elif self.bank_name == "INDIAN_BANK":
                    self.transactions = self._parse_indian_bank(pdf)
                else:
                    # Generic parser
                    print(f"[DEBUG] Using generic parser")
                    self.transactions = self._parse_generic(pdf)

                print(f"[DEBUG] Total transactions found: {len(self.transactions)}")

            return {
                "bank_name": self.bank_name,
                "transactions": self.transactions,
                "total_count": len(self.transactions),
            }

        except Exception as e:
            print(f"[ERROR] PDF parsing error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Error parsing PDF: {str(e)}")

    def _parse_icici(self, pdf) -> List[Dict[str, Any]]:
        """Parse ICICI bank statement."""
        transactions = []

        for page_num, page in enumerate(pdf.pages):
            # Extract table data
            tables = page.extract_tables()
            print(f"[DEBUG] Page {page_num + 1}: Found {len(tables) if tables else 0} tables")

            if not tables:
                # Try extracting text directly if no tables found
                print(f"[DEBUG] No tables on page {page_num + 1}, trying text extraction")
                continue

            for table_num, table in enumerate(tables):
                print(f"[DEBUG] Table {table_num + 1}: {len(table) if table else 0} rows")
                if not table:
                    continue

                # ICICI typically has: Date | Description | Debit | Credit | Balance
                for row in table[1:]:  # Skip header
                    if not row or len(row) < 4:
                        continue

                    try:
                        date_str = row[0]
                        description = row[1] if len(row) > 1 else ""
                        debit = row[2] if len(row) > 2 else ""
                        credit = row[3] if len(row) > 3 else ""
                        balance = row[4] if len(row) > 4 else ""

                        # Parse date
                        trans_date = self._parse_date(date_str)
                        if not trans_date:
                            continue

                        # Determine amount and type
                        if debit and debit.strip():
                            amount = clean_amount(debit)
                            trans_type = "debit"
                        elif credit and credit.strip():
                            amount = clean_amount(credit)
                            trans_type = "credit"
                        else:
                            continue

                        if amount == 0:
                            continue

                        # Extract person name
                        person_name = extract_person_name(description)

                        # Create transaction
                        transaction = {
                            "date": trans_date.isoformat(),
                            "description": description.strip() if description else "",
                            "amount": amount,
                            "type": trans_type,
                            "balance": clean_amount(balance) if balance else None,
                            "person_name": person_name,
                            "raw_data": {
                                "original_row": row,
                                "bank": "ICICI",
                            },
                        }

                        transactions.append(transaction)

                    except Exception as e:
                        # Skip problematic rows
                        continue

        return transactions

    def _parse_hdfc(self, pdf) -> List[Dict[str, Any]]:
        """Parse HDFC bank statement."""
        transactions = []

        for page in pdf.pages:
            tables = page.extract_tables()

            for table in tables:
                if not table:
                    continue

                # HDFC format: Date | Narration | Withdrawal | Deposit | Balance
                for row in table[1:]:
                    if not row or len(row) < 4:
                        continue

                    try:
                        date_str = row[0]
                        description = row[1] if len(row) > 1 else ""
                        withdrawal = row[2] if len(row) > 2 else ""
                        deposit = row[3] if len(row) > 3 else ""
                        balance = row[4] if len(row) > 4 else ""

                        trans_date = self._parse_date(date_str)
                        if not trans_date:
                            continue

                        if withdrawal and withdrawal.strip():
                            amount = clean_amount(withdrawal)
                            trans_type = "debit"
                        elif deposit and deposit.strip():
                            amount = clean_amount(deposit)
                            trans_type = "credit"
                        else:
                            continue

                        if amount == 0:
                            continue

                        person_name = extract_person_name(description)

                        transaction = {
                            "date": trans_date.isoformat(),
                            "description": description.strip() if description else "",
                            "amount": amount,
                            "type": trans_type,
                            "balance": clean_amount(balance) if balance else None,
                            "person_name": person_name,
                            "raw_data": {
                                "original_row": row,
                                "bank": "HDFC",
                            },
                        }

                        transactions.append(transaction)

                    except Exception:
                        continue

        return transactions

    def _parse_sbi(self, pdf) -> List[Dict[str, Any]]:
        """Parse SBI bank statement."""
        transactions = []

        for page in pdf.pages:
            tables = page.extract_tables()

            for table in tables:
                if not table:
                    continue

                # SBI format varies, but typically: Date | Description | Debit | Credit | Balance
                for row in table[1:]:
                    if not row or len(row) < 4:
                        continue

                    try:
                        date_str = row[0]
                        description = " ".join([str(r) for r in row[1:-3] if r])
                        debit = row[-3] if len(row) > 2 else ""
                        credit = row[-2] if len(row) > 1 else ""
                        balance = row[-1] if len(row) > 0 else ""

                        trans_date = self._parse_date(date_str)
                        if not trans_date:
                            continue

                        if debit and debit.strip() and debit not in ["", "-", "0.00"]:
                            amount = clean_amount(debit)
                            trans_type = "debit"
                        elif credit and credit.strip() and credit not in ["", "-", "0.00"]:
                            amount = clean_amount(credit)
                            trans_type = "credit"
                        else:
                            continue

                        if amount == 0:
                            continue

                        person_name = extract_person_name(description)

                        transaction = {
                            "date": trans_date.isoformat(),
                            "description": description.strip(),
                            "amount": amount,
                            "type": trans_type,
                            "balance": clean_amount(balance) if balance else None,
                            "person_name": person_name,
                            "raw_data": {
                                "original_row": row,
                                "bank": "SBI",
                            },
                        }

                        transactions.append(transaction)

                    except Exception:
                        continue

        return transactions

    def _parse_axis(self, pdf) -> List[Dict[str, Any]]:
        """Parse Axis bank statement."""
        # Similar to ICICI/HDFC parsing
        return self._parse_icici(pdf)  # Axis format is similar to ICICI

    def _parse_indian_bank(self, pdf) -> List[Dict[str, Any]]:
        """Parse Indian Bank statement."""
        transactions = []
        print("[DEBUG] Using Indian Bank parser")

        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            print(f"[DEBUG] Page {page_num + 1}: Found {len(tables) if tables else 0} tables")

            if not tables:
                continue

            for table_num, table in enumerate(tables):
                if not table or len(table) < 2:
                    continue

                print(f"[DEBUG] Processing table {table_num + 1} with {len(table)} rows")

                # Indian Bank format: Value Date | Post Date | Remitter Branch | Description | Cheque No | DR | CR | Balance
                for row_num, row in enumerate(table[1:], start=1):  # Skip header
                    if not row or len(row) < 6:
                        continue

                    try:
                        # Clean all cells
                        value_date = self._clean_cell(row[0])
                        post_date = self._clean_cell(row[1])
                        branch = self._clean_cell(row[2])
                        description = self._clean_cell(row[3])
                        cheque_no = self._clean_cell(row[4])
                        debit = self._clean_cell(row[5]) if len(row) > 5 else ""
                        credit = self._clean_cell(row[6]) if len(row) > 6 else ""
                        balance = self._clean_cell(row[7]) if len(row) > 7 else ""

                        # Skip if it's a header row or balance brought forward
                        if not value_date or 'Value' in value_date or 'BALANCE B/F' in description:
                            continue

                        # Parse date
                        trans_date = self._parse_date(value_date)
                        if not trans_date:
                            print(f"[DEBUG] Could not parse date: '{value_date}'")
                            continue

                        # Determine amount and type
                        debit_amt = clean_amount(debit) if debit else 0
                        credit_amt = clean_amount(credit) if credit else 0

                        if debit_amt > 0:
                            amount = debit_amt
                            trans_type = "debit"
                        elif credit_amt > 0:
                            amount = credit_amt
                            trans_type = "credit"
                        else:
                            continue

                        # Extract person name
                        person_name = extract_person_name(description)

                        transaction = {
                            "date": trans_date.isoformat(),
                            "description": description,
                            "amount": amount,
                            "type": trans_type,
                            "balance": clean_amount(balance) if balance else None,
                            "person_name": person_name,
                            "raw_data": {
                                "bank": "INDIAN_BANK",
                                "branch": branch,
                                "cheque_no": cheque_no,
                            },
                        }

                        transactions.append(transaction)
                        print(f"[DEBUG] Added transaction: {trans_date.date()} - {description[:50]}... - {trans_type} {amount}")

                    except Exception as e:
                        print(f"[DEBUG] Error processing row {row_num}: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        continue

        return transactions

    def _parse_generic(self, pdf) -> List[Dict[str, Any]]:
        """Generic parser for unknown bank formats."""
        transactions = []

        for page_num, page in enumerate(pdf.pages):
            print(f"[DEBUG] Generic parser - Processing page {page_num + 1}")

            # Try table extraction first
            tables = page.extract_tables()
            print(f"[DEBUG] Found {len(tables) if tables else 0} tables on page {page_num + 1}")

            if tables:
                for table_num, table in enumerate(tables):
                    if not table:
                        continue

                    print(f"[DEBUG] Processing table {table_num + 1} with {len(table)} rows")

                    # Skip if table is too small
                    if len(table) < 2:
                        continue

                    # Print first few rows for debugging
                    for i, row in enumerate(table[:3]):
                        print(f"[DEBUG] Sample row {i}: {row}")

                    # Identify column structure from header
                    header_row = table[0] if table else []
                    col_indices = self._identify_columns(header_row)
                    print(f"[DEBUG] Identified columns: {col_indices}")

                    for row_num, row in enumerate(table[1:], start=1):  # Skip header
                        if not row or len(row) < 3:
                            print(f"[DEBUG] Skipping row {row_num}: too short ({len(row) if row else 0} columns)")
                            continue

                        try:
                            # Clean cell contents (remove newlines)
                            cleaned_row = [self._clean_cell(cell) for cell in row]
                            print(f"[DEBUG] Row {row_num} cleaned: {cleaned_row[:4]}...")  # Show first 4 columns

                            # Extract date (try both date columns if available)
                            date_str = None
                            if col_indices.get('value_date') is not None:
                                date_str = cleaned_row[col_indices['value_date']]
                                print(f"[DEBUG] Trying value_date at column {col_indices['value_date']}: '{date_str}'")
                            elif col_indices.get('post_date') is not None:
                                date_str = cleaned_row[col_indices['post_date']]
                                print(f"[DEBUG] Trying post_date at column {col_indices['post_date']}: '{date_str}'")
                            elif col_indices.get('date') is not None:
                                date_str = cleaned_row[col_indices['date']]
                                print(f"[DEBUG] Trying date at column {col_indices['date']}: '{date_str}'")
                            else:
                                # Try to find date in first few columns
                                print(f"[DEBUG] No date column found, searching first 3 columns")
                                for i, cell in enumerate(cleaned_row[:3]):
                                    print(f"[DEBUG] Checking column {i}: '{cell}'")
                                    if cell and self._parse_date(cell):
                                        date_str = cell
                                        print(f"[DEBUG] Found date in column {i}: '{date_str}'")
                                        break

                            if not date_str:
                                print(f"[DEBUG] Row {row_num}: No date string found, skipping")
                                continue

                            trans_date = self._parse_date(date_str)
                            if not trans_date:
                                print(f"[DEBUG] Row {row_num}: Could not parse date '{date_str}', skipping")
                                continue

                            print(f"[DEBUG] Row {row_num}: Parsed date: {trans_date.date()}")

                            # Extract description
                            description = ""
                            if col_indices.get('description') is not None:
                                description = cleaned_row[col_indices['description']]
                            else:
                                # Try to find description (usually the longest text column)
                                description_parts = []
                                for i, cell in enumerate(cleaned_row):
                                    if cell and not self._is_amount(cell) and not self._parse_date(cell):
                                        description_parts.append(cell)
                                description = " ".join(description_parts)

                            description = description.strip()
                            if not description:
                                continue

                            # Extract debit and credit amounts
                            debit_amt = 0
                            credit_amt = 0
                            balance_amt = None

                            if col_indices.get('debit') is not None and col_indices['debit'] < len(cleaned_row):
                                debit_str = cleaned_row[col_indices['debit']]
                                print(f"[DEBUG] Debit column {col_indices['debit']}: '{debit_str}'")
                                if debit_str:
                                    debit_amt = clean_amount(debit_str)
                                    print(f"[DEBUG] Parsed debit amount: {debit_amt}")

                            if col_indices.get('credit') is not None and col_indices['credit'] < len(cleaned_row):
                                credit_str = cleaned_row[col_indices['credit']]
                                print(f"[DEBUG] Credit column {col_indices['credit']}: '{credit_str}'")
                                if credit_str:
                                    credit_amt = clean_amount(credit_str)
                                    print(f"[DEBUG] Parsed credit amount: {credit_amt}")

                            if col_indices.get('balance') is not None and col_indices['balance'] < len(cleaned_row):
                                balance_str = cleaned_row[col_indices['balance']]
                                print(f"[DEBUG] Balance column {col_indices['balance']}: '{balance_str}'")
                                if balance_str:
                                    balance_amt = clean_amount(balance_str)
                                    print(f"[DEBUG] Parsed balance: {balance_amt}")

                            # Determine transaction type and amount
                            if debit_amt > 0:
                                amount = debit_amt
                                trans_type = "debit"
                                print(f"[DEBUG] Using debit: {amount}")
                            elif credit_amt > 0:
                                amount = credit_amt
                                trans_type = "credit"
                                print(f"[DEBUG] Using credit: {amount}")
                            else:
                                print(f"[DEBUG] No debit or credit found, searching for amounts...")
                                # No clear debit/credit columns, try to guess
                                amounts = []
                                for cell in cleaned_row[-4:]:
                                    if cell and self._is_amount(cell):
                                        amt = clean_amount(cell)
                                        if amt > 0:
                                            amounts.append(amt)

                                if len(amounts) == 0:
                                    continue

                                amount = amounts[0]
                                # Guess type based on description
                                desc_lower = description.lower()
                                if any(word in desc_lower for word in ["credit", "deposit", "salary", "refund", "transfer to"]):
                                    trans_type = "credit"
                                else:
                                    trans_type = "debit"

                            if amount == 0:
                                continue

                            person_name = extract_person_name(description)

                            transaction = {
                                "date": trans_date.isoformat(),
                                "description": description,
                                "amount": amount,
                                "type": trans_type,
                                "balance": balance_amt,
                                "person_name": person_name,
                                "raw_data": {
                                    "original_row": cleaned_row,
                                    "bank": "GENERIC",
                                },
                            }

                            transactions.append(transaction)
                            print(f"[DEBUG] Added transaction: {trans_date.date()} - {description[:50]}... - {trans_type} {amount}")

                        except Exception as e:
                            print(f"[DEBUG] Error processing row {row_num}: {str(e)}")
                            import traceback
                            traceback.print_exc()
                            continue
            else:
                # No tables found - try text-based parsing
                print(f"[DEBUG] No tables found, attempting text-based parsing")
                text = page.extract_text()
                if text:
                    transactions.extend(self._parse_text_based(text))

        return transactions

    def _clean_cell(self, cell) -> str:
        """Clean cell content by removing newlines and extra spaces."""
        if not cell:
            return ""
        # Replace newlines with empty string (no space) to avoid date parsing issues
        cleaned = str(cell).replace('\n', '').replace('\r', '')
        # Remove multiple spaces
        cleaned = re.sub(r'\s+', ' ', cleaned)
        return cleaned.strip()

    def _identify_columns(self, header_row: List[str]) -> Dict[str, int]:
        """Identify column indices from header row."""
        col_map = {}

        for i, cell in enumerate(header_row):
            if not cell:
                continue

            cell_lower = self._clean_cell(cell).lower()

            # Date columns
            if 'value' in cell_lower and 'date' in cell_lower:
                col_map['value_date'] = i
            elif 'post' in cell_lower and 'date' in cell_lower:
                col_map['post_date'] = i
            elif cell_lower in ['date', 'txn date', 'transaction date']:
                col_map['date'] = i

            # Description
            if 'description' in cell_lower or 'narration' in cell_lower or 'particulars' in cell_lower:
                col_map['description'] = i

            # Amounts
            if cell_lower in ['dr', 'debit', 'withdrawal', 'withdrawals']:
                col_map['debit'] = i
            elif cell_lower in ['cr', 'credit', 'deposit', 'deposits']:
                col_map['credit'] = i
            elif 'balance' in cell_lower:
                col_map['balance'] = i

            # Other fields
            if 'cheque' in cell_lower or 'chq' in cell_lower:
                col_map['cheque'] = i
            if 'branch' in cell_lower:
                col_map['branch'] = i

        return col_map

    def _parse_text_based(self, text: str) -> List[Dict[str, Any]]:
        """Parse transactions from raw text when table extraction fails."""
        transactions = []
        lines = text.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Look for patterns: date ... description ... amounts
            # Try to find date pattern
            date_match = None
            for pattern in [r'\b\d{2}[/-]\d{2}[/-]\d{4}\b', r'\b\d{2}\s+[A-Za-z]{3}\s+\d{4}\b']:
                date_match = re.search(pattern, line)
                if date_match:
                    break

            if not date_match:
                continue

            date_str = date_match.group()
            trans_date = self._parse_date(date_str)

            if not trans_date:
                continue

            # Extract amounts from the line
            amount_matches = re.findall(r'[\d,]+\.\d{2}', line)
            if not amount_matches:
                continue

            amounts = [clean_amount(amt) for amt in amount_matches if clean_amount(amt) > 0]

            if not amounts:
                continue

            # Get description (text between date and first amount)
            desc_start = date_match.end()
            first_amount_pos = line.find(amount_matches[0])
            description = line[desc_start:first_amount_pos].strip()

            if len(description) < 3:
                continue

            # Determine amount and type
            amount = amounts[0]
            trans_type = "debit"  # Default to debit

            if len(amounts) >= 2:
                # Heuristic: if there are two amounts, first is usually debit, second is credit
                # But we'll take the first non-zero one
                amount = amounts[0]

            transaction = {
                "date": trans_date.isoformat(),
                "description": description,
                "amount": amount,
                "type": trans_type,
                "balance": amounts[-1] if len(amounts) > 2 else None,
                "person_name": extract_person_name(description),
                "raw_data": {
                    "original_line": line,
                    "bank": "TEXT_BASED",
                },
            }

            transactions.append(transaction)
            print(f"[DEBUG] Text-based transaction: {trans_date.date()} - {description[:30]}... - {amount}")

        return transactions

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object."""
        if not date_str:
            return None

        date_str = str(date_str).strip()

        # Try multiple date formats
        formats = [
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%d-%m-%y",
            "%d/%m/%y",
            "%d %b %Y",
            "%d %B %Y",
            "%Y-%m-%d",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        return None

    def _is_amount(self, text: str) -> bool:
        """Check if text looks like an amount."""
        if not text:
            return False

        # Remove common symbols
        cleaned = re.sub(r'[₹,\s]', '', text)

        # Check if it's a number
        try:
            float(cleaned.replace('Cr', '').replace('Dr', ''))
            return True
        except ValueError:
            return False
