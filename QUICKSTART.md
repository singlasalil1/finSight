# FinSight - Quick Start Guide

Get FinSight up and running in 5 minutes!

## Step 1: Database Setup

```bash
# Install PostgreSQL (macOS)
brew install postgresql@14
brew services start postgresql@14

# Create database
createdb finsight_db

# Create user (run psql)
psql -d finsight_db
```

In the psql console:
```sql
CREATE USER finsight_user WITH PASSWORD 'finsight_pass';
GRANT ALL PRIVILEGES ON DATABASE finsight_db TO finsight_user;
\q
```

## Step 2: Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py

# Run backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will run at: `http://localhost:8000`

## Step 3: Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will run at: `http://localhost:5173`

## Step 4: Test the Application

1. Open browser to `http://localhost:5173`
2. Navigate to Upload page
3. Upload a bank statement (PDF or CSV)
4. View your transactions on the Dashboard

## Troubleshooting

### Database Connection Error
- Check PostgreSQL is running: `brew services list`
- Verify database exists: `psql -l | grep finsight`
- Check credentials in `backend/app/config.py`

### Backend Import Errors
- Ensure virtual environment is activated
- Run: `pip install -r requirements.txt` again

### Frontend Build Errors
- Delete `node_modules` and run `npm install` again
- Clear npm cache: `npm cache clean --force`

### Port Already in Use
- Backend: Change port in uvicorn command
- Frontend: Port will auto-increment if 5173 is busy

## Default Credentials

No authentication required for local development.

## Next Steps

1. Upload your first bank statement
2. Explore the Dashboard
3. Check Person-wise analysis
4. View Yearly trends and charts

For detailed documentation, see README.md
