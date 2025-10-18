import os
from datetime import datetime
from sqlalchemy.orm import Session
from typing import Dict, Any
from ..parsers import PDFParser, CSVParser
from ..parsers.bank_patterns import categorize_transaction, extract_phone_number
from ..models import Upload, Transaction, Category
from ..models.upload import UploadStatus
from ..models.transaction import TransactionType


class ParserService:
    """Service for parsing uploaded files and storing transactions."""

    def __init__(self, db: Session):
        self.db = db

    async def process_file(self, file_path: str, filename: str, file_type: str) -> Upload:
        """Process uploaded file and extract transactions."""

        # Create upload record
        upload = Upload(
            filename=filename,
            file_type=file_type,
            status=UploadStatus.PROCESSING,
        )
        self.db.add(upload)
        self.db.commit()
        self.db.refresh(upload)

        try:
            # Parse file based on type
            print(f"[DEBUG] Processing {file_type} file: {filename}")
            if file_type == "pdf":
                parser = PDFParser(file_path)
            else:  # csv
                parser = CSVParser(file_path)

            parse_result = parser.parse()
            print(f"[DEBUG] Parse result: {parse_result.get('total_count', 0)} transactions from {parse_result.get('bank_name', 'UNKNOWN')}")

            # Update upload with bank name
            upload.bank_name = parse_result.get("bank_name", "UNKNOWN")

            # Get or create categories
            category_map = self._get_or_create_categories()

            # Store transactions
            transaction_count = 0
            for trans_data in parse_result.get("transactions", []):
                try:
                    description = trans_data.get("description", "")

                    # Determine category
                    category_name = categorize_transaction(description)
                    category_id = category_map.get(category_name)

                    # Extract phone number
                    phone_number = extract_phone_number(description)

                    # Create transaction record
                    transaction = Transaction(
                        upload_id=upload.id,
                        date=datetime.fromisoformat(trans_data["date"]).date(),
                        description=description,
                        amount=trans_data["amount"],
                        type=TransactionType(trans_data["type"]),
                        balance=trans_data.get("balance"),
                        category_id=category_id,
                        person_name=trans_data.get("person_name"),
                        phone_number=phone_number,
                        raw_data=trans_data.get("raw_data"),
                    )
                    self.db.add(transaction)
                    transaction_count += 1
                except Exception as trans_error:
                    print(f"[ERROR] Failed to create transaction: {str(trans_error)}")
                    print(f"[ERROR] Transaction data: {trans_data}")
                    continue

            # Update upload status
            upload.status = UploadStatus.COMPLETED
            upload.total_transactions = transaction_count
            self.db.commit()

            print(f"[DEBUG] Successfully stored {transaction_count} transactions")

            # Update person summaries
            from .person_service import PersonService
            person_service = PersonService(self.db)
            person_service.update_all_summaries()

            return upload

        except Exception as e:
            # Mark upload as failed
            print(f"[ERROR] File processing failed: {str(e)}")
            import traceback
            traceback.print_exc()
            upload.status = UploadStatus.FAILED
            upload.error_message = str(e)
            self.db.commit()
            raise e

        finally:
            # Clean up uploaded file
            if os.path.exists(file_path):
                os.remove(file_path)

    def _get_or_create_categories(self) -> Dict[str, int]:
        """Get or create default categories."""
        from ..parsers.bank_patterns import CATEGORY_KEYWORDS

        category_map = {}

        for category_name, keywords in CATEGORY_KEYWORDS.items():
            category = self.db.query(Category).filter(Category.name == category_name).first()

            if not category:
                category = Category(
                    name=category_name,
                    keywords=keywords,
                    color=self._get_category_color(category_name),
                )
                self.db.add(category)
                self.db.commit()
                self.db.refresh(category)

            category_map[category_name] = category.id

        return category_map

    def _get_category_color(self, category_name: str) -> str:
        """Get color for category."""
        colors = {
            "Food & Dining": "#EF4444",
            "Transportation": "#F59E0B",
            "Shopping": "#8B5CF6",
            "Bills & Utilities": "#3B82F6",
            "Entertainment": "#EC4899",
            "Healthcare": "#10B981",
            "Education": "#6366F1",
            "Travel": "#14B8A6",
            "Investment": "#059669",
            "Rent": "#DC2626",
            "Salary": "#16A34A",
            "Loan/EMI": "#DC2626",
            "ATM Withdrawal": "#6B7280",
            "Miscellaneous": "#9CA3AF",
        }
        return colors.get(category_name, "#3B82F6")
