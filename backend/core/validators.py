"""
Security validators for input sanitization and file validation.
"""
import re
import logging
from django.conf import settings
from .exceptions import FileValidationError, SuspiciousActivityDetected

# Optional: python-magic for MIME type detection
try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False

security_logger = logging.getLogger('security')


# =============================================================================
# INPUT SANITIZATION
# =============================================================================

def sanitize_string(value, max_length=255, allow_html=False):
    """
    Sanitize string input to prevent XSS and injection attacks.
    """
    if not isinstance(value, str):
        return str(value) if value is not None else ''
    
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # Truncate to max length
    value = value[:max_length]
    
    # Strip dangerous characters if not allowing HTML
    if not allow_html:
        # Remove HTML tags
        value = re.sub(r'<[^>]*>', '', value)
        # Encode HTML entities
        value = value.replace('&', '&amp;')
        value = value.replace('<', '&lt;')
        value = value.replace('>', '&gt;')
        value = value.replace('"', '&quot;')
        value = value.replace("'", '&#x27;')
    
    # Remove potential SQL injection patterns
    sql_patterns = [
        r'(\s|^)(DROP|DELETE|UPDATE|INSERT|ALTER|CREATE|TRUNCATE)(\s|$)',
        r'--',
        r';.*$',
        r"'.*OR.*'",
        r"'.*AND.*'",
    ]
    for pattern in sql_patterns:
        if re.search(pattern, value, re.IGNORECASE):
            security_logger.warning(f"Potential SQL injection detected: {value[:50]}...")
            value = re.sub(pattern, '', value, flags=re.IGNORECASE)
    
    return value.strip()


def sanitize_filename(filename):
    """
    Sanitize filename to prevent path traversal attacks.
    """
    if not filename:
        return 'unnamed_file'
    
    # Remove path components
    filename = filename.replace('\\', '/').split('/')[-1]
    
    # Remove dangerous characters
    filename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', filename)
    
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    
    # Limit length
    if len(filename) > 100:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:95] + ('.' + ext if ext else '')
    
    return filename or 'unnamed_file'


def sanitize_equipment_name(name):
    """Sanitize equipment names with specific validation."""
    name = sanitize_string(name, max_length=100)
    # Allow alphanumeric, spaces, hyphens, underscores
    name = re.sub(r'[^a-zA-Z0-9\s\-_\.]', '', name)
    return name


def sanitize_equipment_type(eq_type):
    """Sanitize equipment type with specific validation."""
    eq_type = sanitize_string(eq_type, max_length=50)
    # Allow alphanumeric and spaces only
    eq_type = re.sub(r'[^a-zA-Z0-9\s]', '', eq_type)
    return eq_type


# =============================================================================
# FILE VALIDATION
# =============================================================================

def validate_csv_file(file):
    """
    Comprehensive CSV file validation.
    Returns (is_valid, error_message).
    """
    errors = []
    
    # Check file size
    max_size = getattr(settings, 'MAX_UPLOAD_SIZE', 10 * 1024 * 1024)
    if file.size > max_size:
        errors.append(f"File size exceeds maximum allowed ({max_size // (1024*1024)}MB)")
    
    # Check file extension
    filename = sanitize_filename(file.name)
    if not filename.lower().endswith('.csv'):
        errors.append("Only CSV files are allowed")
    
    # Check MIME type using python-magic if available
    try:
        file_content = file.read(2048)
        file.seek(0)  # Reset for later use
        
        # Try to detect file type using python-magic if available
        if HAS_MAGIC:
            try:
                mime = magic.Magic(mime=True)
                detected_type = mime.from_buffer(file_content)
                allowed_types = ['text/csv', 'text/plain', 'application/csv', 'application/octet-stream']
                if detected_type not in allowed_types:
                    errors.append(f"Invalid file type detected: {detected_type}")
            except Exception:
                # If magic fails, continue with other checks
                pass
        
        # Check for dangerous content
        content_preview = file_content.decode('utf-8', errors='ignore')
        
        # Check for script injection
        dangerous_patterns = [
            r'<script',
            r'javascript:',
            r'on\w+\s*=',
            r'eval\s*\(',
            r'exec\s*\(',
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, content_preview, re.IGNORECASE):
                security_logger.warning(f"Malicious content detected in upload: {pattern}")
                errors.append("File contains suspicious content")
                break
        
    except Exception as e:
        errors.append(f"Error validating file: {str(e)}")
    
    if errors:
        return False, '; '.join(errors)
    return True, None


def validate_numeric_range(value, min_val=None, max_val=None, field_name='value'):
    """Validate numeric value is within acceptable range."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a number")
    
    if min_val is not None and value < min_val:
        raise ValueError(f"{field_name} must be at least {min_val}")
    
    if max_val is not None and value > max_val:
        raise ValueError(f"{field_name} must be at most {max_val}")
    
    # Check for unrealistic values (potential injection)
    if abs(value) > 1e10:
        security_logger.warning(f"Suspiciously large value: {field_name}={value}")
        raise ValueError(f"{field_name} value is out of acceptable range")
    
    return value


# =============================================================================
# USERNAME/PASSWORD VALIDATION
# =============================================================================

def validate_username(username):
    """
    Validate username for security.
    """
    if not username:
        return False, "Username is required"
    
    username = str(username).strip()
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    
    if len(username) > 30:
        return False, "Username must be at most 30 characters"
    
    # Only allow alphanumeric, underscore, hyphen
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "Username can only contain letters, numbers, underscore, and hyphen"
    
    # Check for reserved/dangerous usernames
    reserved = ['admin', 'root', 'system', 'null', 'undefined', 'api', 'static', 'media']
    if username.lower() in reserved:
        return False, "This username is not allowed"
    
    return True, username


def validate_password_strength(password):
    """
    Validate password meets security requirements.
    """
    if not password:
        return False, "Password is required"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    
    if len(password) > 128:
        return False, "Password is too long"
    
    # Check for common patterns
    common_passwords = ['password', '12345678', 'qwerty', 'admin123']
    if password.lower() in common_passwords:
        return False, "Password is too common"
    
    # Require complexity (at least one letter and one number)
    if not re.search(r'[a-zA-Z]', password):
        return False, "Password must contain at least one letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    return True, None


# =============================================================================
# REQUEST VALIDATION
# =============================================================================

def validate_session_id(session_id):
    """Validate session ID is a valid integer."""
    try:
        session_id = int(session_id)
        if session_id < 1:
            raise ValueError()
        return True, session_id
    except (TypeError, ValueError):
        security_logger.warning(f"Invalid session ID: {session_id}")
        return False, "Invalid session ID"
