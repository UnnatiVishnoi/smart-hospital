"""Backend permission enforcement for SmartHospital endpoints.

GIMAO's core endpoints rely mainly on frontend route guards. New SmartHospital
endpoints must enforce permissions on the server so that a valid API token alone
cannot bypass role-based access control.
"""
from functools import wraps
from rest_framework.response import Response
from rest_framework import status

from utilisateur.models import Utilisateur, UtilisateurPermission
from smart_hospital.models import SmartHospitalAudit


def effective_permissions(user):
    """Return the set of permission codes effective for an app-level Utilisateur."""
    if user is None or not getattr(user, 'actif', False):
        return set()
    custom = list(
        UtilisateurPermission.objects.filter(utilisateur=user)
        .values_list('permission__nomPermission', flat=True)
    )
    if custom:
        return set(custom)
    if user.role_id is None:
        return set()
    return set(user.role.permissions.values_list('nomPermission', flat=True))


def user_has_permission(user, code):
    return code in effective_permissions(user)


def get_api_user(request):
    """Return the authenticated app-level Utilisateur or None."""
    user = getattr(request, 'api_user', None)
    if isinstance(user, Utilisateur) and user.actif:
        return user
    return None


def audit_event(user, action, target_type='', target_id='', details=None):
    """Write a non-blocking audit event for an important SmartHospital operation."""
    try:
        SmartHospitalAudit.objects.create(
            actor=user,
            action=action,
            target_type=target_type,
            target_id=str(target_id) if target_id is not None else '',
            details=details or {},
        )
    except Exception:
        # Auditing must never break the primary operation.
        pass


def require_permissions(*codes):
    """Decorator for DRF @action methods: require all listed permission codes."""
    def decorator(func):
        @wraps(func)
        def wrapper(self, request, *args, **kwargs):
            user = get_api_user(request)
            if user is None:
                return Response({'detail': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
            missing = [c for c in codes if not user_has_permission(user, c)]
            if missing:
                audit_event(user, 'permission_denied', details={'missing': missing, 'path': request.path})
                return Response(
                    {'detail': 'You do not have permission to perform this action.', 'missing': missing},
                    status=status.HTTP_403_FORBIDDEN,
                )
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator
