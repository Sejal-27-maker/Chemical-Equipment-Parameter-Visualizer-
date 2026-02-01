# Chemical Equipment Parameter Visualizer

A hybrid Web + Desktop application for visualizing and analyzing chemical equipment parameters from CSV files.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Django](https://img.shields.io/badge/Django-4.2+-green.svg)
![React](https://img.shields.io/badge/React-18+-61DAFB.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-41CD52.svg)

## Features

- **CSV Upload** - Upload CSV files containing chemical equipment data
- **Data Visualization** - Interactive charts using Chart.js (Web) and Matplotlib (Desktop)
- **Data Analysis** - Summary statistics, averages, and type distribution
- **History Management** - Store and access last 5 uploaded datasets
- **PDF Reports** - Generate downloadable PDF reports
- **Authentication** - Secure user authentication with token-based auth

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend (Web) | React.js + Chart.js |
| Frontend (Desktop) | PyQt5 + Matplotlib |
| Backend | Django + Django REST Framework |
| Data Handling | Pandas |
| Database | SQLite |

## Project Structure

```
chemical-equipment-visualizer/
├── backend/                 # Django Backend API
│   ├── config/             # Django settings
│   ├── core/               # Main app (models, views, serializers)
│   └── requirements.txt
├── frontend-web/           # React Web Application
│   ├── src/
│   │   ├── components/     # React components
│   │   └── services/       # API service
│   └── package.json
├── frontend-desktop/       # PyQt5 Desktop Application
│   ├── ui/                 # UI components
│   ├── services/           # API service
│   └── requirements.txt
├── sample_equipment_data.csv
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- pip (Python package manager)
- npm (Node package manager)

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

The backend will be available at `http://localhost:8000`

### 2. Web Frontend Setup

```bash
# Navigate to frontend-web directory
cd frontend-web

# Install dependencies
npm install

# Start development server
npm run dev
```

The web app will be available at `http://localhost:3000`

### 3. Desktop Frontend Setup

```bash
# Navigate to frontend-desktop directory
cd frontend-desktop

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Usage

### Web Application

1. Open `http://localhost:3000` in your browser
2. Register a new account or login
3. Upload a CSV file with equipment data
4. View data tables and interactive charts
5. Download PDF reports

### Desktop Application

1. Run `python main.py` from the frontend-desktop directory
2. Login or create an account
3. Upload CSV files using drag-and-drop or file browser
4. View data and Matplotlib visualizations
5. Download PDF reports

## CSV Format

The application expects CSV files with the following columns:

```csv
Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.5,3.2,45.0
Reactor-001,Reactor,75.0,5.5,120.0
Heat-Exchanger-001,Heat Exchanger,200.0,2.8,85.0
```

A sample file `sample_equipment_data.csv` is provided for testing.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register/` | POST | Register new user |
| `/api/auth/login/` | POST | Login and get token |
| `/api/auth/logout/` | POST | Logout |
| `/api/upload/` | POST | Upload CSV file |
| `/api/history/` | GET | Get last 5 sessions |
| `/api/session/<id>/` | GET | Get session details |
| `/api/summary/<id>/` | GET | Get summary stats |
| `/api/report/<id>/` | GET | Download PDF report |

## Screenshots

### Web Application
- Modern dark theme with glassmorphism effects
- Interactive Chart.js visualizations
- Drag-and-drop file upload

### Desktop Application
- Native PyQt5 interface with dark theme
- Matplotlib charts integrated
- Cross-platform support

## Security Features

This application includes comprehensive security measures:

### Authentication & Authorization
- **Token-based authentication** using Django REST Framework
- **Password requirements**: Minimum 8 characters with letters and numbers
- **Reserved username protection**: Blocks common admin-related usernames
- **Session isolation**: Users can only access their own data

### Rate Limiting & Brute Force Protection
- **Login rate limiting**: 5 attempts per minute per IP
- **Registration rate limiting**: 3 attempts per minute per IP
- **Account lockout**: 15-minute lockout after 5 failed login attempts
- **General API rate limiting**: 100 requests per minute

### Input Validation & Sanitization
- **XSS protection**: Script tags and malicious content detection in uploads
- **SQL injection prevention**: Pattern detection and input sanitization
- **Path traversal prevention**: Filename sanitization
- **File validation**: MIME type and content verification

### Security Headers
- Content Security Policy (CSP)
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- X-XSS-Protection
- Referrer-Policy
- Permissions-Policy

### Production Deployment

Before deploying to production, set these environment variables:

```bash
DJANGO_SECRET_KEY=your-secure-random-key
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com
```

See [SECURITY_AUDIT.md](SECURITY_AUDIT.md) for the full security audit report.

## Testing

```bash
# Run backend tests
cd backend
.\venv\Scripts\python manage.py test core --verbosity=2

# Run integration tests (requires running server)
.\venv\Scripts\python integration_tests.py
```

## License

MIT License
