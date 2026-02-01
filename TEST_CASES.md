# Chemical Equipment Parameter Visualizer - Test Cases Documentation

## Test Summary

| Category | Test Cases | Status |
|----------|------------|--------|
| Authentication | 6 | PASSED |
| CSV Upload | 5 | PASSED |
| Data Retrieval | 5 | PASSED |
| History Management | 2 | PASSED |
| PDF Report | 2 | PASSED |
| Utility Functions | 3 | PASSED |
| **Total** | **23** | **100% PASSED** |

---

## Test Cases Detail

### 1. Authentication Tests (TC001-TC006)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC001 | Register new user | Register with valid username, email, password | 201 Created, returns token | PASS |
| TC002 | Register duplicate username | Register with existing username | 400 Bad Request | PASS |
| TC003 | Login valid credentials | Login with correct username/password | 200 OK, returns token | PASS |
| TC004 | Login invalid credentials | Login with wrong password | 401 Unauthorized | PASS |
| TC005 | Access protected route without auth | Access /api/auth/user/ without token | 401 Unauthorized | PASS |
| TC006 | Access protected route with token | Access /api/auth/user/ with valid token | 200 OK, returns user data | PASS |

### 2. CSV Upload Tests (TC007-TC011)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC007 | Upload valid CSV | Upload CSV with all required columns | 201 Created, correct record count | PASS |
| TC008 | Upload CSV missing columns | Upload CSV without Pressure, Temperature | 400 Bad Request with error | PASS |
| TC009 | Upload non-CSV file | Upload .txt file | 400 Bad Request | PASS |
| TC010 | Upload without file | POST request with no file | 400 Bad Request with error | PASS |
| TC011 | Upload CSV with invalid numbers | Upload CSV with "invalid", "abc" in numeric fields | 201 Created, invalid rows dropped | PASS |

### 3. Data Retrieval Tests (TC012-TC016)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC012 | Get history | GET /api/history/ | 200 OK, returns session list | PASS |
| TC013 | Get session detail | GET /api/session/{id}/ | 200 OK, returns full data with equipment | PASS |
| TC014 | Get non-existent session | GET /api/session/99999/ | 404 Not Found | PASS |
| TC015 | Get summary | GET /api/summary/{id}/ | 200 OK, returns statistics | PASS |
| TC016 | Access other user's session | Try to access another user's session | 404 Not Found (security) | PASS |

### 4. History Management Tests (TC017-TC018)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC017 | Max 5 sessions limit | Upload 6 files, check history | Only 5 sessions retained | PASS |
| TC018 | Delete session | DELETE /api/session/{id}/delete/ | 200 OK, session removed | PASS |

### 5. PDF Report Tests (TC019-TC020)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC019 | Generate PDF report | GET /api/report/{id}/ | 200 OK, returns PDF binary | PASS |
| TC020 | PDF for non-existent session | GET /api/report/99999/ | 404 Not Found | PASS |

### 6. Utility Function Tests (TC021-TC023)

| ID | Test Case | Description | Expected Result | Status |
|----|-----------|-------------|-----------------|--------|
| TC021 | Parse valid CSV | Parse CSV string with pandas | DataFrame with correct columns | PASS |
| TC022 | Calculate statistics | Compute averages and type distribution | Correct statistical values | PASS |
| TC023 | Alternate column names | Parse CSV with lowercase column names | Columns normalized correctly | PASS |

---

## Test Execution Command

```bash
cd backend
.\venv\Scripts\python manage.py test core --verbosity=2
```

## Test Coverage Areas

### Backend API Endpoints Tested:
- `/api/auth/register/` - POST
- `/api/auth/login/` - POST
- `/api/auth/logout/` - POST
- `/api/auth/user/` - GET
- `/api/upload/` - POST
- `/api/history/` - GET
- `/api/session/<id>/` - GET
- `/api/summary/<id>/` - GET
- `/api/report/<id>/` - GET
- `/api/session/<id>/delete/` - DELETE

### Security Tests:
- Token-based authentication required for protected routes
- Users cannot access other users' sessions
- Invalid credentials are rejected

### Data Validation Tests:
- Required CSV columns validation
- Non-numeric values handling
- File type validation (.csv only)

### Business Logic Tests:
- Maximum 5 sessions per user
- Statistics calculation accuracy
- PDF report generation

---

## Test Environment

- **Python**: 3.14
- **Django**: 6.0.1
- **Django REST Framework**: 3.16.1
- **Database**: SQLite (in-memory for tests)
- **Test Framework**: Django TestCase with REST Framework APIClient

---

## Running Tests

### All Tests
```bash
python manage.py test core
```

### Specific Test Class
```bash
python manage.py test core.tests.AuthenticationTestCase
```

### Single Test
```bash
python manage.py test core.tests.AuthenticationTestCase.test_TC001_register_new_user_success
```

### With Coverage (if installed)
```bash
pip install coverage
coverage run manage.py test core
coverage report
```
