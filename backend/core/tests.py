"""
Test Suite for Chemical Equipment Parameter Visualizer Backend API.
Updated to work with security middleware.
"""
import os
import sys
import json
import tempfile
from io import StringIO

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.test import TestCase, Client, override_settings
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from core.models import UploadSession, EquipmentData
from core.utils import parse_csv, calculate_statistics
import pandas as pd


# Override settings to disable throttling during tests
TEST_SETTINGS = {
    'TESTING': True,  # Bypass rate limiting middleware
    'REST_FRAMEWORK': {
        'DEFAULT_AUTHENTICATION_CLASSES': [
            'rest_framework.authentication.TokenAuthentication',
        ],
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.IsAuthenticated',
        ],
        # Disable throttling for tests
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
}


@override_settings(**TEST_SETTINGS)
class AuthenticationTestCase(TestCase):
    """Test cases for authentication endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
        self.logout_url = '/api/auth/logout/'
        self.user_url = '/api/auth/user/'
        # Clear any rate limit state
        from core.middleware import login_tracker
        login_tracker.failed_attempts.clear()
        login_tracker.locked_accounts.clear()
    
    def test_TC001_register_new_user_success(self):
        """TC001: Register a new user with valid credentials."""
        data = {
            'username': 'testuser1',
            'email': 'test1@example.com',
            'password': 'testpassword123'
        }
        response = self.client.post(self.register_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['username'], 'testuser1')
    
    def test_TC002_register_duplicate_username(self):
        """TC002: Attempt to register with existing username."""
        User.objects.create_user('existinguser', 'existing@example.com', 'password123')
        
        data = {
            'username': 'existinguser',
            'email': 'new@example.com',
            'password': 'testpassword123'
        }
        response = self.client.post(self.register_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_TC003_login_valid_credentials(self):
        """TC003: Login with valid credentials."""
        User.objects.create_user('loginuser', 'login@example.com', 'password123')
        
        data = {'username': 'loginuser', 'password': 'password123'}
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
    
    def test_TC004_login_invalid_credentials(self):
        """TC004: Login with invalid credentials."""
        User.objects.create_user('validuser', 'valid@example.com', 'correctpassword')
        
        data = {'username': 'validuser', 'password': 'wrongpassword'}
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_TC005_access_protected_route_without_auth(self):
        """TC005: Access protected route without authentication."""
        response = self.client.get(self.user_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_TC006_access_protected_route_with_token(self):
        """TC006: Access protected route with valid token."""
        user = User.objects.create_user('authuser', 'auth@example.com', 'password123')
        token = Token.objects.create(user=user)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.get(self.user_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'authuser')


@override_settings(**TEST_SETTINGS)
class CSVUploadTestCase(TestCase):
    """Test cases for CSV upload functionality."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('csvuser', 'csv@example.com', 'password123')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        self.upload_url = '/api/upload/'
    
    def create_csv_file(self, content):
        """Helper to create a temporary CSV file."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name
    
    def test_TC007_upload_valid_csv(self):
        """TC007: Upload a valid CSV file."""
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.5,3.2,45.0
Reactor-001,Reactor,75.0,5.5,120.0
Heat-Exchanger-001,Heat Exchanger,200.0,2.8,85.0"""
        
        csv_path = self.create_csv_file(csv_content)
        
        with open(csv_path, 'rb') as f:
            response = self.client.post(self.upload_url, {'file': f}, format='multipart')
        
        os.unlink(csv_path)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['session']['total_count'], 3)
    
    def test_TC008_upload_csv_missing_columns(self):
        """TC008: Upload CSV with missing required columns."""
        csv_content = """Equipment Name,Type,Flowrate
Pump-001,Pump,150.5"""
        
        csv_path = self.create_csv_file(csv_content)
        
        with open(csv_path, 'rb') as f:
            response = self.client.post(self.upload_url, {'file': f}, format='multipart')
        
        os.unlink(csv_path)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_TC009_upload_non_csv_file(self):
        """TC009: Attempt to upload a non-CSV file."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
        temp_file.write("This is not a CSV file")
        temp_file.close()
        
        with open(temp_file.name, 'rb') as f:
            response = self.client.post(self.upload_url, {'file': f}, format='multipart')
        
        os.unlink(temp_file.name)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_TC010_upload_without_file(self):
        """TC010: Upload request without file."""
        response = self.client.post(self.upload_url, {}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_TC011_upload_csv_with_invalid_numbers(self):
        """TC011: Upload CSV with non-numeric values in numeric columns."""
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,invalid,3.2,45.0
Reactor-001,Reactor,75.0,abc,120.0"""
        
        csv_path = self.create_csv_file(csv_content)
        
        with open(csv_path, 'rb') as f:
            response = self.client.post(self.upload_url, {'file': f}, format='multipart')
        
        os.unlink(csv_path)
        
        # Should succeed but with fewer records (invalid rows dropped)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['session']['total_count'], 0)


@override_settings(**TEST_SETTINGS)
class DataRetrievalTestCase(TestCase):
    """Test cases for data retrieval endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('datauser', 'data@example.com', 'password123')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        
        # Create test session
        self.session = UploadSession.objects.create(
            user=self.user,
            filename='test.csv',
            total_count=3,
            avg_flowrate=141.83,
            avg_pressure=3.83,
            avg_temperature=83.33,
            type_distribution={'Pump': 1, 'Reactor': 1, 'Heat Exchanger': 1}
        )
        
        # Create test equipment
        EquipmentData.objects.create(session=self.session, equipment_name='Pump-001',
            equipment_type='Pump', flowrate=150.5, pressure=3.2, temperature=45.0)
        EquipmentData.objects.create(session=self.session, equipment_name='Reactor-001',
            equipment_type='Reactor', flowrate=75.0, pressure=5.5, temperature=120.0)
        EquipmentData.objects.create(session=self.session, equipment_name='HX-001',
            equipment_type='Heat Exchanger', flowrate=200.0, pressure=2.8, temperature=85.0)
    
    def test_TC012_get_history(self):
        """TC012: Get upload history."""
        response = self.client.get('/api/history/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['filename'], 'test.csv')
    
    def test_TC013_get_session_detail(self):
        """TC013: Get session detail with equipment data."""
        response = self.client.get(f'/api/session/{self.session.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_count'], 3)
        self.assertEqual(len(response.data['equipment_data']), 3)
    
    def test_TC014_get_session_not_found(self):
        """TC014: Get non-existent session."""
        response = self.client.get('/api/session/99999/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_TC015_get_summary(self):
        """TC015: Get summary statistics."""
        response = self.client.get(f'/api/summary/{self.session.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_count'], 3)
        self.assertIn('type_distribution', response.data)
        self.assertIn('type_statistics', response.data)
    
    def test_TC016_access_other_user_session(self):
        """TC016: Attempt to access another user's session."""
        # Create another user
        other_user = User.objects.create_user('otheruser', 'other@example.com', 'password123')
        other_session = UploadSession.objects.create(
            user=other_user, filename='other.csv', total_count=1,
            avg_flowrate=100, avg_pressure=1, avg_temperature=50,
            type_distribution={'Pump': 1}
        )
        
        # Try to access other user's session
        response = self.client.get(f'/api/session/{other_session.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


@override_settings(**TEST_SETTINGS)
class HistoryManagementTestCase(TestCase):
    """Test cases for history management (max 5 sessions)."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('histuser', 'hist@example.com', 'password123')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
    
    def create_csv_file(self, content):
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name
    
    def test_TC017_max_five_sessions(self):
        """TC017: Verify only last 5 sessions are kept."""
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.5,3.2,45.0"""
        
        # Upload 6 files
        for i in range(6):
            csv_path = self.create_csv_file(csv_content)
            with open(csv_path, 'rb') as f:
                self.client.post('/api/upload/', {'file': f}, format='multipart')
            os.unlink(csv_path)
        
        # Check history
        response = self.client.get('/api/history/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 5)
    
    def test_TC018_delete_session(self):
        """TC018: Delete a session."""
        session = UploadSession.objects.create(
            user=self.user, filename='delete_test.csv', total_count=1,
            avg_flowrate=100, avg_pressure=1, avg_temperature=50,
            type_distribution={'Pump': 1}
        )
        
        response = self.client.delete(f'/api/session/{session.id}/delete/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(UploadSession.objects.filter(id=session.id).exists())


@override_settings(**TEST_SETTINGS)
class PDFReportTestCase(TestCase):
    """Test cases for PDF report generation."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('pdfuser', 'pdf@example.com', 'password123')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        
        self.session = UploadSession.objects.create(
            user=self.user, filename='pdf_test.csv', total_count=2,
            avg_flowrate=112.75, avg_pressure=4.35, avg_temperature=82.5,
            type_distribution={'Pump': 1, 'Reactor': 1}
        )
        EquipmentData.objects.create(session=self.session, equipment_name='Pump-001',
            equipment_type='Pump', flowrate=150.5, pressure=3.2, temperature=45.0)
        EquipmentData.objects.create(session=self.session, equipment_name='Reactor-001',
            equipment_type='Reactor', flowrate=75.0, pressure=5.5, temperature=120.0)
    
    def test_TC019_generate_pdf_report(self):
        """TC019: Generate PDF report."""
        response = self.client.get(f'/api/report/{self.session.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(len(response.content) > 0)
    
    def test_TC020_pdf_report_not_found(self):
        """TC020: Request PDF for non-existent session."""
        response = self.client.get('/api/report/99999/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class UtilityFunctionTestCase(TestCase):
    """Test cases for utility functions."""
    
    def test_TC021_parse_csv_valid(self):
        """TC021: Parse valid CSV content."""
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.5,3.2,45.0
Reactor-001,Reactor,75.0,5.5,120.0"""
        
        df = parse_csv(StringIO(csv_content))
        
        self.assertEqual(len(df), 2)
        self.assertIn('equipment_name', df.columns)
        self.assertIn('flowrate', df.columns)
    
    def test_TC022_calculate_statistics(self):
        """TC022: Calculate statistics from DataFrame."""
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-001,Pump,150.0,3.0,45.0
Pump-002,Pump,160.0,4.0,50.0
Reactor-001,Reactor,75.0,5.5,120.0"""
        
        df = parse_csv(StringIO(csv_content))
        stats = calculate_statistics(df)
        
        self.assertEqual(stats['total_count'], 3)
        self.assertAlmostEqual(stats['avg_flowrate'], 128.33, places=1)
        self.assertEqual(stats['type_distribution']['Pump'], 2)
        self.assertEqual(stats['type_distribution']['Reactor'], 1)
    
    def test_TC023_parse_csv_alternate_column_names(self):
        """TC023: Parse CSV with alternate column names."""
        csv_content = """equipment name,type,flowrate,pressure,temperature
Pump-001,Pump,150.5,3.2,45.0"""
        
        df = parse_csv(StringIO(csv_content))
        
        self.assertEqual(len(df), 1)


# New Security-Specific Test Cases
@override_settings(**TEST_SETTINGS)
class SecurityTestCase(TestCase):
    """Test cases for security features."""
    
    def setUp(self):
        self.client = APIClient()
        # Clear any rate limit state
        from core.middleware import login_tracker, RateLimitMiddleware
        login_tracker.failed_attempts.clear()
        login_tracker.locked_accounts.clear()
    
    def test_TC024_password_too_short(self):
        """TC024: Reject password that is too short."""
        data = {
            'username': 'shortpwduser',
            'email': 'shortpwd@example.com',
            'password': 'short1'  # Less than 8 chars
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_TC025_password_no_number(self):
        """TC025: Reject password without numbers."""
        data = {
            'username': 'nonumberuser',
            'email': 'nonumber@example.com',
            'password': 'passwordonly'  # No numbers
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_TC026_reserved_username(self):
        """TC026: Reject reserved username."""
        data = {
            'username': 'admin',
            'email': 'admin@example.com',
            'password': 'testpassword123'
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_TC027_invalid_session_id_string(self):
        """TC027: Non-integer session ID returns 404 (URL doesn't match)."""
        user = User.objects.create_user('secuser27', 'sec27@example.com', 'password123')
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        
        # String ID won't match the int:session_id pattern - returns 404
        response = self.client.get('/api/session/abc/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_TC028_xss_in_equipment_name(self):
        """TC028: XSS content in CSV is detected and rejected."""
        user = User.objects.create_user('xssuser28', 'xss28@example.com', 'password123')
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        
        csv_content = """Equipment Name,Type,Flowrate,Pressure,Temperature
<script>alert('xss')</script>,Pump,150.5,3.2,45.0"""
        
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(csv_content)
        temp_file.close()
        
        with open(temp_file.name, 'rb') as f:
            response = self.client.post('/api/upload/', {'file': f}, format='multipart')
        
        os.unlink(temp_file.name)
        
        # Should be rejected due to suspicious content
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


@override_settings(**TEST_SETTINGS)
class ValidatorTestCase(TestCase):
    """Test cases for validator functions."""
    
    def test_TC029_sanitize_filename_path_traversal(self):
        """TC029: Prevent path traversal in filename."""
        from core.validators import sanitize_filename
        
        dangerous_name = "../../../etc/passwd"
        safe_name = sanitize_filename(dangerous_name)
        
        self.assertEqual(safe_name, "passwd")
        self.assertNotIn("..", safe_name)
        self.assertNotIn("/", safe_name)
    
    def test_TC030_sanitize_string_html(self):
        """TC030: HTML tags are removed from strings."""
        from core.validators import sanitize_string
        
        html_input = "<b>Bold</b> <script>alert('xss')</script>"
        sanitized = sanitize_string(html_input)
        
        self.assertNotIn("<script>", sanitized)
        self.assertNotIn("<b>", sanitized)

