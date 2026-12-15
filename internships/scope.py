# internships/scope.py
# One place that decides which internship requests a user may see or change.

from accounts.roles import is_admin_role, is_lecturer, is_student

from .models import InternshipRequest


def sees_all_requests(user):
    """Lecturers, admins and superusers see every request."""
    return is_lecturer(user) or is_admin_role(user)


def requests_visible_to(user):
    """Students (and anyone without a staff role) only see their own requests."""
    queryset = InternshipRequest.objects.select_related('student', 'reviewed_by').prefetch_related('student__groups')
    if sees_all_requests(user):
        return queryset
    return queryset.filter(student=user)


def can_create_request(user):
    """Students create requests. Superusers may too (useful for testing the API)."""
    return is_student(user) or user.is_superuser
