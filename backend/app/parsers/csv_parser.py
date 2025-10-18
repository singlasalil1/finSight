import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from .bank_patterns import extract_person_name, extract_phone_number, clean_amount


class CSVParser:
    """Parse bank statement CSV files and extract transactions."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.transactions = []

    def parse(self) -> Dict[str, Any]:
        """Main parsing method."""
        try:
            # Try reading CSV with different encodings
            df = None
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            bank_name = "CSV_IMPORT"

            for encoding in encodings:
                try:
                    # First, try to detect if it's Indian Bank format by reading first few lines
                    with open(self.file_path, 'r', encoding=encoding) as f:
                        first_line = f.readline().strip()
                        if 'Indian Bank' in first_line or 'INDIAN BANK' in first_line:
                            bank_name = "INDIAN_BANK"
                            # Indian Bank CSV has 4 header rows before the actual data
                            df = pd.read_csv(self.file_path, encoding=encoding, skiprows=4)
                        else:
                            df = pd.read_csv(self.file_path, encoding=encoding)
                    break
                except (UnicodeDecodeError, pd.errors.ParserError):
                    continue

            if df is None:
                raise ValueError("Unable to read CSV file with supported encodings")

            print(f"[DEBUG] CSV columns: {df.columns.tolist()}")
            print(f"[DEBUG] First row: {df.iloc[0].tolist() if len(df) > 0 else 'No data'}")

            # Normalize column names (lowercase, strip spaces)
            df.columns = df.columns.str.lower().str.strip()

            # Detect column mappings
            column_mapping = self._detect_columns(df)
            print(f"[DEBUG] Column mapping: {column_mapping}")

            # Parse transactions
            self.transactions = self._parse_transactions(df, column_mapping)

            return {
                "bank_name": bank_name,
                "transactions": self.transactions,
                "total_count": len(self.transactions),
            }

        except Exception as e:
            print(f"[ERROR] CSV parsing error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Error parsing CSV: {str(e)}")

    def _detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detect which columns contain date, description, amount, etc."""
        columns = df.columns.tolist()
        mapping = {}

        # Date column keywords
        date_keywords = ['date', 'txn date', 'transaction date', 'value date', 'posting date']
        for col in columns:
            if any(keyword in col for keyword in date_keywords):
                mapping['date'] = col
                break

        # Description column keywords
        desc_keywords = ['description', 'narration', 'particulars', 'details', 'remarks', 'transaction details']
        for col in columns:
            if any(keyword in col for keyword in desc_keywords):
                mapping['description'] = col
                break

        # Amount columns
        debit_keywords = ['debit amount', 'withdrawal', 'withdraw', 'dr amount', 'paid']
        credit_keywords = ['credit amount', 'deposit', 'cr amount', 'received']
        amount_keywords = ['amount', 'transaction amount']

        for col in columns:
            # Check for specific amount columns first (more specific keywords)
            if any(keyword in col for keyword in debit_keywords):
                mapping['debit'] = col
            elif any(keyword in col for keyword in credit_keywords):
                mapping['credit'] = col
            elif any(keyword in col for keyword in amount_keywords) and 'amount' not in mapping:
                # Only match if not already matched by description
                if 'description' not in col and 'narration' not in col:
                    mapping['amount'] = col

        # Balance column
        balance_keywords = ['balance', 'closing balance', 'available balance']
        for col in columns:
            if any(keyword in col for keyword in balance_keywords):
                mapping['balance'] = col
                break

        return mapping

    def _parse_transactions(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """Parse transactions from DataFrame."""
        transactions = []

        if 'date' not in column_mapping or 'description' not in column_mapping:
            raise ValueError("Could not detect required columns (date, description) in CSV")

        for idx, row in df.iterrows():
            try:
                # Parse date
                date_str = str(row[column_mapping['date']])
                trans_date = self._parse_date(date_str)

                if not trans_date:
                    continue

                # Get description
                description = str(row[column_mapping['description']])

                # Determine amount and type
                amount = 0
                trans_type = None

                if 'debit' in column_mapping and 'credit' in column_mapping:
                    # Separate debit/credit columns
                    debit_val = row[column_mapping['debit']]
                    credit_val = row[column_mapping['credit']]

                    if pd.notna(debit_val) and str(debit_val).strip():
                        amount = self._clean_csv_amount(debit_val)
                        trans_type = "debit"
                    elif pd.notna(credit_val) and str(credit_val).strip():
                        amount = self._clean_csv_amount(credit_val)
                        trans_type = "credit"

                elif 'amount' in column_mapping:
                    # Single amount column (positive/negative)
                    amount_val = row[column_mapping['amount']]

                    if pd.notna(amount_val):
                        amount = self._clean_csv_amount(amount_val)

                        if amount < 0:
                            amount = abs(amount)
                            trans_type = "debit"
                        else:
                            trans_type = "credit"

                if amount == 0 or not trans_type:
                    continue

                # Get balance
                balance = None
                if 'balance' in column_mapping:
                    balance_val = row[column_mapping['balance']]
                    if pd.notna(balance_val):
                        balance = self._clean_csv_amount(balance_val)

                # Extract person name and phone number
                person_name = extract_person_name(description)
                phone_number = extract_phone_number(description)

                # Create transaction
                transaction = {
                    "date": trans_date.isoformat(),
                    "description": description.strip(),
                    "amount": amount,
                    "type": trans_type,
                    "balance": balance,
                    "person_name": person_name,
                    "phone_number": phone_number,
                    "raw_data": {
                        "row_index": idx,
                        "bank": "CSV_IMPORT",
                    },
                }

                transactions.append(transaction)

            except Exception as e:
                # Skip problematic rows
                continue

        return transactions

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object."""
        if not date_str or date_str == 'nan':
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
            "%m/%d/%Y",
            "%d.%m.%Y",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        # Try pandas date parser as last resort
        try:
            return pd.to_datetime(date_str, dayfirst=True)
        except:
            return None

    def _clean_csv_amount(self, amount_val) -> float:
        """Clean and convert amount value to float."""
        if pd.isna(amount_val):
            return 0.0

        # Convert to string and clean
        amount_str = str(amount_val).strip()

        # Remove currency symbols, commas
        amount_str = amount_str.replace('₹', '').replace(',', '').replace(' ', '')

        # Handle parentheses (negative numbers)
        if '(' in amount_str:
            amount_str = amount_str.replace('(', '-').replace(')', '')

        try:
            return abs(float(amount_str))
        except ValueError:
            return 0.0
