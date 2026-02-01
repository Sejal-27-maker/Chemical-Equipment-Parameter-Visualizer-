"""
Serializers with enhanced security validation.
"""
import re
from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import UploadSession, EquipmentData


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model - excludes sensitive fields."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email']
        read_only_fields = ['id']


class EquipmentDataSerializer(serializers.ModelSerializer):
    """Serializer for EquipmentData model."""
    class Meta:
        model = EquipmentData
        fields = ['id', 'equipment_name', 'equipment_type', 'flowrate', 'pressure', 'temperature']
        read_only_fields = ['id']


class UploadSessionSerializer(serializers.ModelSerializer):
    """Serializer for UploadSession model."""
    equipment_count = serializers.SerializerMethodField()

    class Meta:
        model = UploadSession
        fields = [
            'id', 'filename', 'uploaded_at', 'total_count',
            'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'type_distribution', 'equipment_count'
        ]
        read_only_fields = ['id', 'uploaded_at']

    def get_equipment_count(self, obj):
        return obj.equipment_data.count()


class UploadSessionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer including all equipment data."""
    equipment_data = EquipmentDataSerializer(many=True, read_only=True)

    class Meta:
        model = UploadSession
        fields = [
            'id', 'filename', 'uploaded_at', 'total_count',
            'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'type_distribution', 'equipment_data'
        ]
        read_only_fields = ['id', 'uploaded_at']


class LoginSerializer(serializers.Serializer):
    """Serializer for login credentials with validation."""
    username = serializers.CharField(max_length=150, trim_whitespace=True)
    password = serializers.CharField(
        write_only=True,
        max_length=128,
        style={'input_type': 'password'}
    )
    
    def validate_username(self, value):
        """Validate username format."""
        if not value:
            raise serializers.ValidationError("Username is required")
        
        # Remove any dangerous characters
        value = re.sub(r'[<>"\'\\/;]', '', value)
        
        if len(value) < 3:
            raise serializers.ValidationError("Username is too short")
        
        return value.strip()
    
    def validate_password(self, value):
        """Basic password validation."""
        if not value:
            raise serializers.ValidationError("Password is required")
        
        if len(value) < 6:
            raise serializers.ValidationError("Password is too short")
        
        return value


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration with enhanced validation."""
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        max_length=128,
        style={'input_type': 'password'},
        help_text="Password must be at least 8 characters with letters and numbers"
    )
    email = serializers.EmailField(required=True, max_length=254)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
    
    def validate_username(self, value):
        """Validate username with security checks."""
        if not value:
            raise serializers.ValidationError("Username is required")
        
        value = value.strip()
        
        # Length validation
        if len(value) < 3:
            raise serializers.ValidationError("Username must be at least 3 characters")
        
        if len(value) > 30:
            raise serializers.ValidationError("Username must be at most 30 characters")
        
        # Character validation
        if not re.match(r'^[a-zA-Z0-9_-]+$', value):
            raise serializers.ValidationError(
                "Username can only contain letters, numbers, underscore, and hyphen"
            )
        
        # Reserved names
        reserved = ['admin', 'root', 'system', 'null', 'undefined', 'api', 'static', 'media', 'administrator']
        if value.lower() in reserved:
            raise serializers.ValidationError("This username is not allowed")
        
        # Check for existing user (case-insensitive)
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("A user with this username already exists")
        
        return value
    
    def validate_email(self, value):
        """Validate email with security checks."""
        if not value:
            raise serializers.ValidationError("Email is required")
        
        value = value.strip().lower()
        
        # Check for existing email (case-insensitive)
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists")
        
        # Block disposable email domains (sample list)
        disposable_domains = [
            'tempmail.com', 'throwaway.email', 'guerrillamail.com',
            'mailinator.com', 'temp-mail.org', 'fakeinbox.com'
        ]
        domain = value.split('@')[-1]
        if domain in disposable_domains:
            raise serializers.ValidationError("Please use a permanent email address")
        
        return value
    
    def validate_password(self, value):
        """Validate password strength."""
        if not value:
            raise serializers.ValidationError("Password is required")
        
        # Length check
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters")
        
        # Complexity checks
        if not re.search(r'[a-zA-Z]', value):
            raise serializers.ValidationError("Password must contain at least one letter")
        
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Password must contain at least one number")
        
        # Common password check
        common_passwords = [
            'password', '12345678', 'qwerty123', 'admin123', 'letmein',
            'welcome1', 'password1', 'abc12345', 'iloveyou1'
        ]
        if value.lower() in common_passwords:
            raise serializers.ValidationError("Password is too common. Please choose a stronger password")
        
        # Django's built-in password validators
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        
        return value

    def create(self, validated_data):
        """Create user with hashed password."""
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user
