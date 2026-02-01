"""
API Service for communicating with Django backend.
"""
import requests
from typing import Optional, Dict, Any, BinaryIO


class APIService:
    """Service class for API communication."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api"):
        self.base_url = base_url
        self.token: Optional[str] = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication token."""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        return headers
    
    def set_token(self, token: str):
        """Set authentication token."""
        self.token = token
    
    def clear_token(self):
        """Clear authentication token."""
        self.token = None
    
    # ==================== Auth Endpoints ====================
    
    def register(self, username: str, email: str, password: str) -> Dict[str, Any]:
        """Register a new user."""
        response = requests.post(
            f"{self.base_url}/auth/register/",
            json={"username": username, "email": email, "password": password}
        )
        response.raise_for_status()
        return response.json()
    
    def login(self, username: str, password: str) -> Dict[str, Any]:
        """Login and get authentication token."""
        response = requests.post(
            f"{self.base_url}/auth/login/",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data.get("token")
        return data
    
    def logout(self):
        """Logout and clear token."""
        try:
            requests.post(
                f"{self.base_url}/auth/logout/",
                headers=self._get_headers()
            )
        except:
            pass
        self.clear_token()
    
    def get_current_user(self) -> Dict[str, Any]:
        """Get current authenticated user."""
        response = requests.get(
            f"{self.base_url}/auth/user/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    # ==================== Data Endpoints ====================
    
    def upload_csv(self, file_path: str) -> Dict[str, Any]:
        """Upload a CSV file."""
        headers = {}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        
        with open(file_path, 'rb') as f:
            files = {"file": f}
            response = requests.post(
                f"{self.base_url}/upload/",
                files=files,
                headers=headers
            )
        response.raise_for_status()
        return response.json()
    
    def get_history(self) -> list:
        """Get upload history."""
        response = requests.get(
            f"{self.base_url}/history/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_session_detail(self, session_id: int) -> Dict[str, Any]:
        """Get detailed data for a session."""
        response = requests.get(
            f"{self.base_url}/session/{session_id}/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_summary(self, session_id: int) -> Dict[str, Any]:
        """Get summary statistics for a session."""
        response = requests.get(
            f"{self.base_url}/summary/{session_id}/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_report(self, session_id: int) -> bytes:
        """Download PDF report."""
        headers = {}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        
        response = requests.get(
            f"{self.base_url}/report/{session_id}/",
            headers=headers
        )
        response.raise_for_status()
        return response.content
    
    def delete_session(self, session_id: int) -> Dict[str, Any]:
        """Delete an upload session."""
        response = requests.delete(
            f"{self.base_url}/session/{session_id}/delete/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()


# Global API instance
api = APIService()
