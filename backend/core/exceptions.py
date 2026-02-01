"""
Custom exception handler for secure error responses.
Prevents information leakage through error messages.
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

security_logger = logging.getLogger('security')


def custom_exception_handler(exc, context):
    """
    Custom exception handler that hides internal error details
    from API responses in production.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    # Get request info for logging
    request = context.get('request')
    view = context.get('view')
    
    if response is not None:
        # Log the exception with full details
        security_logger.warning(
            f"API Exception: {exc.__class__.__name__} - {str(exc)} | "
            f"View: {view.__class__.__name__ if view else 'Unknown'} | "
            f"Path: {request.path if request else 'Unknown'} | "
            f"Method: {request.method if request else 'Unknown'}"
        )
        
        # Sanitize error response
        if response.status_code >= 500:
            # Don't expose internal server errors
            response.data = {
                'error': 'An internal error occurred. Please try again later.',
                'code': 'INTERNAL_ERROR'
            }
        elif response.status_code == 401:
            # Generic authentication error
            response.data = {
                'error': 'Authentication required.',
                'code': 'AUTH_REQUIRED'
            }
        elif response.status_code == 403:
            # Generic permission error
            response.data = {
                'error': 'Permission denied.',
                'code': 'PERMISSION_DENIED'
            }
        elif response.status_code == 404:
            response.data = {
                'error': 'Resource not found.',
                'code': 'NOT_FOUND'
            }
    else:
        # Unhandled exceptions - log and return generic error
        security_logger.error(
            f"Unhandled Exception: {exc.__class__.__name__} - {str(exc)} | "
            f"View: {view.__class__.__name__ if view else 'Unknown'} | "
            f"Path: {request.path if request else 'Unknown'}",
            exc_info=True
        )
        
        response = Response(
            {'error': 'An unexpected error occurred.', 'code': 'UNEXPECTED_ERROR'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return response


class SecurityException(Exception):
    """Base class for security-related exceptions."""
    pass


class RateLimitExceeded(SecurityException):
    """Raised when rate limit is exceeded."""
    pass


class SuspiciousActivityDetected(SecurityException):
    """Raised when suspicious activity is detected."""
    pass


class FileValidationError(SecurityException):
    """Raised when file validation fails."""
    pass
