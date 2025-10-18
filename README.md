# FinSight - Personal Finance Analytics

A comprehensive web-based personal finance tool that allows you to upload bank statements (PDF/CSV) and automatically parse, visualize, and analyze your financial data.

## Features

- **File Upload & Parsing**
  - Support for PDF and CSV bank statements
  - Auto-detection of major Indian banks (ICICI, HDFC, SBI, Axis, Kotak)
  - Intelligent transaction extraction with date, description, amount, and type

- **Transaction Dashboard**
  - Timeline view of all transactions
  - Advanced filters (year, month, person, transaction type)
  - Search functionality
  - Summary cards showing total inflow, outflow, and net balance

- **Person-wise Analysis**
  - Automatic grouping by recipient/sender
  - Track money given vs received per person
  - Net balance calculation
  - Transaction history per person

- **Yearly Summary**
  - Year-wise and month-wise financial breakdown
  - Interactive charts (line, bar, pie)
  - Top recipients and spending categories
  - Monthly trends visualization

- **Category-based Tagging**
  - Automatic categorization using keywords
  - 14 predefined categories (Food, Transportation, Shopping, etc.)
  - Custom category management

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **pdfplumber** - PDF parsing
- **pandas** - Data processing

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **React Router** - Navigation
- **Axios** - API client

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+

### Database Setup

1. Install PostgreSQL and create a database:
```bash
# macOS (using Homebrew)
brew install postgresql@14
brew services start postgresql@14

# Create database
createdb finsight_db

# Create user
psql -d finsight_db
CREATE USER finsight_user WITH PASSWORD 'finsight_pass';
GRANT ALL PRIVILEGES ON DATABASE finsight_db TO finsight_user;
```

2. Update database credentials in `backend/app/config.py` if needed.

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

## Usage

1. **Upload Bank Statements**
   - Navigate to the Upload page
   - Select PDF or CSV bank statement files
   - The system will automatically parse and extract transactions

2. **View Dashboard**
   - See overall financial summary
   - Filter transactions by date, type, or search
   - View recent transactions

3. **Analyze People**
   - Navigate to People page
   - See all individuals/vendors you've transacted with
   - Click on any person to see detailed transaction history

4. **Yearly Analysis**
   - Navigate to Yearly View
   - Select a year to see comprehensive analysis
   - View interactive charts and trends
   - See top recipients and spending categories

## Supported Bank Formats

### PDF Statements
- ICICI Bank
- HDFC Bank
- State Bank of India (SBI)
- Axis Bank
- Kotak Mahindra Bank
- Generic format (auto-detection)

### CSV Statements
- Automatically detects column mappings
- Supports various date formats
- Handles both Indian and international formats

## Project Structure

```
finSight/
├── backend/
│   ├── app/
│   │   ├── models/          # Database models
│   │   ├── parsers/         # PDF/CSV parsers
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic
│   │   └── schemas/         # Pydantic schemas
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API client
│   │   └── utils/           # Utility functions
│   └── package.json
│
└── README.md
```

## API Endpoints

- **POST** `/api/uploads/` - Upload bank statement
- **GET** `/api/uploads/` - Get all uploads
- **GET** `/api/transactions/` - Get transactions with filters
- **GET** `/api/analytics/dashboard` - Get dashboard summary
- **GET** `/api/analytics/yearly/{year}` - Get yearly summary
- **GET** `/api/analytics/people` - Get people summary
- **GET** `/api/categories/` - Get all categories

Full API documentation available at: `http://localhost:8000/docs`

## Database Schema

- **uploads** - Tracks uploaded files
- **transactions** - Stores all parsed transactions
- **categories** - Transaction categories
- **people** - Person/vendor summaries

## Category Keywords

Transactions are automatically categorized based on keywords:
- Food & Dining: swiggy, zomato, restaurant, etc.
- Transportation: uber, ola, petrol, etc.
- Shopping: amazon, flipkart, myntra, etc.
- Bills & Utilities: electricity, internet, mobile, etc.
- And 10 more categories...

## Future Enhancements

- [ ] Export reports to PDF/CSV
- [ ] Budget tracking and alerts
- [ ] Multi-currency support
- [ ] Bank account balance tracking
- [ ] Recurring transaction detection
- [ ] Mobile app
- [ ] OCR for better PDF parsing
- [ ] Machine learning for better categorization

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Support

For issues or questions, please open an issue on GitHub.
