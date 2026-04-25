# Commission System Setup

This project includes a commission submission form with a Python Flask backend and admin dashboard.

## Components

1. **Frontend** - Commission form in `index.html`
2. **Backend** - Flask API in `app.py`
3. **Admin Dashboard** - View and manage commissions at `/admin`
4. **Database** - SQLite database for storing submissions

## Setup Instructions

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Backend Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### 3. Access the Application

- **Frontend**: Open `index.html` in your browser
- **Admin Dashboard**: Navigate to `http://localhost:5000/admin`

## Features

### Commission Form
- Name input
- Email address
- Service selection (Headshot/Bust)
- Automatic GCash code generation
- Success/Error messaging

### Admin Dashboard
- View all commission submissions
- Update commission status (pending/completed/cancelled)
- Delete submissions
- Auto-refresh every 5 seconds
- Copy GCash codes for payments

### Database
- SQLite database (`commissions.db`)
- Automatic schema creation on first run
- Stores: name, email, service, GCash code, status, timestamp

## API Endpoints

- `POST /api/commission` - Submit a new commission
- `GET /admin/commissions` - Get all commissions (admin)
- `PUT /admin/commission/<id>` - Update commission status (admin)
- `DELETE /admin/commission/<id>` - Delete commission (admin)
- `GET /health` - Health check

## GCash Code Generation

Each commission automatically receives a unique GCash code in the format: `GC-XXXXXXXX`

The code is:
1. Displayed to the customer after submission
2. Stored in the database for admin reference
3. Used for payment tracking

## Notes

- Make sure both the frontend (`index.html`) and backend (`app.py`) are running for the form to work
- CORS is enabled for frontend-backend communication
- The database is created automatically on first run
- All timestamps are stored in UTC
