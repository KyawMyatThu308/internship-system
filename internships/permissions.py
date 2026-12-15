# internships/permissions.py

from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS

from .models import InternshipRequest
from .scope import sees_all_requests


class OwnerWhilePendingOrStaff(permissions.BasePermission):
    """
    Reading is always allowed (the queryset already limits what a user can see).
    Changing or deleting is allowed for:
      * lecturers, admins and superusers (any request), and
      * the student who owns the request, but only while it is still PENDING.
    """
    message = 'Students can only change or delete their own requests while they are Pending.'

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if sees_all_requests(request.user):
            return True
        return obj.student_id == request.user.id and obj.status == InternshipRequest.STATUS_PENDING
