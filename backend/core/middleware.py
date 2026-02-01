"""
Security middleware for rate limiting and security headers.
"""
import time
import logging
from collections import defaultdict
from django.http import JsonResponse
from django.conf import settings
from django.core.cache import cache

security_logger = logging.getLogger('security')


class SecurityHeadersMiddleware:
    """
    Middleware to add security headers to all responses.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Content Security Policy
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self';"
        
        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # XSS Protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy (formerly Feature-Policy)
        response['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        
        # Cache control for sensitive data
        if request.path.startswith('/api/'):
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
            response['Pragma'] = 'no-cache'
        
        return response


class RateLimitMiddleware:
    """
    Middleware for rate limiting requests to prevent abuse.
    Uses in-memory storage (should use Redis in production).
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        # In-memory rate limit tracking (use Redis in production)
        self.request_counts = defaultdict(list)
        self.blocked_ips = {}
    
    def get_client_ip(self, request):
        """Get the real client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        return ip
    
    def is_blocked(self, ip):
        """Check if IP is currently blocked."""
        if ip in self.blocked_ips:
            if time.time() < self.blocked_ips[ip]:
                return True
            else:
                del self.blocked_ips[ip]
        return False
    
    def block_ip(self, ip, duration=900):
        """Block an IP for specified duration (default 15 minutes)."""
        self.blocked_ips[ip] = time.time() + duration
        security_logger.warning(f"IP blocked: {ip} for {duration} seconds")
    
    def clean_old_requests(self, ip, window):
        """Remove requests older than the window."""
        current_time = time.time()
        self.request_counts[ip] = [
            req_time for req_time in self.request_counts[ip]
            if current_time - req_time < window
        ]
    
    def __call__(self, request):
        # Skip rate limiting during tests
        if getattr(settings, 'TESTING', False):
            return self.get_response(request)
        
        client_ip = self.get_client_ip(request)
        path = request.path
        
        # Check if IP is blocked
        if self.is_blocked(client_ip):
            security_logger.warning(f"Blocked IP attempted access: {client_ip} -> {path}")
            return JsonResponse({
                'error': 'Too many requests. Please try again later.',
                'retry_after': int(self.blocked_ips.get(client_ip, 0) - time.time())
            }, status=429)
        
        # Apply stricter limits for authentication endpoints
        if path in ['/api/auth/login/', '/api/auth/register/']:
            window = 60  # 1 minute window
            max_requests = 5 if path == '/api/auth/login/' else 3
            
            self.clean_old_requests(f"{client_ip}:{path}", window)
            
            if len(self.request_counts[f"{client_ip}:{path}"]) >= max_requests:
                self.block_ip(client_ip, 300)  # Block for 5 minutes
                security_logger.warning(f"Rate limit exceeded: {client_ip} on {path}")
                return JsonResponse({
                    'error': 'Too many attempts. Please try again later.',
                    'retry_after': 300
                }, status=429)
            
            self.request_counts[f"{client_ip}:{path}"].append(time.time())
        
        # General rate limiting for all requests
        window = 60  # 1 minute
        max_requests = 100  # 100 requests per minute
        
        self.clean_old_requests(client_ip, window)
        
        if len(self.request_counts[client_ip]) >= max_requests:
            security_logger.warning(f"General rate limit exceeded: {client_ip}")
            return JsonResponse({
                'error': 'Too many requests. Please slow down.',
                'retry_after': 60
            }, status=429)
        
        self.request_counts[client_ip].append(time.time())
        
        response = self.get_response(request)
        return response


class LoginAttemptTracker:
    """
    Track failed login attempts to prevent brute force attacks.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.failed_attempts = defaultdict(list)
            cls._instance.locked_accounts = {}
        return cls._instance
    
    def record_failed_attempt(self, username, ip):
        """Record a failed login attempt."""
        key = f"{username}:{ip}"
        current_time = time.time()
        
        # Clean old attempts
        window = getattr(settings, 'RATE_LIMIT_LOGIN_WINDOW', 300)
        self.failed_attempts[key] = [
            t for t in self.failed_attempts[key]
            if current_time - t < window
        ]
        
        self.failed_attempts[key].append(current_time)
        
        security_logger.info(f"Failed login attempt: user={username}, ip={ip}, attempts={len(self.failed_attempts[key])}")
        
        # Check if account should be locked
        max_attempts = getattr(settings, 'RATE_LIMIT_LOGIN_ATTEMPTS', 5)
        if len(self.failed_attempts[key]) >= max_attempts:
            lockout_duration = getattr(settings, 'RATE_LIMIT_LOCKOUT_DURATION', 900)
            self.locked_accounts[key] = current_time + lockout_duration
            security_logger.warning(f"Account locked: user={username}, ip={ip}")
            return True
        
        return False
    
    def is_locked(self, username, ip):
        """Check if account is locked."""
        key = f"{username}:{ip}"
        if key in self.locked_accounts:
            if time.time() < self.locked_accounts[key]:
                return True
            else:
                del self.locked_accounts[key]
                self.failed_attempts[key] = []
        return False
    
    def clear_attempts(self, username, ip):
        """Clear failed attempts after successful login."""
        key = f"{username}:{ip}"
        self.failed_attempts[key] = []
        if key in self.locked_accounts:
            del self.locked_accounts[key]
        security_logger.info(f"Login successful, attempts cleared: user={username}")


# Global tracker instance
login_tracker = LoginAttemptTracker()
