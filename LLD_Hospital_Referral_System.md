# Low Level Design Document (LLD)
## Digital Hospital Referral System (DHRS)

**Version:** 1.0 | **Date:** 2026-06-29 | **Parent:** SDD v1.0

---

## Table of Contents

1. [Module: Authentication (auth_users)](#1-module-authentication)
2. [Module: Facility Registry (facilities)](#2-module-facility-registry)
3. [Module: Facility Finder Engine](#3-module-facility-finder-engine)
4. [Module: Patient (patients)](#4-module-patient)
5. [Module: Referral (referrals)](#5-module-referral)
6. [Module: SMS (sms)](#6-module-sms)
7. [Module: Notifications (notifications)](#7-module-notifications)
8. [Module: Ambulance (ambulance)](#8-module-ambulance)
9. [Module: Analytics (analytics)](#9-module-analytics)
10. [Module: Administration (administration)](#10-module-administration)
11. [Cross-Cutting: RBAC Permission Matrix](#11-cross-cutting-rbac-permission-matrix)
12. [Cross-Cutting: Error Handling](#12-cross-cutting-error-handling)
13. [Cross-Cutting: Audit Logging](#13-cross-cutting-audit-logging)
14. [Database: Complete Schema with Indexes](#14-database-complete-schema-with-indexes)
15. [API: Full Endpoint Catalogue with Request/Response Schemas](#15-api-full-endpoint-catalogue)
16. [Sequence Diagrams: Key Flows](#16-sequence-diagrams-key-flows)

---

## 1. Module: Authentication

### 1.1 Models

```python
# apps/auth_users/models.py

import uuid
from django.db import models
from django.utils import timezone


class DHRSUser(models.Model):
    """
    Custom user model. No Django auth password — authentication
    is mobile+OTP only. Django's AbstractBaseUser is NOT used
    to avoid password infrastructure.
    """
    ROLE_CHOICES = [
        ('ASHA',    'ASHA/ANM Worker'),
        ('MO',      'Medical Officer'),
        ('SPEC',    'Specialist Doctor'),
        ('COUNTER', 'Reception/Counter Staff'),
        ('FDA',     'Facility Data Administrator'),
        ('SUPT',    'Facility Superintendent'),
        ('DHO',     'District Health Officer'),
        ('SADMIN',  'State System Administrator'),
    ]

    user_id        = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name      = models.CharField(max_length=100)
    mobile_hash    = models.CharField(max_length=64, unique=True)   # SHA-256
    mobile_masked  = models.CharField(max_length=15)                # "98XXXXX210"
    role           = models.CharField(max_length=10, choices=ROLE_CHOICES)
    facility       = models.ForeignKey(
        'facilities.Facility', null=True, blank=True,
        on_delete=models.PROTECT, related_name='staff'
    )
    district       = models.CharField(max_length=100, null=True, blank=True)
    is_active      = models.BooleanField(default=True)
    created_by     = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='created_users'
    )
    created_at     = models.DateTimeField(default=timezone.now)
    last_login_at  = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'dhrs_user'
        indexes = [
            models.Index(fields=['mobile_hash']),
            models.Index(fields=['facility', 'is_active']),
            models.Index(fields=['district', 'role']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.role}) — {self.mobile_masked}"

    # Django session compatibility helpers
    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_facility_district(self):
        return self.facility.district if self.facility else self.district


class OTPRecord(models.Model):
    """
    Short-lived OTP state. Stored in Redis for speed.
    This model is the fallback DB representation for audit only.
    Active OTPs live in Redis; this table is written only on verify attempt.
    """
    record_id      = models.BigAutoField(primary_key=True)
    mobile_hash    = models.CharField(max_length=64)
    otp_hash       = models.CharField(max_length=64)   # SHA-256 of 6-digit OTP
    created_at     = models.DateTimeField(default=timezone.now)
    expires_at     = models.DateTimeField()
    attempts       = models.SmallIntegerField(default=0)
    verified       = models.BooleanField(default=False)
    verified_at    = models.DateTimeField(null=True, blank=True)
    ip_masked      = models.CharField(max_length=20)

    class Meta:
        db_table = 'otp_record'
        indexes = [
            models.Index(fields=['mobile_hash', 'created_at']),
        ]
```

### 1.2 Services

```python
# apps/auth_users/services.py

import hashlib, secrets, logging
from datetime import timedelta
from django.utils import timezone
from django.core.cache import caches
from apps.sms.services import SMSGatewayClient
from .models import DHRSUser, OTPRecord

logger = logging.getLogger('dhrs.auth')

REDIS_OTP  = caches['default']   # Redis cache alias
OTP_TTL    = 300                  # 5 minutes
MAX_TRIES  = 3
RATE_LIMIT_WINDOW = 3600          # 1 hour
RATE_LIMIT_MAX    = 5             # 5 OTP requests per hour per number


class OTPService:

    @staticmethod
    def _hash(value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()

    @staticmethod
    def _rate_key(mobile_hash: str) -> str:
        return f"otp:rate:{mobile_hash}"

    @staticmethod
    def _otp_key(mobile_hash: str) -> str:
        return f"otp:val:{mobile_hash}"

    @classmethod
    def request_otp(cls, mobile: str, ip: str) -> dict:
        """
        Validates that the mobile is registered, enforces rate limit,
        generates OTP, stores in Redis, dispatches SMS asynchronously.
        Returns: {'sent': True} or raises OTPError
        """
        mobile_hash = cls._hash(mobile)

        # Verify mobile is registered and user is active
        try:
            user = DHRSUser.objects.get(mobile_hash=mobile_hash, is_active=True)
        except DHRSUser.DoesNotExist:
            # Return same response to prevent enumeration
            logger.warning('OTP requested for unregistered mobile hash=%s ip=%s',
                           mobile_hash[:8], cls._mask_ip(ip))
            return {'sent': True}

        # Rate limit check
        rate_key = cls._rate_key(mobile_hash)
        current_count = REDIS_OTP.get(rate_key) or 0
        if int(current_count) >= RATE_LIMIT_MAX:
            raise OTPRateLimitError("Too many OTP requests. Try after 1 hour.")

        # Generate 6-digit OTP
        otp = str(secrets.randbelow(900000) + 100000)  # 100000–999999
        otp_hash = cls._hash(otp)

        # Store in Redis (overwrites any existing OTP for this number)
        otp_data = {
            'hash': otp_hash,
            'attempts': 0,
            'created_at': timezone.now().isoformat(),
        }
        REDIS_OTP.set(cls._otp_key(mobile_hash), otp_data, timeout=OTP_TTL)

        # Increment rate counter
        pipe = REDIS_OTP.client.pipeline()
        pipe.incr(rate_key)
        pipe.expire(rate_key, RATE_LIMIT_WINDOW)
        pipe.execute()

        # Send SMS asynchronously
        from apps.sms.tasks import send_otp_sms
        send_otp_sms.delay(mobile_hash=mobile_hash, otp=otp, user_name=user.full_name)

        logger.info('OTP dispatched for user=%s', str(user.user_id))
        return {'sent': True}

    @classmethod
    def verify_otp(cls, mobile: str, otp_input: str, ip: str,
                   request) -> DHRSUser:
        """
        Verifies OTP from Redis. Creates Django session on success.
        Returns DHRSUser on success; raises OTPError on failure.
        """
        mobile_hash = cls._hash(mobile)

        try:
            user = DHRSUser.objects.get(mobile_hash=mobile_hash, is_active=True)
        except DHRSUser.DoesNotExist:
            raise OTPInvalidError("Invalid credentials.")

        otp_key = cls._otp_key(mobile_hash)
        otp_data = REDIS_OTP.get(otp_key)

        if not otp_data:
            raise OTPExpiredError("OTP has expired. Request a new one.")

        # Increment attempt count atomically
        otp_data['attempts'] = int(otp_data.get('attempts', 0)) + 1
        remaining = MAX_TRIES - otp_data['attempts']

        if otp_data['attempts'] > MAX_TRIES:
            REDIS_OTP.delete(otp_key)
            raise OTPLockedError("Maximum attempts exceeded. Request a new OTP.")

        if cls._hash(otp_input) != otp_data['hash']:
            # Update attempts in Redis
            REDIS_OTP.set(otp_key, otp_data, timeout=OTP_TTL)
            raise OTPInvalidError(f"Incorrect OTP. {remaining} attempt(s) remaining.")

        # Success — delete OTP from Redis (one-time use)
        REDIS_OTP.delete(otp_key)

        # Create Django session
        request.session['user_id'] = str(user.user_id)
        request.session['role']    = user.role
        request.session['facility_id'] = str(user.facility_id) if user.facility_id else None
        request.session['district'] = user.get_facility_district()
        request.session.set_expiry(1800)  # 30 minutes, reset on each request

        # Update last login
        user.last_login_at = timezone.now()
        user.save(update_fields=['last_login_at'])

        # Audit
        OTPRecord.objects.create(
            mobile_hash=mobile_hash,
            otp_hash=otp_data['hash'],
            created_at=timezone.now(),
            expires_at=timezone.now(),
            attempts=otp_data['attempts'],
            verified=True,
            verified_at=timezone.now(),
            ip_masked=cls._mask_ip(ip),
        )

        logger.info('OTP verified for user=%s role=%s', str(user.user_id), user.role)
        return user

    @staticmethod
    def _mask_ip(ip: str) -> str:
        parts = ip.split('.')
        if len(parts) == 4:
            parts[3] = 'xxx'
            return '.'.join(parts)
        return ip


class UserAdminService:

    @staticmethod
    def create_user(full_name: str, mobile: str, role: str,
                    facility_id=None, district=None,
                    created_by: DHRSUser = None) -> DHRSUser:
        """
        Creates a new DHRS user. Mobile stored as hash only.
        Validates role/facility combination before creating.
        """
        import hashlib
        mobile_hash   = hashlib.sha256(mobile.encode()).hexdigest()
        mobile_masked = f"{mobile[:2]}XXXXX{mobile[-3:]}"

        # Validation: facility-scoped roles must have facility
        facility_roles = {'ASHA', 'MO', 'SPEC', 'COUNTER', 'FDA', 'SUPT'}
        if role in facility_roles and not facility_id:
            raise ValueError(f"Role {role} requires a facility assignment.")

        # DHO requires a district
        if role == 'DHO' and not district:
            raise ValueError("DHO role requires a district assignment.")

        if DHRSUser.objects.filter(mobile_hash=mobile_hash).exists():
            raise DuplicateMobileError("This mobile number is already registered.")

        user = DHRSUser.objects.create(
            full_name=full_name,
            mobile_hash=mobile_hash,
            mobile_masked=mobile_masked,
            role=role,
            facility_id=facility_id,
            district=district,
            created_by=created_by,
        )

        logger.info('User created: id=%s role=%s by=%s',
                    str(user.user_id), role,
                    str(created_by.user_id) if created_by else 'system')
        return user

    @staticmethod
    def deactivate_user(user_id: str, deactivated_by: DHRSUser):
        user = DHRSUser.objects.get(pk=user_id)
        user.is_active = False
        user.save(update_fields=['is_active'])
        logger.info('User deactivated: id=%s by=%s', user_id,
                    str(deactivated_by.user_id))


# Custom exceptions
class OTPError(Exception): pass
class OTPRateLimitError(OTPError): pass
class OTPInvalidError(OTPError): pass
class OTPExpiredError(OTPError): pass
class OTPLockedError(OTPError): pass
class DuplicateMobileError(Exception): pass
```

### 1.3 Views

```python
# apps/auth_users/views.py

from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from .services import OTPService, OTPError
from apps.administration.decorators import login_required, role_required


class RequestOTPView(View):
    template_name = 'auth_users/login.html'

    def get(self, request):
        if request.session.get('user_id'):
            return redirect('dashboard')
        return render(request, self.template_name)

    def post(self, request):
        mobile = request.POST.get('mobile', '').strip()
        if not mobile.isdigit() or len(mobile) != 10:
            messages.error(request, 'Enter a valid 10-digit mobile number.')
            return render(request, self.template_name, status=400)
        try:
            OTPService.request_otp(
                mobile=mobile,
                ip=request.META.get('REMOTE_ADDR', '')
            )
            request.session['otp_mobile'] = mobile   # temp; cleared after verify
            return render(request, 'auth_users/verify_otp.html')
        except OTPError as e:
            messages.error(request, str(e))
            return render(request, self.template_name, status=429)


class VerifyOTPView(View):
    template_name = 'auth_users/verify_otp.html'

    def post(self, request):
        mobile = request.session.pop('otp_mobile', None)
        otp    = request.POST.get('otp', '').strip()

        if not mobile:
            messages.error(request, 'Session expired. Please start again.')
            return redirect('login')

        try:
            user = OTPService.verify_otp(
                mobile=mobile, otp_input=otp,
                ip=request.META.get('REMOTE_ADDR', ''),
                request=request
            )
            return redirect('dashboard')
        except OTPError as e:
            messages.error(request, str(e))
            return render(request, self.template_name, status=401)


class LogoutView(View):
    def post(self, request):
        request.session.flush()
        return redirect('login')
```

### 1.4 Decorators

```python
# apps/administration/decorators.py

from functools import wraps
from django.shortcuts import redirect
from django.http import JsonResponse

def login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('user_id'):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' \
                    or 'application/json' in request.headers.get('Accept', ''):
                return JsonResponse({'status': 'error',
                                     'error': {'code': 'NOT_AUTHENTICATED'}}, status=401)
            return redirect(f'/login/?next={request.path}')
        # Attach user to request
        from apps.auth_users.models import DHRSUser
        try:
            request.dhrs_user = DHRSUser.objects.select_related('facility').get(
                pk=request.session['user_id'], is_active=True
            )
        except DHRSUser.DoesNotExist:
            request.session.flush()
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.dhrs_user.role not in allowed_roles:
                return JsonResponse({'status': 'error',
                                     'error': {'code': 'FORBIDDEN'}}, status=403)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
```

---

## 2. Module: Facility Registry

### 2.1 Models

```python
# apps/facilities/models.py

import uuid
from django.db import models
from django.contrib.gis.db import models as gis_models
from django.utils import timezone


class Facility(gis_models.Model):
    TIER_CHOICES = [
        ('SC',  'Sub-Center'),
        ('PHC', 'Primary Health Centre'),
        ('CHC', 'Community Health Centre'),
        ('AH',  'Area Hospital'),
        ('DH',  'District Hospital'),
        ('TH',  'Teaching Hospital'),
    ]

    facility_id       = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility_name     = models.CharField(max_length=200)
    short_code        = models.CharField(max_length=20, unique=True)
    tier              = models.CharField(max_length=5, choices=TIER_CHOICES)
    district          = models.CharField(max_length=100)
    mandal            = models.CharField(max_length=100)
    address           = models.TextField()
    gps_location      = gis_models.PointField(srid=4326)    # (longitude, latitude)
    contact_number    = models.CharField(max_length=15)
    emergency_contact = models.CharField(max_length=15, blank=True)
    total_beds        = models.PositiveIntegerField()
    is_active         = models.BooleanField(default=True)
    created_by        = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT,
                                          related_name='created_facilities')
    created_at        = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'facility'
        indexes = [
            models.Index(fields=['tier', 'is_active']),
            models.Index(fields=['district', 'is_active']),
            models.Index(fields=['mandal']),
        ]
        # PostGIS spatial index is auto-created by django.contrib.gis for PointField

    def __str__(self):
        return f"{self.facility_name} ({self.tier})"

    @property
    def latitude(self):
        return self.gps_location.y

    @property
    def longitude(self):
        return self.gps_location.x


class Specialty(models.Model):
    specialty_id   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    specialty_name = models.CharField(max_length=100, unique=True)
    is_active      = models.BooleanField(default=True)

    class Meta:
        db_table = 'specialty'

    def __str__(self):
        return self.specialty_name


class FacilitySpecialty(models.Model):
    """Which specialties are available at a facility, and current availability."""
    id                = models.BigAutoField(primary_key=True)
    facility          = models.ForeignKey(Facility, on_delete=models.CASCADE,
                                          related_name='facility_specialties')
    specialty         = models.ForeignKey(Specialty, on_delete=models.PROTECT)
    is_active         = models.BooleanField(default=True)
    unavail_reason    = models.CharField(max_length=200, blank=True)
    restoration_date  = models.DateField(null=True, blank=True)
    updated_by        = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT,
                                          null=True, blank=True)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facility_specialty'
        unique_together = ('facility', 'specialty')
        indexes = [
            models.Index(fields=['specialty', 'is_active']),
        ]


class FacilityAvailability(models.Model):
    """
    Append-only bed update log. Never UPDATE; always INSERT a new row.
    Latest row per facility = current bed state.
    """
    record_id      = models.BigAutoField(primary_key=True)
    facility       = models.ForeignKey(Facility, on_delete=models.PROTECT,
                                       related_name='availability_records')
    occupied_beds  = models.PositiveIntegerField()
    updated_by     = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT)
    updated_at     = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'facility_availability'
        indexes = [
            models.Index(fields=['facility', '-updated_at']),
        ]

    @property
    def available_beds(self):
        return max(0, self.facility.total_beds - self.occupied_beds)


class ConditionSpecialtyMap(models.Model):
    """SADMIN-configurable mapping from condition/ICD-10 to specialty."""
    map_id           = models.BigAutoField(primary_key=True)
    condition_label  = models.CharField(max_length=200)
    icd10_range      = models.CharField(max_length=100, blank=True,
                                         help_text="e.g. A00-A09, J10-J18")
    specialty        = models.ForeignKey(Specialty, on_delete=models.PROTECT)
    priority_order   = models.PositiveSmallIntegerField(default=1)
    is_active        = models.BooleanField(default=True)

    class Meta:
        db_table = 'condition_specialty_map'
        ordering = ['priority_order']

    def __str__(self):
        return f"{self.condition_label} → {self.specialty.specialty_name}"


class MandalCentroid(models.Model):
    """Reference table of GPS centroid per mandal (pre-loaded at setup)."""
    mandal    = models.CharField(max_length=100)
    district  = models.CharField(max_length=100)
    centroid  = gis_models.PointField(srid=4326)

    class Meta:
        db_table = 'mandal_centroid'
        unique_together = ('mandal', 'district')
```

### 2.2 Services: Bulk Import

```python
# apps/facilities/services.py

import io, logging
import pandas as pd
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Facility, FacilityAvailability, FacilitySpecialty, Specialty
from apps.administration.models import ImportLog

logger = logging.getLogger('dhrs.facilities')

REQUIRED_COLUMNS = {
    'facility_name', 'short_code', 'tier', 'district', 'mandal',
    'address', 'latitude', 'longitude', 'contact_number', 'total_beds'
}
VALID_TIERS = {'SC', 'PHC', 'CHC', 'AH', 'DH', 'TH'}


class FacilityImportService:

    def __init__(self, file_obj, imported_by):
        self.file_obj    = file_obj
        self.imported_by = imported_by
        self.errors      = []
        self.warnings    = []
        self.created     = 0
        self.updated     = 0

    def validate_and_import(self) -> ImportLog:
        """
        Two-pass approach:
        Pass 1 — validate all rows; collect errors
        Pass 2 — if no errors, commit in a single transaction
        Returns an ImportLog record with status and error details.
        """
        df = self._read_file()
        if df is None:
            return self._log_failure("Could not parse file.")

        self._validate_columns(df)
        if self.errors:
            return self._log_failure("Missing required columns.")

        validated_rows = self._validate_rows(df)

        if self.errors:
            return self._log_result(status='PARTIAL_FAILURE',
                                    validated_rows=validated_rows)

        self._commit(validated_rows)
        return self._log_result(status='SUCCESS', validated_rows=validated_rows)

    def _read_file(self):
        try:
            filename = self.file_obj.name.lower()
            if filename.endswith('.csv'):
                return pd.read_csv(self.file_obj, dtype=str)
            elif filename.endswith(('.xlsx', '.xls')):
                return pd.read_excel(self.file_obj, dtype=str)
        except Exception as e:
            self.errors.append(f"File parse error: {str(e)}")
        return None

    def _validate_columns(self, df):
        missing = REQUIRED_COLUMNS - set(df.columns.str.lower().tolist())
        if missing:
            self.errors.append(f"Missing columns: {', '.join(sorted(missing))}")

    def _validate_rows(self, df) -> list:
        validated = []
        for idx, row in df.iterrows():
            row_num = idx + 2  # 1-indexed + header row
            row_errors = []

            tier = str(row.get('tier', '')).strip().upper()
            if tier not in VALID_TIERS:
                row_errors.append(f"Row {row_num}: Invalid tier '{tier}'")

            try:
                lat = float(row.get('latitude', ''))
                lon = float(row.get('longitude', ''))
                if not (6.0 <= lat <= 22.0 and 68.0 <= lon <= 98.0):
                    row_errors.append(f"Row {row_num}: GPS coords outside India bounds")
            except (ValueError, TypeError):
                row_errors.append(f"Row {row_num}: Invalid latitude/longitude")
                lat, lon = None, None

            try:
                beds = int(row.get('total_beds', ''))
                if beds <= 0:
                    row_errors.append(f"Row {row_num}: total_beds must be > 0")
            except (ValueError, TypeError):
                row_errors.append(f"Row {row_num}: Invalid total_beds")
                beds = None

            contact = str(row.get('contact_number', '')).strip()
            if not contact.isdigit() or len(contact) not in (10, 11):
                row_errors.append(f"Row {row_num}: Invalid contact_number")

            self.errors.extend(row_errors)
            if not row_errors:
                validated.append({
                    'facility_name':   str(row['facility_name']).strip(),
                    'short_code':      str(row['short_code']).strip().upper(),
                    'tier':            tier,
                    'district':        str(row['district']).strip(),
                    'mandal':          str(row['mandal']).strip(),
                    'address':         str(row['address']).strip(),
                    'latitude':        lat,
                    'longitude':       lon,
                    'contact_number':  contact,
                    'total_beds':      beds,
                })
        return validated

    @transaction.atomic
    def _commit(self, rows: list):
        from django.contrib.gis.geos import Point
        for row in rows:
            point = Point(row['longitude'], row['latitude'], srid=4326)
            facility, created = Facility.objects.update_or_create(
                short_code=row['short_code'],
                defaults={
                    'facility_name':  row['facility_name'],
                    'tier':           row['tier'],
                    'district':       row['district'],
                    'mandal':         row['mandal'],
                    'address':        row['address'],
                    'gps_location':   point,
                    'contact_number': row['contact_number'],
                    'total_beds':     row['total_beds'],
                    'created_by':     self.imported_by,
                }
            )
            if created:
                self.created += 1
            else:
                self.updated += 1

    def _log_result(self, status, validated_rows=None):
        return ImportLog.objects.create(
            import_type='FACILITY',
            imported_by=self.imported_by,
            status=status,
            rows_processed=len(validated_rows) if validated_rows else 0,
            rows_created=self.created,
            rows_updated=self.updated,
            error_details='\n'.join(self.errors) if self.errors else None,
        )

    def _log_failure(self, message):
        self.errors.append(message)
        return self._log_result(status='FAILURE')
```

---

## 3. Module: Facility Finder Engine

### 3.1 Engine Class (Full Detail)

```python
# apps/facilities/finder.py

import logging
from datetime import timedelta
from django.utils import timezone
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.geos import Point
from django.db.models import Prefetch, OuterRef, Subquery
from .models import (
    Facility, FacilityAvailability, FacilitySpecialty,
    ConditionSpecialtyMap, MandalCentroid
)
from apps.administration.models import SystemConfig

logger = logging.getLogger('dhrs.finder')

TIER_ORDER = {'SC': 1, 'PHC': 2, 'CHC': 3, 'AH': 4, 'DH': 5, 'TH': 6}
MAX_RESULTS = 5
EXPAND_THRESHOLD = 3   # Expand to neighbouring districts if < 3 in-district results


class FinderResult:
    """Value object returned for each matched facility."""
    __slots__ = [
        'facility', 'distance_km', 'available_beds', 'last_updated',
        'is_stale', 'is_at_capacity', 'outside_district',
        'matched_specialties', 'stale_level'
    ]

    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    @property
    def stale_level(self):
        if self.last_updated is None:
            return 'RED'
        age_hours = (timezone.now() - self.last_updated).total_seconds() / 3600
        if age_hours < 12:
            return 'GREEN'
        elif age_hours < 24:
            return 'YELLOW'
        elif age_hours < 48:
            return 'ORANGE'
        return 'RED'


class FacilityFinderEngine:

    def __init__(self, referring_facility: Facility,
                 patient_mandal: str, patient_district: str,
                 condition_label: str, icd10_code: str, urgency: str):
        self.referring_facility = referring_facility
        self.patient_mandal     = patient_mandal
        self.patient_district   = patient_district
        self.condition_label    = condition_label
        self.icd10_code         = icd10_code.upper() if icd10_code else ''
        self.urgency            = urgency
        self.stale_hours        = int(SystemConfig.get('BED_STALE_THRESHOLD_HOURS', 12))

    def execute(self) -> tuple[list[FinderResult], str]:
        """
        Main entry point.
        Returns: (results_list, status_code)
        status_code: 'OK' | 'NO_SPECIALTY_MAPPING' | 'NO_RESULTS'
        """
        patient_point = self._get_patient_point()
        if not patient_point:
            logger.warning('No centroid found for mandal=%s district=%s',
                           self.patient_mandal, self.patient_district)
            patient_point = Point(
                self.referring_facility.longitude,
                self.referring_facility.latitude,
                srid=4326
            )

        specialty_ids = self._resolve_specialties()
        if not specialty_ids:
            return [], 'NO_SPECIALTY_MAPPING'

        # In-district results
        results = self._query(specialty_ids, patient_point,
                              district=self.patient_district)

        # Expand if needed
        if len(results) < EXPAND_THRESHOLD:
            neighbours = self._get_neighbouring_districts()
            if neighbours:
                extra = self._query(specialty_ids, patient_point,
                                    districts=neighbours,
                                    exclude_district=self.patient_district,
                                    mark_outside=True)
                results = results + extra

        if not results:
            return [], 'NO_RESULTS'

        return results[:MAX_RESULTS], 'OK'

    def _get_patient_point(self) -> Point | None:
        try:
            centroid = MandalCentroid.objects.get(
                mandal__iexact=self.patient_mandal,
                district__iexact=self.patient_district
            )
            return centroid.centroid
        except MandalCentroid.DoesNotExist:
            return None

    def _resolve_specialties(self) -> list:
        """Map condition label + ICD-10 to specialty IDs, ordered by priority."""
        from django.db.models import Q
        q = Q(is_active=True)
        if self.condition_label:
            q &= Q(condition_label__icontains=self.condition_label)
        if self.icd10_code:
            q |= Q(icd10_range__icontains=self.icd10_code[:3])  # Chapter match

        return list(
            ConditionSpecialtyMap.objects
            .filter(q)
            .order_by('priority_order')
            .values_list('specialty_id', flat=True)
            .distinct()
        )

    def _query(self, specialty_ids: list, patient_point: Point,
               district: str = None, districts: list = None,
               exclude_district: str = None,
               mark_outside: bool = False) -> list[FinderResult]:
        """
        Queries facilities filtered by specialty, tier, district, bed status.
        Returns FinderResult list sorted by (distance, available_beds desc).
        """
        stale_cutoff = timezone.now() - timedelta(hours=self.stale_hours)
        referring_tier_level = TIER_ORDER[self.referring_facility.tier]
        eligible_tiers = [t for t, v in TIER_ORDER.items() if v > referring_tier_level]

        # Latest availability per facility via subquery
        latest_avail_subq = FacilityAvailability.objects.filter(
            facility=OuterRef('pk')
        ).order_by('-updated_at').values('occupied_beds', 'updated_at')[:1]

        qs = Facility.objects.filter(
            is_active=True,
            tier__in=eligible_tiers,
            facility_specialties__specialty_id__in=specialty_ids,
            facility_specialties__is_active=True,
        ).distinct()

        if district:
            qs = qs.filter(district__iexact=district)
        if districts:
            qs = qs.filter(district__in=districts)
        if exclude_district:
            qs = qs.exclude(district__iexact=exclude_district)

        qs = qs.annotate(
            dist_km=Distance('gps_location', patient_point) / 1000,
            latest_occupied=Subquery(latest_avail_subq.values('occupied_beds')),
            latest_updated=Subquery(latest_avail_subq.values('updated_at')),
        ).order_by('dist_km')[:20]   # Fetch top 20 by distance for post-filtering

        results = []
        for f in qs:
            occupied   = f.latest_occupied
            updated_at = f.latest_updated
            avail      = max(0, f.total_beds - occupied) if occupied is not None else None
            is_stale   = (updated_at is None or updated_at < stale_cutoff)
            at_capacity = (avail is not None and avail == 0)

            # Skip zero-bed facilities for non-emergency (only if data is fresh)
            if self.urgency != 'Emergency' and at_capacity and not is_stale:
                continue

            results.append(FinderResult(
                facility         = f,
                distance_km      = round(float(f.dist_km), 1),
                available_beds   = avail,
                last_updated     = updated_at,
                is_stale         = is_stale,
                is_at_capacity   = at_capacity,
                outside_district = mark_outside,
                matched_specialties = list(
                    f.facility_specialties
                    .filter(specialty_id__in=specialty_ids, is_active=True)
                    .values_list('specialty__specialty_name', flat=True)
                ),
            ))

        # Sort: distance asc; available beds desc (None treated as 0)
        results.sort(key=lambda r: (r.distance_km, -(r.available_beds or 0)))
        return results

    def _get_neighbouring_districts(self) -> list:
        """
        Returns neighbouring districts for the patient's district.
        Uses the NeighbouringDistrict reference table.
        If not configured, returns empty list (Finder stays within district).
        """
        from apps.facilities.models import NeighbouringDistrict
        return list(
            NeighbouringDistrict.objects
            .filter(district__iexact=self.patient_district)
            .values_list('neighbour_district', flat=True)
        )
```

---

## 4. Module: Patient

### 4.1 Models

```python
# apps/patients/models.py

import uuid
from django.db import models
from django.utils import timezone


class Patient(models.Model):
    SEX_CHOICES = [('Male','Male'), ('Female','Female'), ('Other','Other')]

    patient_id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name            = models.CharField(max_length=100)
    date_of_birth        = models.DateField()
    sex                  = models.CharField(max_length=10, choices=SEX_CHOICES)
    village              = models.CharField(max_length=100)
    mandal               = models.CharField(max_length=100)
    district             = models.CharField(max_length=100)
    mobile_primary_hash  = models.CharField(max_length=64, unique=True)
    mobile_alt_hash      = models.CharField(max_length=64, null=True, blank=True)
    mobile_primary_masked= models.CharField(max_length=15)
    aadhaar_encrypted    = models.BinaryField(null=True, blank=True)
    abha_id              = models.CharField(max_length=17, null=True, blank=True)
    created_by           = models.ForeignKey('auth_users.DHRSUser',
                                              on_delete=models.PROTECT,
                                              related_name='registered_patients')
    created_at           = models.DateTimeField(default=timezone.now)
    updated_by           = models.ForeignKey('auth_users.DHRSUser',
                                              on_delete=models.PROTECT,
                                              null=True, blank=True,
                                              related_name='updated_patients')
    updated_at           = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'patient'
        indexes = [
            models.Index(fields=['mobile_primary_hash']),
            models.Index(fields=['district', 'mandal']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.mobile_primary_masked})"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
```

### 4.2 Services

```python
# apps/patients/services.py

import hashlib, logging
from django.utils import timezone
from .models import Patient
from apps.auth_users.services import OTPService
from apps.administration.encryption import encrypt_aadhaar

logger = logging.getLogger('dhrs.patients')


class PatientService:

    @staticmethod
    def register(full_name: str, dob, sex: str, village: str, mandal: str,
                 district: str, mobile_primary: str, mobile_alt: str = None,
                 aadhaar: str = None, created_by=None) -> Patient:
        """
        Creates a new patient. Hashes mobile numbers; encrypts Aadhaar.
        Raises DuplicatePatientError if primary mobile is already registered.
        """
        primary_hash  = hashlib.sha256(mobile_primary.encode()).hexdigest()
        primary_masked = f"{mobile_primary[:2]}XXXXX{mobile_primary[-3:]}"

        if Patient.objects.filter(mobile_primary_hash=primary_hash).exists():
            raise DuplicatePatientError(
                "A patient with this mobile number is already registered.")

        alt_hash = (hashlib.sha256(mobile_alt.encode()).hexdigest()
                    if mobile_alt else None)

        aadhaar_enc = encrypt_aadhaar(aadhaar) if aadhaar else None

        patient = Patient.objects.create(
            full_name=full_name,
            date_of_birth=dob,
            sex=sex,
            village=village,
            mandal=mandal,
            district=district,
            mobile_primary_hash=primary_hash,
            mobile_alt_hash=alt_hash,
            mobile_primary_masked=primary_masked,
            aadhaar_encrypted=aadhaar_enc,
            created_by=created_by,
        )
        logger.info('Patient registered: id=%s by=%s', str(patient.patient_id),
                    str(created_by.user_id))
        return patient

    @staticmethod
    def search(query: str) -> list:
        """
        Search by mobile hash (exact) or full-text name search.
        Returns list of Patient objects (max 10).
        """
        from django.db.models import Q
        from django.contrib.postgres.search import SearchVector, SearchQuery

        mobile_hash = hashlib.sha256(query.encode()).hexdigest() if query.isdigit() else None

        if mobile_hash:
            return list(Patient.objects.filter(mobile_primary_hash=mobile_hash)[:5])

        # Full-text name search
        search_query = SearchQuery(query, config='simple')
        return list(
            Patient.objects.annotate(
                search=SearchVector('full_name', config='simple')
            ).filter(search=search_query)[:10]
        )


class DuplicatePatientError(Exception): pass
```

---

## 5. Module: Referral

### 5.1 Models

```python
# apps/referrals/models.py

import uuid
from django.db import models
from django.utils import timezone


REASON_CHOICES = [
    ('No_specialist',    'No specialist available at referring facility'),
    ('No_equipment',     'Required equipment not available'),
    ('No_beds',          'No beds available'),
    ('Higher_care',      'Needs higher level of care'),
    ('Patient_request',  'Patient/family request'),
    ('Other',            'Other reason'),
]

STATUS_CHOICES = [
    ('CREATED',           'Created'),
    ('ACKNOWLEDGED',      'Acknowledged'),
    ('ACCEPTED',          'Accepted'),
    ('PATIENT_ARRIVED',   'Patient Arrived'),
    ('OUTCOME_RECORDED',  'Outcome Recorded'),
    ('DEFERRED',          'Deferred'),
    ('REDIRECTED',        'Redirected'),
    ('CANCELLED',         'Cancelled'),
    ('EXPIRED',           'Expired'),
]

URGENCY_CHOICES = [
    ('Routine',   'Routine'),
    ('Urgent',    'Urgent'),
    ('Emergency', 'Emergency'),
]


class Referral(models.Model):
    referral_id                = models.CharField(max_length=30, primary_key=True)
    patient                    = models.ForeignKey('patients.Patient',
                                                    on_delete=models.PROTECT,
                                                    related_name='referrals')
    referring_facility         = models.ForeignKey('facilities.Facility',
                                                    on_delete=models.PROTECT,
                                                    related_name='outgoing_referrals')
    referring_user             = models.ForeignKey('auth_users.DHRSUser',
                                                    on_delete=models.PROTECT,
                                                    related_name='created_referrals')
    receiving_facility         = models.ForeignKey('facilities.Facility',
                                                    on_delete=models.PROTECT,
                                                    related_name='incoming_referrals')
    required_specialty         = models.ForeignKey('facilities.Specialty',
                                                    on_delete=models.PROTECT)
    urgency                    = models.CharField(max_length=10, choices=URGENCY_CHOICES)
    chief_complaint            = models.TextField()
    duration_of_complaint      = models.CharField(max_length=100)
    examination_findings       = models.TextField(blank=True)
    provisional_diagnosis_code = models.CharField(max_length=10, blank=True)
    provisional_diagnosis_text = models.CharField(max_length=500)
    reason_for_referral        = models.CharField(max_length=50, choices=REASON_CHOICES)
    reason_other_text          = models.TextField(blank=True)
    override_reason            = models.TextField(blank=True)
    teleconsult_notes          = models.TextField(blank=True)
    current_status             = models.CharField(max_length=20, choices=STATUS_CHOICES,
                                                   default='CREATED')
    offline_temp_id            = models.CharField(max_length=50, blank=True)
    pdf_object_key             = models.CharField(max_length=300, blank=True)
    created_at                 = models.DateTimeField(default=timezone.now)
    updated_at                 = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'referral'
        indexes = [
            models.Index(fields=['receiving_facility', 'current_status']),
            models.Index(fields=['referring_facility', '-created_at']),
            models.Index(fields=['patient']),
            models.Index(fields=['urgency', 'current_status']),
        ]

    def __str__(self):
        return f"{self.referral_id} ({self.current_status})"


class ReferralStatusLog(models.Model):
    log_id             = models.BigAutoField(primary_key=True)
    referral           = models.ForeignKey(Referral, on_delete=models.PROTECT,
                                            related_name='status_logs')
    status             = models.CharField(max_length=20, choices=STATUS_CHOICES)
    changed_by_user    = models.ForeignKey('auth_users.DHRSUser',
                                            on_delete=models.PROTECT,
                                            null=True, blank=True)
    changed_by_system  = models.BooleanField(default=False)
    changed_at         = models.DateTimeField(default=timezone.now)
    notes              = models.TextField(blank=True)

    class Meta:
        db_table = 'referral_status_log'
        indexes = [models.Index(fields=['referral', '-changed_at'])]


class ReferralOutcome(models.Model):
    OUTCOME_CHOICES = [
        ('Admitted',     'Admitted'),
        ('Treated_OPD',  'Treated (OPD)'),
        ('Transferred',  'Transferred to another facility'),
        ('Absconded',    'Patient absconded'),
        ('Deceased',     'Deceased'),
    ]
    referral              = models.OneToOneField(Referral, on_delete=models.PROTECT,
                                                  primary_key=True,
                                                  related_name='outcome')
    confirmed_diagnosis   = models.CharField(max_length=500)
    treatment_summary     = models.TextField()
    outcome_type          = models.CharField(max_length=20, choices=OUTCOME_CHOICES)
    discharge_date        = models.DateField(null=True, blank=True)
    recorded_by           = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT)
    recorded_at           = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'referral_outcome'


class ReferralAttachment(models.Model):
    attachment_id  = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    referral       = models.ForeignKey(Referral, on_delete=models.PROTECT,
                                        related_name='attachments')
    object_key     = models.CharField(max_length=300)
    file_name      = models.CharField(max_length=255)
    mime_type      = models.CharField(max_length=100)
    file_size      = models.PositiveIntegerField()
    uploaded_by    = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT)
    uploaded_at    = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'referral_attachment'
```

### 5.2 Services: State Machine and Referral Creation

```python
# apps/referrals/services.py

import logging
from django.db import transaction
from django.utils import timezone
from .models import Referral, ReferralStatusLog, ReferralOutcome

logger = logging.getLogger('dhrs.referrals')

ALLOWED_TRANSITIONS = {
    'CREATED':          {'ACKNOWLEDGED', 'CANCELLED'},
    'ACKNOWLEDGED':     {'ACCEPTED', 'DEFERRED', 'REDIRECTED', 'CANCELLED'},
    'ACCEPTED':         {'PATIENT_ARRIVED', 'CANCELLED', 'EXPIRED'},
    'PATIENT_ARRIVED':  {'OUTCOME_RECORDED'},
    'OUTCOME_RECORDED': set(),
    'DEFERRED':         set(),
    'REDIRECTED':       set(),
    'CANCELLED':        set(),
    'EXPIRED':          set(),
}

# Who can trigger which transitions
ROLE_TRANSITION_MAP = {
    'ACKNOWLEDGED':     {'SPEC', 'SUPT', 'COUNTER'},
    'ACCEPTED':         {'SPEC', 'SUPT'},
    'DEFERRED':         {'SPEC', 'SUPT'},
    'REDIRECTED':       {'SPEC', 'SUPT'},
    'PATIENT_ARRIVED':  {'COUNTER', 'SPEC', 'SUPT'},
    'OUTCOME_RECORDED': {'SPEC'},
    'CANCELLED':        {'ASHA', 'MO', 'SADMIN'},  # Only referring side
    'EXPIRED':          None,  # System only
}


class InvalidTransitionError(Exception): pass
class UnauthorisedTransitionError(Exception): pass


class ReferralService:

    @staticmethod
    def generate_id(facility_short_code: str) -> str:
        from .models import ReferralSequence
        year = timezone.now().year
        with transaction.atomic():
            seq, _ = ReferralSequence.objects.select_for_update().get_or_create(
                facility_short_code=facility_short_code,
                year=year,
                defaults={'last_sequence': 0}
            )
            seq.last_sequence += 1
            seq.save(update_fields=['last_sequence'])
        return f"TS-{facility_short_code}-{year}-{seq.last_sequence:08d}"

    @classmethod
    @transaction.atomic
    def create_referral(cls, patient, referring_facility, referring_user,
                        receiving_facility, required_specialty, urgency,
                        chief_complaint, duration, examination_findings,
                        diag_code, diag_text, reason, reason_other='',
                        override_reason='', teleconsult_notes='',
                        offline_temp_id='') -> Referral:
        referral_id = cls.generate_id(referring_facility.short_code)

        referral = Referral.objects.create(
            referral_id=referral_id,
            patient=patient,
            referring_facility=referring_facility,
            referring_user=referring_user,
            receiving_facility=receiving_facility,
            required_specialty=required_specialty,
            urgency=urgency,
            chief_complaint=chief_complaint,
            duration_of_complaint=duration,
            examination_findings=examination_findings,
            provisional_diagnosis_code=diag_code,
            provisional_diagnosis_text=diag_text,
            reason_for_referral=reason,
            reason_other_text=reason_other,
            override_reason=override_reason,
            teleconsult_notes=teleconsult_notes,
            offline_temp_id=offline_temp_id,
            current_status='CREATED',
        )

        ReferralStatusLog.objects.create(
            referral=referral,
            status='CREATED',
            changed_by_user=referring_user,
        )

        # Dispatch events asynchronously
        from apps.notifications.events import dispatch_referral_event
        dispatch_referral_event('CREATED', referral)

        # Queue PDF generation
        from apps.referrals.tasks import generate_referral_pdf
        generate_referral_pdf.delay(referral_id)

        logger.info('Referral created: id=%s urgency=%s', referral_id, urgency)
        return referral

    @classmethod
    @transaction.atomic
    def transition(cls, referral: Referral, new_status: str,
                   changed_by_user=None, changed_by_system=False,
                   notes: str = '') -> Referral:
        current = referral.current_status

        # Guard: valid transition?
        if new_status not in ALLOWED_TRANSITIONS.get(current, set()):
            raise InvalidTransitionError(
                f"Transition {current} → {new_status} is not permitted."
            )

        # Guard: authorised role? (skip for system-triggered)
        if not changed_by_system and changed_by_user:
            allowed_roles = ROLE_TRANSITION_MAP.get(new_status)
            if allowed_roles and changed_by_user.role not in allowed_roles:
                raise UnauthorisedTransitionError(
                    f"Role {changed_by_user.role} cannot set status to {new_status}."
                )

        referral.current_status = new_status
        referral.save(update_fields=['current_status', 'updated_at'])

        ReferralStatusLog.objects.create(
            referral=referral,
            status=new_status,
            changed_by_user=changed_by_user,
            changed_by_system=changed_by_system,
            notes=notes,
        )

        from apps.notifications.events import dispatch_referral_event
        dispatch_referral_event(new_status, referral)

        logger.info('Referral %s → %s by %s', referral.referral_id, new_status,
                    str(changed_by_user.user_id) if changed_by_user else 'system')
        return referral

    @staticmethod
    def record_outcome(referral: Referral, confirmed_diagnosis: str,
                       treatment_summary: str, outcome_type: str,
                       discharge_date=None, recorded_by=None) -> ReferralOutcome:
        with transaction.atomic():
            outcome = ReferralOutcome.objects.create(
                referral=referral,
                confirmed_diagnosis=confirmed_diagnosis,
                treatment_summary=treatment_summary,
                outcome_type=outcome_type,
                discharge_date=discharge_date,
                recorded_by=recorded_by,
            )
            ReferralService.transition(
                referral, 'OUTCOME_RECORDED',
                changed_by_user=recorded_by,
                notes=f"Outcome: {outcome_type}"
            )
        return outcome
```

### 5.3 PDF Generator

```python
# apps/referrals/pdf.py

import io, qrcode, logging
from django.template.loader import render_to_string
from weasyprint import HTML, CSS
from django.conf import settings
import boto3

logger = logging.getLogger('dhrs.pdf')


class ReferralPDFGenerator:

    def __init__(self, referral):
        self.referral = referral

    def generate_and_store(self) -> str:
        """
        Renders PDF and uploads to object store.
        Returns the object_key.
        """
        pdf_bytes = self._render_pdf()
        object_key = f"referral-pdfs/{self.referral.referral_id}.pdf"
        self._upload(object_key, pdf_bytes)
        return object_key

    def _render_pdf(self) -> bytes:
        qr_data_uri = self._make_qr_data_uri()

        html_string = render_to_string('pdf/referral_slip.html', {
            'referral':     self.referral,
            'patient':      self.referral.patient,
            'ref_facility': self.referral.referring_facility,
            'rcv_facility': self.referral.receiving_facility,
            'specialty':    self.referral.required_specialty,
            'outcome':      getattr(self.referral, 'outcome', None),
            'status_logs':  self.referral.status_logs.order_by('changed_at'),
            'qr_data_uri':  qr_data_uri,
        })

        font_css = CSS(filename=str(
            settings.BASE_DIR / 'static/fonts/noto_sans_telugu.css'
        ))
        pdf_bytes = HTML(string=html_string,
                         base_url=str(settings.BASE_DIR)).write_pdf(
            stylesheets=[font_css]
        )
        return pdf_bytes

    def _make_qr_data_uri(self) -> str:
        """QR encodes Referral ID; returns base64 PNG data URI."""
        qr = qrcode.QRCode(version=1, box_size=6, border=2)
        qr.add_data(self.referral.referral_id)
        qr.make(fit=True)
        img = qr.make_image(fill_color='black', back_color='white')
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        import base64
        return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"

    def _upload(self, object_key: str, pdf_bytes: bytes):
        s3 = boto3.client('s3',
                          endpoint_url=settings.AWS_S3_ENDPOINT_URL,
                          aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                          aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY)
        s3.put_object(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME,
            Key=object_key,
            Body=pdf_bytes,
            ContentType='application/pdf',
            ServerSideEncryption='AES256',
        )
        logger.info('PDF stored: key=%s', object_key)
```

---

## 6. Module: SMS

### 6.1 Models

```python
# apps/sms/models.py

from django.db import models
from django.utils import timezone

SMS_TYPE_CHOICES = [
    ('PATIENT_REFERRAL',   'Patient Referral Notification'),
    ('OTP',                'OTP Message'),
    ('DHO_ESCALATION',     'DHO Escalation Alert'),
    ('STALE_DATA_DIGEST',  'Stale Bed Data Digest'),
    ('FACILITY_ALERT',     'Facility Alert'),
]

class SMSLog(models.Model):
    log_id             = models.BigAutoField(primary_key=True)
    referral_id        = models.CharField(max_length=30, null=True, blank=True)
    sms_type           = models.CharField(max_length=30, choices=SMS_TYPE_CHOICES)
    recipient_masked   = models.CharField(max_length=15)
    message_body       = models.TextField()
    template_id        = models.CharField(max_length=50, blank=True)
    gateway_message_id = models.CharField(max_length=100, blank=True)
    status             = models.CharField(max_length=10,
                                           choices=[('Sent','Sent'),
                                                    ('Failed','Failed'),
                                                    ('Pending','Pending')])
    dispatched_at      = models.DateTimeField(null=True, blank=True)
    created_at         = models.DateTimeField(default=timezone.now)
    retry_count        = models.SmallIntegerField(default=0)

    class Meta:
        db_table = 'sms_log'
        indexes = [
            models.Index(fields=['referral_id']),
            models.Index(fields=['status', '-created_at']),
        ]
```

### 6.2 Services

```python
# apps/sms/services.py

import requests, logging
from django.conf import settings
from .models import SMSLog

logger = logging.getLogger('dhrs.sms')

PATIENT_SMS_TEMPLATE_ID = settings.SMS_TEMPLATE_PATIENT_REFERRAL
OTP_SMS_TEMPLATE_ID     = settings.SMS_TEMPLATE_OTP


class SMSGatewayClient:
    BASE_URL  = settings.SMS_GATEWAY_URL
    API_KEY   = settings.SMS_GATEWAY_API_KEY
    SENDER_ID = settings.SMS_SENDER_ID

    def send(self, to: str, body: str, template_id: str = '') -> dict:
        payload = {
            'apikey':      self.API_KEY,
            'sender':      self.SENDER_ID,
            'to':          f'+91{to}',
            'message':     body,
            'unicode':     '1',
            'template_id': template_id,
        }
        try:
            resp = requests.post(f'{self.BASE_URL}/send/',
                                  json=payload, timeout=(5, 10))
            resp.raise_for_status()
            data = resp.json()
            return {
                'accepted':          data.get('status') == 'success',
                'gateway_message_id': data.get('message_id', ''),
            }
        except requests.Timeout:
            logger.error('SMS gateway timeout to=%s...', to[-4:])
            return {'accepted': False, 'gateway_message_id': ''}
        except requests.RequestException as e:
            logger.error('SMS gateway error: %s', str(e))
            return {'accepted': False, 'gateway_message_id': ''}


class SMSTemplateService:

    @staticmethod
    def build_patient_referral_sms(referral) -> str:
        f  = referral.receiving_facility
        r  = referral
        p  = referral.patient
        te = (
            f"ప్రియమైన {p.full_name},\n"
            f"రెఫెరల్ ID: {r.referral_id}\n"
            f"ఆసుపత్రి: {f.facility_name}\n"
            f"విభాగం: {r.required_specialty.specialty_name}\n"
            f"చిరునామా: {f.address[:80]}\n"
            f"ఫోన్: {f.contact_number}"
        )
        en = (
            f"Dear {p.full_name}, Ref: {r.referral_id}. "
            f"Hospital: {f.facility_name}. Dept: {r.required_specialty.specialty_name}. "
            f"Addr: {f.address[:60]}. Ph: {f.contact_number}. "
            f"Urgency: {r.urgency}. Govt of Telangana-DHRS"
        )
        return f"{te}\n---\n{en}"

    @staticmethod
    def build_otp_sms(otp: str, user_name: str) -> str:
        return (
            f"DHRS: {user_name}, మీ OTP: {otp}. "
            f"ఇది 5 నిమిషాలు మాత్రమే చెల్లుబాటు అవుతుంది. "
            f"Your DHRS OTP is {otp}. Valid for 5 minutes. "
            f"Do not share. Govt of Telangana-DHRS"
        )
```

---

## 7. Module: Notifications

### 7.1 Models

```python
# apps/notifications/models.py

import uuid
from django.db import models
from django.utils import timezone

NOTIFICATION_TYPE_CHOICES = [
    ('NEW_REFERRAL',       'New Incoming Referral'),
    ('REFERRAL_ACCEPTED',  'Referral Accepted'),
    ('REFERRAL_DEFERRED',  'Referral Deferred'),
    ('REFERRAL_REDIRECTED','Referral Redirected'),
    ('REFERRAL_CANCELLED', 'Referral Cancelled'),
    ('REFERRAL_EXPIRED',   'Referral Expired'),
    ('PATIENT_ARRIVED',    'Patient Arrived'),
    ('OUTCOME_RECORDED',   'Outcome Recorded'),
    ('ESCALATION',         'Escalation Alert'),
    ('STALE_BED_DATA',     'Stale Bed Data Warning'),
]


class Notification(models.Model):
    notification_id   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user              = models.ForeignKey('auth_users.DHRSUser', on_delete=models.CASCADE,
                                           related_name='notifications')
    referral_id       = models.CharField(max_length=30, blank=True)
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPE_CHOICES)
    message           = models.CharField(max_length=500)
    is_read           = models.BooleanField(default=False)
    created_at        = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
        ]
```

### 7.2 Event Dispatcher

```python
# apps/notifications/events.py

import logging
from apps.auth_users.models import DHRSUser

logger = logging.getLogger('dhrs.notifications')

# Maps referral status → which roles at which facility get notified
EVENT_DISPATCH_RULES = {
    'CREATED': {
        'facility': 'receiving',
        'roles':    {'SPEC', 'SUPT', 'COUNTER'},
        'message_tpl': "New referral {ref_id} ({urgency}) from {from_fac}. Patient: {patient}.",
    },
    'ACKNOWLEDGED': {
        'facility': 'referring',
        'roles':    {'MO', 'ASHA'},
        'message_tpl': "Referral {ref_id} acknowledged by {recv_fac}.",
    },
    'ACCEPTED': {
        'facility': 'referring',
        'roles':    {'MO', 'ASHA'},
        'message_tpl': "Referral {ref_id} accepted by {recv_fac}. Patient may proceed.",
    },
    'PATIENT_ARRIVED': {
        'facility': 'referring',
        'roles':    {'MO'},
        'message_tpl': "Patient arrived at {recv_fac} for referral {ref_id}.",
    },
    'OUTCOME_RECORDED': {
        'facility': 'referring',
        'roles':    {'MO'},
        'message_tpl': "Outcome recorded for referral {ref_id}.",
    },
    'DEFERRED': {
        'facility': 'referring',
        'roles':    {'MO', 'ASHA'},
        'message_tpl': "Referral {ref_id} deferred by {recv_fac}. Please follow up.",
    },
    'REDIRECTED': {
        'facility': 'referring',
        'roles':    {'MO', 'ASHA'},
        'message_tpl': "Referral {ref_id} redirected by {recv_fac}. New action required.",
    },
    'CANCELLED': {
        'facility': 'receiving',
        'roles':    {'SPEC', 'SUPT'},
        'message_tpl': "Referral {ref_id} cancelled by referring facility.",
    },
}


def dispatch_referral_event(event_type: str, referral):
    """Creates in-app notifications and schedules escalation if needed."""
    rule = EVENT_DISPATCH_RULES.get(event_type)
    if not rule:
        return

    facility = (referral.receiving_facility
                if rule['facility'] == 'receiving'
                else referral.referring_facility)

    message = rule['message_tpl'].format(
        ref_id=referral.referral_id,
        urgency=referral.urgency,
        from_fac=referral.referring_facility.facility_name,
        recv_fac=referral.receiving_facility.facility_name,
        patient=referral.patient.full_name,
    )

    recipients = DHRSUser.objects.filter(
        facility=facility,
        role__in=rule['roles'],
        is_active=True,
    )

    from .models import Notification
    notifications = [
        Notification(
            user=user,
            referral_id=referral.referral_id,
            notification_type=event_type,
            message=message,
        )
        for user in recipients
    ]
    Notification.objects.bulk_create(notifications)

    # Schedule escalation for new emergency referrals
    if event_type == 'CREATED' and referral.urgency == 'Emergency':
        from apps.referrals.tasks import check_referral_escalation
        check_referral_escalation.apply_async(
            args=[referral.referral_id, 'emergency_15min'],
            countdown=900    # 15 minutes
        )
    elif event_type == 'CREATED' and referral.urgency in ('Urgent', 'Routine'):
        from apps.referrals.tasks import check_referral_escalation
        check_referral_escalation.apply_async(
            args=[referral.referral_id, 'standard_1hr'],
            countdown=3600   # 1 hour
        )

    logger.debug('Dispatched %s notifications for event=%s referral=%s',
                 len(notifications), event_type, referral.referral_id)
```

---

## 8. Module: Ambulance

### 8.1 Models

```python
# apps/ambulance/models.py

import uuid
from django.db import models
from django.utils import timezone

class AmbulanceRequest(models.Model):
    STATUS_CHOICES = [
        ('REQUESTED',   'Requested'),
        ('DISPATCHED',  'Dispatched'),
        ('EN_ROUTE',    'En Route'),
        ('ARRIVED',     'Arrived at Scene'),
        ('CONVEYING',   'Conveying Patient'),
        ('COMPLETED',   'Completed'),
        ('CANCELLED',   'Cancelled'),
        ('FAILED',      'Dispatch Failed'),
    ]

    request_id       = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    referral         = models.ForeignKey('referrals.Referral', on_delete=models.PROTECT,
                                          related_name='ambulance_requests')
    dispatch_id      = models.CharField(max_length=100, blank=True)
    status           = models.CharField(max_length=15, choices=STATUS_CHOICES,
                                         default='REQUESTED')
    requested_by     = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT)
    requested_at     = models.DateTimeField(default=timezone.now)
    last_callback_at = models.DateTimeField(null=True, blank=True)
    callback_payload = models.JSONField(null=True, blank=True)   # Raw 108 webhook data

    class Meta:
        db_table = 'ambulance_request'
```

### 8.2 Services

```python
# apps/ambulance/services.py

import hmac, hashlib, logging, requests
from django.conf import settings
from .models import AmbulanceRequest

logger = logging.getLogger('dhrs.ambulance')

AMBULANCE_STATUS_MAP = {
    'DISPATCHED':  'DISPATCHED',
    'ARRIVED':     'ARRIVED',
    'COMPLETED':   'COMPLETED',
    'CANCELLED':   'CANCELLED',
}


class AmbulanceAPIClient:
    BASE_URL = settings.AMBULANCE_API_URL
    API_KEY  = settings.AMBULANCE_API_KEY

    def request_dispatch(self, referral) -> dict:
        ref_fac = referral.referring_facility
        rcv_fac = referral.receiving_facility
        payload = {
            'referral_id':    referral.referral_id,
            'patient_name':   referral.patient.full_name,
            'pickup':   {
                'latitude':   ref_fac.latitude,
                'longitude':  ref_fac.longitude,
                'address':    ref_fac.address,
                'contact':    ref_fac.contact_number,
            },
            'destination': {
                'latitude':   rcv_fac.latitude,
                'longitude':  rcv_fac.longitude,
                'address':    rcv_fac.address,
            },
            'urgency': referral.urgency,
        }
        try:
            resp = requests.post(
                f'{self.BASE_URL}/dispatch/',
                json=payload,
                headers={'Authorization': f'Bearer {self.API_KEY}'},
                timeout=(10, 20)
            )
            resp.raise_for_status()
            return {'success': True, 'dispatch_id': resp.json().get('dispatch_id', '')}
        except Exception as e:
            logger.error('108 dispatch failed: %s', str(e))
            return {'success': False, 'dispatch_id': ''}


def verify_webhook_hmac(request_body: bytes, received_signature: str) -> bool:
    expected = hmac.new(
        settings.AMBULANCE_WEBHOOK_SECRET.encode(),
        request_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, received_signature)
```

---

## 9. Module: Analytics

### 9.1 Query Layer

```python
# apps/analytics/queries.py

from django.db import models
from django.db.models import Count, Q, Avg, F, DurationField, ExpressionWrapper
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta
from apps.referrals.models import Referral, ReferralStatusLog


class ReferralAnalyticsQuery:

    @staticmethod
    def facility_summary(facility_id: str, days: int = 30) -> dict:
        """For MO/SUPT dashboard."""
        since = timezone.now() - timedelta(days=days)
        qs = Referral.objects.filter(
            referring_facility_id=facility_id,
            created_at__gte=since
        )
        return {
            'total':     qs.count(),
            'by_status': dict(
                qs.values('current_status')
                  .annotate(n=Count('referral_id'))
                  .values_list('current_status', 'n')
            ),
            'by_urgency': dict(
                qs.values('urgency')
                  .annotate(n=Count('referral_id'))
                  .values_list('urgency', 'n')
            ),
        }

    @staticmethod
    def district_summary(district: str, days: int = 30) -> dict:
        """For DHO dashboard. Uses read replica hint."""
        since = timezone.now() - timedelta(days=days)
        qs = Referral.objects.using('replica').filter(
            referring_facility__district=district,
            created_at__gte=since
        )
        return {
            'total':              qs.count(),
            'outcome_recorded':   qs.filter(current_status='OUTCOME_RECORDED').count(),
            'pending':            qs.filter(
                current_status__in=['CREATED', 'ACKNOWLEDGED', 'ACCEPTED']
            ).count(),
            'by_receiving_facility': list(
                qs.values('receiving_facility__facility_name')
                  .annotate(n=Count('referral_id'))
                  .order_by('-n')[:10]
            ),
            'daily_trend': list(
                qs.annotate(date=TruncDate('created_at'))
                  .values('date')
                  .annotate(n=Count('referral_id'))
                  .order_by('date')
            ),
        }

    @staticmethod
    def avg_acknowledgement_time_hours(facility_id: str, days: int = 30) -> float | None:
        """Average time from CREATED to ACKNOWLEDGED for a receiving facility."""
        since = timezone.now() - timedelta(days=days)
        created_log = ReferralStatusLog.objects.filter(
            referral__receiving_facility_id=facility_id,
            status='CREATED',
            changed_at__gte=since
        ).values('referral_id', 'changed_at')

        acked_log = ReferralStatusLog.objects.filter(
            referral__receiving_facility_id=facility_id,
            status='ACKNOWLEDGED',
        ).values('referral_id', 'changed_at')

        created_map = {r['referral_id']: r['changed_at'] for r in created_log}
        acked_map   = {r['referral_id']: r['changed_at'] for r in acked_log}

        durations = []
        for ref_id, ack_time in acked_map.items():
            if ref_id in created_map:
                delta = (ack_time - created_map[ref_id]).total_seconds() / 3600
                durations.append(delta)

        return round(sum(durations) / len(durations), 2) if durations else None
```

---

## 10. Module: Administration

### 10.1 Models

```python
# apps/administration/models.py

from django.db import models
from django.utils import timezone


class AuditLog(models.Model):
    log_id          = models.BigAutoField(primary_key=True)
    user_id         = models.UUIDField()
    user_role       = models.CharField(max_length=10)
    facility_id     = models.UUIDField(null=True)
    action_type     = models.CharField(max_length=50)
    target_type     = models.CharField(max_length=50, blank=True)
    target_id       = models.CharField(max_length=50, blank=True)
    ip_address_masked = models.CharField(max_length=20)
    logged_at       = models.DateTimeField(default=timezone.now)
    extra_context   = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'audit_log'
        indexes = [
            models.Index(fields=['user_id', '-logged_at']),
            models.Index(fields=['action_type', '-logged_at']),
            models.Index(fields=['-logged_at']),
        ]


class SystemConfig(models.Model):
    """SADMIN-editable system parameters. Cached in Redis."""
    key         = models.CharField(max_length=100, unique=True, primary_key=True)
    value       = models.CharField(max_length=500)
    description = models.CharField(max_length=500)
    updated_by  = models.UUIDField(null=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'system_config'

    @classmethod
    def get(cls, key: str, default=None):
        """Gets value from Redis cache; falls back to DB."""
        from django.core.cache import cache
        cache_key = f'sysconfig:{key}'
        val = cache.get(cache_key)
        if val is None:
            try:
                val = cls.objects.get(pk=key).value
                cache.set(cache_key, val, timeout=300)
            except cls.DoesNotExist:
                return default
        return val

    @classmethod
    def set(cls, key: str, value: str, updated_by):
        from django.core.cache import cache
        obj, _ = cls.objects.update_or_create(
            pk=key, defaults={'value': value, 'updated_by': updated_by}
        )
        cache.delete(f'sysconfig:{key}')
        return obj


class ImportLog(models.Model):
    STATUS_CHOICES = [
        ('SUCCESS',         'Success'),
        ('PARTIAL_FAILURE', 'Partial Failure'),
        ('FAILURE',         'Failure'),
    ]
    log_id         = models.BigAutoField(primary_key=True)
    import_type    = models.CharField(max_length=30)
    imported_by    = models.ForeignKey('auth_users.DHRSUser', on_delete=models.PROTECT)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES)
    rows_processed = models.IntegerField(default=0)
    rows_created   = models.IntegerField(default=0)
    rows_updated   = models.IntegerField(default=0)
    error_details  = models.TextField(null=True, blank=True)
    created_at     = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'import_log'
```

### 10.2 Encryption Utilities

```python
# apps/administration/encryption.py

import os, logging
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings

logger = logging.getLogger('dhrs.crypto')


def _get_key() -> bytes:
    key_hex = settings.AADHAAR_ENCRYPTION_KEY
    return bytes.fromhex(key_hex)


def encrypt_aadhaar(plaintext: str) -> bytes:
    """AES-256-GCM. Returns nonce (12 bytes) + ciphertext."""
    aesgcm = AESGCM(_get_key())
    nonce  = os.urandom(12)
    return nonce + aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)


def decrypt_aadhaar(blob: bytes) -> str:
    """Decrypts Aadhaar blob. Only call for display to authorised roles."""
    aesgcm = AESGCM(_get_key())
    nonce, ct = blob[:12], blob[12:]
    return aesgcm.decrypt(nonce, ct, None).decode('utf-8')


def mask_aadhaar(plain: str) -> str:
    return f"XXXX-XXXX-{plain[-4:]}"


def mask_mobile(mobile: str) -> str:
    return f"{mobile[:2]}XXXXX{mobile[-3:]}"
```

---

## 11. Cross-Cutting: RBAC Permission Matrix

| Action | ASHA | MO | SPEC | COUNTER | FDA | SUPT | DHO | SADMIN |
|--------|------|----|------|---------|-----|------|-----|--------|
| Use Facility Finder | ✓ | ✓ | — | — | — | — | — | ✓ |
| Register Patient | ✓ | ✓ | — | ✓ | — | — | — | ✓ |
| Edit Patient | — | ✓ | — | — | — | — | — | ✓ |
| Create Referral | ✓ | ✓ | — | — | — | — | — | — |
| Cancel Referral | ✓ | ✓ | — | — | — | — | — | ✓ |
| Acknowledge Referral | — | — | ✓ | ✓ | — | ✓ | — | — |
| Accept/Defer/Redirect Referral | — | — | ✓ | — | — | ✓ | — | — |
| Mark Patient Arrived | — | — | ✓ | ✓ | — | ✓ | — | — |
| Record Outcome | — | — | ✓ | — | — | — | — | — |
| Send Patient SMS | ✓ | ✓ | — | — | — | — | — | — |
| Request 108 Ambulance | ✓ | ✓ | — | — | — | — | — | — |
| Update Bed Count | — | — | — | — | ✓ | ✓ | — | — |
| Update Specialty Availability | — | — | — | — | ✓ | ✓ | — | — |
| Import Facility Data | — | — | — | — | ✓ | — | — | ✓ |
| View My Facility Dashboard | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| View Incoming Referrals | — | — | ✓ | ✓ | — | ✓ | — | ✓ |
| View District Dashboard | — | — | — | — | — | — | ✓ | ✓ |
| View State Dashboard | — | — | — | — | — | — | — | ✓ |
| Manage Users (CRUD) | — | — | — | — | — | SUPT¹ | DHO² | ✓ |
| Manage Facility Registry | — | — | — | — | — | — | — | ✓ |
| Edit System Config | — | — | — | — | — | — | — | ✓ |

¹ SUPT can create/deactivate ASHA, MO, COUNTER, FDA within own facility  
² DHO can create/deactivate SUPT within own district

### 11.1 Permission Enforcement Decorator

```python
# Usage pattern for views

@role_required('SPEC', 'SUPT')
def accept_referral(request, referral_id):
    referral = get_object_or_404(Referral, pk=referral_id,
                                  receiving_facility=request.dhrs_user.facility)
    # Scoping: receiving_facility filter ensures SPEC/SUPT can only act
    # on referrals AT THEIR OWN FACILITY
    ...
```

### 11.2 Facility Scoping Rules (Enforced in Every Query)

```python
# apps/referrals/views.py — example of facility scoping

@login_required
def incoming_referrals(request):
    user = request.dhrs_user
    role = user.role

    if role in ('SPEC', 'COUNTER', 'SUPT', 'FDA'):
        qs = Referral.objects.filter(receiving_facility=user.facility)
    elif role in ('ASHA', 'MO'):
        qs = Referral.objects.filter(referring_facility=user.facility)
    elif role == 'DHO':
        qs = Referral.objects.filter(
            referring_facility__district=user.district
        )
    elif role == 'SADMIN':
        qs = Referral.objects.all()
    else:
        qs = Referral.objects.none()

    # Never expose cross-facility data to facility-scoped roles
    return render(request, 'referrals/incoming.html', {'referrals': qs[:50]})
```

---

## 12. Cross-Cutting: Error Handling

### 12.1 Exception Hierarchy

```
DHRSBaseError
├── AuthenticationError
│   ├── OTPRateLimitError
│   ├── OTPInvalidError
│   ├── OTPExpiredError
│   └── OTPLockedError
├── AuthorisationError
│   ├── ForbiddenError
│   └── FacilityScopeError
├── ValidationError
│   ├── DuplicatePatientError
│   ├── DuplicateMobileError
│   └── InvalidTransitionError
├── IntegrationError
│   ├── SMSGatewayError
│   ├── AmbulanceAPIError
│   └── ObjectStorageError
└── DataError
    ├── ImportValidationError
    └── FinderNoMappingError
```

### 12.2 Global API Error Handler

```python
# apps/administration/exception_handler.py

from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response
import uuid, logging
from django.utils import timezone

logger = logging.getLogger('dhrs.errors')

ERROR_CODE_MAP = {
    'OTPRateLimitError':      ('OTP_RATE_LIMIT',  429),
    'OTPInvalidError':        ('OTP_INVALID',     401),
    'OTPExpiredError':        ('OTP_EXPIRED',     401),
    'OTPLockedError':         ('OTP_LOCKED',      401),
    'ForbiddenError':         ('FORBIDDEN',       403),
    'FacilityScopeError':     ('FACILITY_SCOPE',  403),
    'DuplicatePatientError':  ('DUPLICATE',       409),
    'InvalidTransitionError': ('INVALID_TRANSITION', 400),
}

def dhrs_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    request_id = str(uuid.uuid4())

    exc_name = type(exc).__name__
    if exc_name in ERROR_CODE_MAP:
        code, status = ERROR_CODE_MAP[exc_name]
        logger.warning('DHRS error: %s request_id=%s', exc_name, request_id)
        return Response({
            'status': 'error',
            'error': {'code': code, 'message': str(exc)},
            'meta': {'request_id': request_id,
                     'timestamp': timezone.now().isoformat()},
        }, status=status)

    if response:
        response.data = {
            'status': 'error',
            'error': {'code': 'VALIDATION_ERROR', 'detail': response.data},
            'meta': {'request_id': request_id,
                     'timestamp': timezone.now().isoformat()},
        }

    return response
```

---

## 13. Cross-Cutting: Audit Logging

### 13.1 Middleware Detail

```python
# apps/administration/middleware.py

import json, logging, uuid
from django.utils import timezone
from .models import AuditLog

logger = logging.getLogger('dhrs.audit')

ACTION_MAP = {
    ('POST',  '/api/v1/referrals/'):            'CREATE_REFERRAL',
    ('POST',  '/api/v1/referrals/{}/cancel/'):  'CANCEL_REFERRAL',
    ('POST',  '/api/v1/referrals/{}/accept/'):  'ACCEPT_REFERRAL',
    ('POST',  '/api/v1/referrals/{}/sms/'):     'SEND_PATIENT_SMS',
    ('POST',  '/api/v1/patients/'):             'REGISTER_PATIENT',
    ('POST',  '/api/v1/facilities/import/'):    'IMPORT_FACILITY_DATA',
    ('POST',  '/api/v1/auth/otp/verify/'):      'USER_LOGIN',
    ('POST',  '/api/v1/auth/logout/'):          'USER_LOGOUT',
    ('POST',  '/api/v1/facilities/{}/availability/'): 'UPDATE_BED_DATA',
    ('POST',  '/api/v1/referrals/{}/ambulance/'): 'REQUEST_AMBULANCE',
}

class AuditLogMiddleware:
    MUTATING_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request._request_id = str(uuid.uuid4())
        response = self.get_response(request)

        if (request.method in self.MUTATING_METHODS
                and hasattr(request, 'dhrs_user')):
            action = self._resolve_action(request)
            try:
                AuditLog.objects.create(
                    user_id=request.dhrs_user.user_id,
                    user_role=request.dhrs_user.role,
                    facility_id=(request.dhrs_user.facility_id
                                 if request.dhrs_user.facility_id else None),
                    action_type=action,
                    ip_address_masked=self._mask_ip(request.META.get('REMOTE_ADDR', '')),
                    extra_context={'response_status': response.status_code,
                                   'request_id': request._request_id},
                )
            except Exception as e:
                logger.error('Audit log write failed: %s', str(e))

        return response

    def _resolve_action(self, request) -> str:
        path = request.path.rstrip('/')
        for (method, pattern), action in ACTION_MAP.items():
            if request.method == method:
                # Simple pattern match (replace {} with wildcard check)
                segments_pattern = pattern.strip('/').split('/')
                segments_path    = path.strip('/').split('/')
                if len(segments_pattern) == len(segments_path):
                    if all(p == s or p == '{}' for p, s
                           in zip(segments_pattern, segments_path)):
                        return action
        return 'API_WRITE'

    def _mask_ip(self, ip: str) -> str:
        parts = ip.split('.')
        if len(parts) == 4:
            parts[3] = 'xxx'
            return '.'.join(parts)
        return ip
```

---

## 14. Database: Complete Schema with Indexes

```sql
-- Full DDL including all tables not covered in SDD

-- Referral sequence (concurrency-safe ID generation)
CREATE TABLE referral_sequence (
    facility_short_code  VARCHAR(20)  NOT NULL,
    year                 SMALLINT     NOT NULL,
    last_sequence        BIGINT       NOT NULL DEFAULT 0,
    PRIMARY KEY (facility_short_code, year)
);

-- Referral outcome
CREATE TABLE referral_outcome (
    referral_id           VARCHAR(30) PRIMARY KEY REFERENCES referral(referral_id),
    confirmed_diagnosis   VARCHAR(500) NOT NULL,
    treatment_summary     TEXT NOT NULL,
    outcome_type          VARCHAR(20) NOT NULL,
    discharge_date        DATE,
    recorded_by           UUID NOT NULL REFERENCES dhrs_user(user_id),
    recorded_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Referral attachments
CREATE TABLE referral_attachment (
    attachment_id  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    referral_id    VARCHAR(30) NOT NULL REFERENCES referral(referral_id),
    object_key     VARCHAR(300) NOT NULL,
    file_name      VARCHAR(255) NOT NULL,
    mime_type      VARCHAR(100) NOT NULL,
    file_size      INTEGER NOT NULL,
    uploaded_by    UUID NOT NULL REFERENCES dhrs_user(user_id),
    uploaded_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Notification
CREATE TABLE notification (
    notification_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID NOT NULL REFERENCES dhrs_user(user_id) ON DELETE CASCADE,
    referral_id        VARCHAR(30),
    notification_type  VARCHAR(30) NOT NULL,
    message            VARCHAR(500) NOT NULL,
    is_read            BOOLEAN NOT NULL DEFAULT FALSE,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_notif_user_unread ON notification (user_id, is_read, created_at DESC);

-- Ambulance request
CREATE TABLE ambulance_request (
    request_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    referral_id       VARCHAR(30) NOT NULL REFERENCES referral(referral_id),
    dispatch_id       VARCHAR(100),
    status            VARCHAR(15) NOT NULL DEFAULT 'REQUESTED',
    requested_by      UUID NOT NULL REFERENCES dhrs_user(user_id),
    requested_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_callback_at  TIMESTAMPTZ,
    callback_payload  JSONB
);
CREATE INDEX idx_ambul_referral ON ambulance_request (referral_id);

-- Teleconsult encounter
CREATE TABLE teleconsult_encounter (
    encounter_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id      UUID NOT NULL REFERENCES patient(patient_id),
    initiated_by    UUID NOT NULL REFERENCES dhrs_user(user_id),
    referring_fac   UUID NOT NULL REFERENCES facility(facility_id),
    initiated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    outcome         VARCHAR(50),
    outcome_notes   TEXT,
    referral_id     VARCHAR(30) REFERENCES referral(referral_id)
);

-- System config
CREATE TABLE system_config (
    key          VARCHAR(100) PRIMARY KEY,
    value        VARCHAR(500) NOT NULL,
    description  VARCHAR(500) NOT NULL,
    updated_by   UUID,
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Audit log
CREATE TABLE audit_log (
    log_id           BIGSERIAL PRIMARY KEY,
    user_id          UUID NOT NULL,
    user_role        VARCHAR(10) NOT NULL,
    facility_id      UUID,
    action_type      VARCHAR(50) NOT NULL,
    target_type      VARCHAR(50),
    target_id        VARCHAR(50),
    ip_address_masked VARCHAR(20),
    logged_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    extra_context    JSONB
);
CREATE INDEX idx_audit_user   ON audit_log (user_id, logged_at DESC);
CREATE INDEX idx_audit_action ON audit_log (action_type, logged_at DESC);
CREATE INDEX idx_audit_time   ON audit_log (logged_at DESC);

-- Import log
CREATE TABLE import_log (
    log_id         BIGSERIAL PRIMARY KEY,
    import_type    VARCHAR(30) NOT NULL,
    imported_by    UUID NOT NULL REFERENCES dhrs_user(user_id),
    status         VARCHAR(20) NOT NULL,
    rows_processed INTEGER NOT NULL DEFAULT 0,
    rows_created   INTEGER NOT NULL DEFAULT 0,
    rows_updated   INTEGER NOT NULL DEFAULT 0,
    error_details  TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Neighbouring districts (for Finder expansion)
CREATE TABLE neighbouring_district (
    id                  SERIAL PRIMARY KEY,
    district            VARCHAR(100) NOT NULL,
    neighbour_district  VARCHAR(100) NOT NULL,
    UNIQUE (district, neighbour_district)
);

-- Default system config values
INSERT INTO system_config (key, value, description) VALUES
('BED_STALE_THRESHOLD_HOURS',  '12', 'Hours before bed data is marked stale'),
('ROUTINE_REFERRAL_EXPIRY_DAYS','7', 'Days before a Routine ACCEPTED referral auto-expires'),
('OTP_TTL_SECONDS',            '300','OTP validity in seconds'),
('OTP_MAX_ATTEMPTS',           '3',  'Max wrong OTP attempts before lockout'),
('OTP_RATE_LIMIT_PER_HOUR',    '5',  'Max OTP requests per number per hour'),
('SESSION_TIMEOUT_SECONDS',    '1800','Idle session timeout in seconds'),
('FINDER_MAX_RESULTS',         '5',  'Max Facility Finder results'),
('FINDER_EXPAND_THRESHOLD',    '3',  'Expand to neighbours if in-district results < this'),
('EMERGENCY_ESCALATION_MINS',  '15', 'Minutes before Emergency referral escalates to DHO'),
('STANDARD_ESCALATION_MINS',   '60', 'Minutes before non-Emergency referral escalates'),
('BED_STALE_YELLOW_HRS',       '12', 'Hours for yellow stale warning'),
('BED_STALE_ORANGE_HRS',       '24', 'Hours for orange stale warning'),
('BED_STALE_RED_HRS',          '48', 'Hours for red stale warning'),
('SMS_DAILY_DIGEST_HOUR_IST',  '8',  'Hour (IST) to send daily stale-data digest'),
('MAX_ATTACHMENT_SIZE_MB',     '10', 'Maximum file attachment size in MB');
```

---

## 15. API: Full Endpoint Catalogue

### Request/Response Schemas

#### POST `/api/v1/auth/otp/request/`

**Request:**
```json
{ "mobile": "9876543210" }
```
**Response 200:**
```json
{
  "status": "success",
  "data": { "otp_sent": true },
  "meta": { "request_id": "uuid", "timestamp": "2026-06-29T10:00:00+05:30" }
}
```
**Response 429 (rate limit):**
```json
{
  "status": "error",
  "error": { "code": "OTP_RATE_LIMIT", "message": "Too many OTP requests. Try after 1 hour." },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/auth/otp/verify/`

**Request:**
```json
{ "mobile": "9876543210", "otp": "483921" }
```
**Response 200:**
```json
{
  "status": "success",
  "data": {
    "user": {
      "user_id": "uuid",
      "full_name": "Dr. Ravi Kumar",
      "role": "MO",
      "facility_id": "uuid",
      "facility_name": "PHC Nalgonda"
    }
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/finder/search/` (HTMX — returns HTML fragment)

**Request (form-encoded):**
```
mandal=Nalgonda&district=Nalgonda&condition_label=Chest+Pain&icd10_code=I21&urgency=Urgent
```
**Response 200 (HTML fragment for HTMX swap):**
```html
<div class="finder-results">
  <div class="facility-card recommended">
    <h3>District Hospital Nalgonda <span class="badge badge-dh">DH</span></h3>
    <p class="distance">12.3 km away</p>
    <p class="beds">Available beds: <strong>45</strong>
       <span class="stale-badge green">Updated 2h ago</span></p>
    <p class="specialty">Cardiology</p>
    <a class="btn btn-primary" href="/referrals/new/?facility=uuid&specialty=uuid">
      Refer to this facility
    </a>
  </div>
  <!-- more cards -->
</div>
```

---

#### POST `/api/v1/referrals/`

**Request:**
```json
{
  "patient_id": "uuid",
  "receiving_facility_id": "uuid",
  "required_specialty_id": "uuid",
  "urgency": "Urgent",
  "chief_complaint": "Chest pain radiating to left arm, onset 2 hours ago",
  "duration_of_complaint": "2 hours",
  "examination_findings": "BP 160/100, Pulse 92/min, SpO2 94%",
  "provisional_diagnosis_code": "I21.9",
  "provisional_diagnosis_text": "Acute Myocardial Infarction",
  "reason_for_referral": "No_specialist",
  "offline_temp_id": "TEMP-550e8400-e29b-41d4-a716-446655440000"
}
```
**Response 201:**
```json
{
  "status": "success",
  "data": {
    "referral_id": "TS-PHC-NLG-2026-00012345",
    "current_status": "CREATED",
    "created_at": "2026-06-29T10:15:00+05:30",
    "pdf_available": false,
    "offline_temp_id": "TEMP-550e8400-e29b-41d4-a716-446655440000"
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/referrals/{id}/accept/`

**Request:**
```json
{ "notes": "Bed allocated in Cardiology ward." }
```
**Response 200:**
```json
{
  "status": "success",
  "data": {
    "referral_id": "TS-PHC-NLG-2026-00012345",
    "previous_status": "ACKNOWLEDGED",
    "current_status": "ACCEPTED",
    "changed_at": "2026-06-29T10:20:00+05:30"
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/referrals/{id}/sms/`

**Request:**
```json
{ "confirm": true }
```
**Response 200:**
```json
{
  "status": "success",
  "data": {
    "sms_dispatched": true,
    "recipient_masked": "98XXXXX210",
    "log_id": 1234
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/facilities/{id}/availability/`

**Request:**
```json
{ "occupied_beds": 38 }
```
**Response 200:**
```json
{
  "status": "success",
  "data": {
    "facility_id": "uuid",
    "facility_name": "District Hospital Nalgonda",
    "total_beds": 100,
    "occupied_beds": 38,
    "available_beds": 62,
    "updated_at": "2026-06-29T08:00:00+05:30"
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/sync/referrals/` (Offline sync)

**Request:**
```json
{
  "offline_temp_id": "TEMP-uuid",
  "patient_id": "uuid",
  "receiving_facility_id": "uuid",
  "required_specialty_id": "uuid",
  "urgency": "Routine",
  "chief_complaint": "Fever for 5 days",
  "duration_of_complaint": "5 days",
  "provisional_diagnosis_text": "Typhoid fever",
  "reason_for_referral": "Higher_care"
}
```
**Response 201:**
```json
{
  "status": "success",
  "data": {
    "referral_id": "TS-PHC-NLG-2026-00012346",
    "offline_temp_id": "TEMP-uuid",
    "current_status": "CREATED"
  },
  "meta": { "request_id": "uuid", "timestamp": "..." }
}
```

---

#### POST `/api/v1/webhooks/ambulance/` (108 callback)

**Request headers:**
```
X-DHRS-Signature: <hmac-sha256-hex>
Content-Type: application/json
```
**Request body:**
```json
{
  "dispatch_id": "108-DIS-2026-7890",
  "referral_id": "TS-PHC-NLG-2026-00012345",
  "status": "ARRIVED",
  "timestamp": "2026-06-29T10:30:00+05:30",
  "vehicle_number": "TS09AA1234",
  "eta_minutes": null
}
```
**Response 200:**
```json
{ "status": "success", "data": { "acknowledged": true } }
```

---

## 16. Sequence Diagrams: Key Flows

### 16.1 Facility Finder + Referral Creation

```
Staff (Browser)        Django View         FinderEngine     DB (PostGIS)    Celery
      │                     │                   │               │               │
      │── GET /referrals/new/ ──────────────────▶│               │               │
      │◀─ Referral form HTML ───────────────────│               │               │
      │                     │                   │               │               │
      │── POST /finder/search/ ────────────────▶│               │               │
      │   {mandal, condition, urgency}           │               │               │
      │                     │── FacilityFinderEngine.execute() ─│               │
      │                     │                   │── MandalCentroid.get() ───────│
      │                     │                   │◀─ Point(lat, lon) ────────────│
      │                     │                   │── ConditionSpecialtyMap.filter│
      │                     │                   │◀─ [specialty_ids] ────────────│
      │                     │                   │── Facility.annotate(dist_km)  │
      │                     │                   │   .filter(tier, specialty)    │
      │                     │                   │◀─ QuerySet (ranked) ──────────│
      │◀─ HTMX HTML (facility cards) ──────────│                               │
      │                     │                   │               │               │
      │── POST /api/v1/referrals/ ─────────────▶│               │               │
      │   {patient, facility, urgency, ...}      │               │               │
      │                     │── ReferralService.create_referral()│               │
      │                     │── generate_id (SELECT FOR UPDATE) ─│               │
      │                     │◀─ TS-PHC-NLG-2026-00012345 ────────│               │
      │                     │── Referral.objects.create() ───────│               │
      │                     │── ReferralStatusLog.create() ──────│               │
      │                     │── dispatch_referral_event('CREATED')│               │
      │                     │─────────────────────────────────────────────────▶ │
      │                     │   send_facility_notification.delay()               │
      │                     │   generate_referral_pdf.delay()                    │
      │                     │   check_referral_escalation.apply_async(t=900)     │
      │◀─ 201 {referral_id} ───────────────────│               │               │
```

### 16.2 OTP Authentication

```
Browser              Django View         Redis            SMS Gateway
  │                      │                 │                   │
  │── POST /auth/login/ ──▶│                 │                   │
  │   {mobile}             │                 │                   │
  │                      │── hash mobile   │                   │
  │                      │── DHRSUser.get(hash) → validate      │
  │                      │── incr rate:limit key ──────────────▶│
  │                      │── generate OTP (6-digit secure)       │
  │                      │── store otp:val:{hash} TTL=300 ──────▶│
  │                      │── send_otp_sms.delay() ─────────────────────────────▶│
  │◀─ 200 OTP sent page ──│                 │                   │               │
  │                      │                 │         "OTP: 483921" SMS ◀────────│
  │── POST /auth/verify/ ─▶│                 │                   │
  │   {mobile, otp}        │                 │                   │
  │                      │── get otp:val:{hash} ───────────────▶│
  │                      │◀─ {hash, attempts} ─────────────────│
  │                      │── SHA-256(otp) == stored_hash?       │
  │                      │── delete otp:val:{hash} ────────────▶│
  │                      │── request.session[user_id] = uid     │
  │                      │── session → Redis (TTL=1800) ────────▶│
  │◀─ 302 /dashboard/ ────│                 │                   │
```

### 16.3 Offline Referral Sync

```
Staff Browser (Offline)       IndexedDB          Network         Django Sync API
        │                         │                 │                   │
        │ (Network goes offline)   │                 │                   │
        │── service worker detects offline           │                   │
        │── showOfflineBanner()    │                 │                   │
        │                         │                 │                   │
        │── referral form submit ──▶                 │                   │
        │── JS intercepts (navigator.onLine=false)   │                   │
        │── generate TEMP-uuid     │                 │                   │
        │── idb.put(STORE, {..., tempId}) ──────────▶│                   │
        │── show "Saved offline (TEMP-uuid)" msg     │                   │
        │                         │                 │                   │
        │ (Network restored)       │                 │                   │
        │── 'online' event fires   │                 │                   │
        │── idb.getAll() ─────────▶│                 │                   │
        │◀─ [{tempId, data}, ...]  │                 │                   │
        │── fetch POST /api/v1/sync/referrals/ ──────▶│                   │
        │                         │                 │── Validate session │
        │                         │                 │── ReferralService.create()
        │                         │                 │◀─ {referral_id}   │
        │◀─────────────────────────────────────────── 201 {referral_id}  │
        │── idb.delete(STORE, tempId) ─────────────▶│                   │
        │── showSyncSuccess(tempId, referral_id)     │                   │
```

---

*End of Low Level Design Document v1.0*

*All class names, method signatures, and field names in this document are the authoritative contract for the DHRS Phase 1 implementation. Deviations require LLD revision and SADMIN sign-off.*
