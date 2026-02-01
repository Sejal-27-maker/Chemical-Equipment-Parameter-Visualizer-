"""
API Views for Chemical Equipment Parameter Visualizer.
Enhanced with security measures.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.throttling import AnonRateThrottle
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.db import transaction
from django.conf import settings

from .models import UploadSession, EquipmentData
from .serializers import (
    UserSerializer, UploadSessionSerializer, UploadSessionDetailSerializer,
    EquipmentDataSerializer, LoginSerializer, RegisterSerializer
)
from .utils import parse_csv, calculate_statistics, generate_pdf_report
from .validators import (
    validate_csv_file, sanitize_filename, sanitize_equipment_name,
    sanitize_equipment_type, validate_username, validate_password_strength,
    validate_session_id
)
from .middleware import login_tracker

security_logger = logging.getLogger('security')


class LoginRateThrottle(AnonRateThrottle):
    """Stricter throttle for login attempts."""
    rate = '5/minute'
    
    def allow_request(self, request, view):
        # Skip throttling during tests
        if getattr(settings, 'TESTING', False):
            return True
        return super().allow_request(request, view)


class RegisterRateThrottle(AnonRateThrottle):
    """Stricter throttle for registration."""
    rate = '3/minute'
    
    def allow_request(self, request, view):
        # Skip throttling during tests
        if getattr(settings, 'TESTING', False):
            return True
        return super().allow_request(request, view)


def get_client_ip(request):
    """Get client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return ip


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([RegisterRateThrottle])
def register(request):
    """Register a new user with security validation."""
    client_ip = get_client_ip(request)
    
    # Validate username
    username = request.data.get('username', '')
    is_valid, result = validate_username(username)
    if not is_valid:
        security_logger.info(f"Registration failed - invalid username: {username} from IP: {client_ip}")
        return Response({'error': result}, status=status.HTTP_400_BAD_REQUEST)
    
    # Validate password strength
    password = request.data.get('password', '')
    is_valid, error = validate_password_strength(password)
    if not is_valid:
        security_logger.info(f"Registration failed - weak password for user: {username} from IP: {client_ip}")
        return Response({'error': error}, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        
        security_logger.info(f"User registered successfully: {user.username} from IP: {client_ip}")
        
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key,
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)
    
    security_logger.info(f"Registration failed - validation error: {username} from IP: {client_ip}")
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def login(request):
    """Authenticate user with brute force protection."""
    client_ip = get_client_ip(request)
    username = request.data.get('username', '')
    
    # Check if account is locked
    if login_tracker.is_locked(username, client_ip):
        security_logger.warning(f"Login attempt on locked account: {username} from IP: {client_ip}")
        return Response({
            'error': 'Account temporarily locked due to too many failed attempts. Please try again later.'
        }, status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )
        if user:
            # Clear failed attempts on successful login
            login_tracker.clear_attempts(username, client_ip)
            
            # Regenerate token for security (invalidate old sessions)
            Token.objects.filter(user=user).delete()
            token = Token.objects.create(user=user)
            
            security_logger.info(f"Login successful: {username} from IP: {client_ip}")
            
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key,
                'message': 'Login successful'
            })
        
        # Record failed attempt
        is_locked = login_tracker.record_failed_attempt(username, client_ip)
        
        if is_locked:
            return Response({
                'error': 'Account temporarily locked due to too many failed attempts.'
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        # Generic error message to prevent username enumeration
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def logout(request):
    """Logout user and delete token."""
    if request.user.is_authenticated:
        try:
            # Delete all tokens for user
            Token.objects.filter(user=request.user).delete()
            security_logger.info(f"User logged out: {request.user.username}")
        except Exception as e:
            security_logger.error(f"Logout error: {str(e)}")
    return Response({'message': 'Logged out successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    """Get current authenticated user."""
    return Response(UserSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_csv(request):
    """
    Upload and parse a CSV file with security validation.
    """
    client_ip = get_client_ip(request)
    
    if 'file' not in request.FILES:
        return Response({'error': 'No file uploaded'}, status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['file']
    
    # Security validation
    is_valid, error = validate_csv_file(file)
    if not is_valid:
        security_logger.warning(f"Invalid file upload by {request.user.username}: {error}")
        return Response({'error': error}, status=status.HTTP_400_BAD_REQUEST)
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.name)
    
    try:
        # Parse CSV with atomic transaction
        with transaction.atomic():
            df = parse_csv(file)
            
            # Sanitize all string data
            df['equipment_name'] = df['equipment_name'].apply(sanitize_equipment_name)
            df['equipment_type'] = df['equipment_type'].apply(sanitize_equipment_type)
            
            stats = calculate_statistics(df)
            
            # Create upload session
            session = UploadSession.objects.create(
                user=request.user,
                filename=safe_filename,
                total_count=stats['total_count'],
                avg_flowrate=stats['avg_flowrate'],
                avg_pressure=stats['avg_pressure'],
                avg_temperature=stats['avg_temperature'],
                type_distribution=stats['type_distribution']
            )
            
            # Create equipment records with sanitized data
            equipment_records = []
            for _, row in df.iterrows():
                equipment_records.append(EquipmentData(
                    session=session,
                    equipment_name=row['equipment_name'],
                    equipment_type=row['equipment_type'],
                    flowrate=row['flowrate'],
                    pressure=row['pressure'],
                    temperature=row['temperature']
                ))
            EquipmentData.objects.bulk_create(equipment_records)
            
            # Keep only last 5 sessions per user
            user_sessions = UploadSession.objects.filter(user=request.user).order_by('-uploaded_at')
            if user_sessions.count() > 5:
                old_sessions = user_sessions[5:]
                for old_session in old_sessions:
                    old_session.delete()
        
        security_logger.info(f"File uploaded by {request.user.username}: {safe_filename} ({stats['total_count']} records)")
        
        return Response({
            'session': UploadSessionSerializer(session).data,
            'message': f'Successfully uploaded {stats["total_count"]} equipment records'
        }, status=status.HTTP_201_CREATED)
    
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        security_logger.error(f"Upload error for {request.user.username}: {str(e)}")
        return Response({'error': 'Error processing file. Please try again.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_history(request):
    """Get last 5 upload sessions for the current user."""
    sessions = UploadSession.objects.filter(user=request.user).order_by('-uploaded_at')[:5]
    serializer = UploadSessionSerializer(sessions, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_session_detail(request, session_id):
    """Get detailed data for a specific session."""
    # Validate session ID
    is_valid, result = validate_session_id(session_id)
    if not is_valid:
        return Response({'error': result}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # User can only access their own sessions
        session = UploadSession.objects.get(id=result, user=request.user)
        serializer = UploadSessionDetailSerializer(session)
        return Response(serializer.data)
    except UploadSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_summary(request, session_id):
    """Get summary statistics for a specific session."""
    # Validate session ID
    is_valid, result = validate_session_id(session_id)
    if not is_valid:
        return Response({'error': result}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = UploadSession.objects.get(id=result, user=request.user)
        
        # Calculate per-type statistics
        equipment = session.equipment_data.all()
        type_stats = {}
        for eq_type in session.type_distribution.keys():
            type_equipment = equipment.filter(equipment_type=eq_type)
            if type_equipment.exists():
                type_stats[eq_type] = {
                    'count': type_equipment.count(),
                    'avg_flowrate': round(sum(e.flowrate for e in type_equipment) / type_equipment.count(), 2),
                    'avg_pressure': round(sum(e.pressure for e in type_equipment) / type_equipment.count(), 2),
                    'avg_temperature': round(sum(e.temperature for e in type_equipment) / type_equipment.count(), 2),
                }
        
        return Response({
            'total_count': session.total_count,
            'avg_flowrate': session.avg_flowrate,
            'avg_pressure': session.avg_pressure,
            'avg_temperature': session.avg_temperature,
            'type_distribution': session.type_distribution,
            'type_statistics': type_stats
        })
    except UploadSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_report(request, session_id):
    """Generate and download PDF report for a session."""
    # Validate session ID
    is_valid, result = validate_session_id(session_id)
    if not is_valid:
        return Response({'error': result}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = UploadSession.objects.get(id=result, user=request.user)
        equipment_data = list(session.equipment_data.all())
        
        pdf_buffer = generate_pdf_report(session, equipment_data)
        
        # Secure filename for Content-Disposition
        safe_filename = f"equipment_report_{session_id}.pdf"
        
        response = HttpResponse(pdf_buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
        response['X-Content-Type-Options'] = 'nosniff'
        
        security_logger.info(f"PDF report generated by {request.user.username} for session {session_id}")
        
        return response
    
    except UploadSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        security_logger.error(f"PDF generation error: {str(e)}")
        return Response({'error': 'Error generating report. Please try again.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_session(request, session_id):
    """Delete an upload session."""
    # Validate session ID
    is_valid, result = validate_session_id(session_id)
    if not is_valid:
        return Response({'error': result}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = UploadSession.objects.get(id=result, user=request.user)
        session.delete()
        
        security_logger.info(f"Session {session_id} deleted by {request.user.username}")
        
        return Response({'message': 'Session deleted successfully'})
    except UploadSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
