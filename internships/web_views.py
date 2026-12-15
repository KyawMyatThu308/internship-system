# internships/views.py

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.roles import is_admin_role, is_lecturer, is_student

from .forms import InternshipRequestForm
from .models import InternshipRequest


@login_required
def request_list(request):
    """Students see only their own requests. Lecturers and admins see every request."""
    user = request.user
    can_review = is_lecturer(user)
    sees_all = can_review or is_admin_role(user)

    requests_qs = InternshipRequest.objects.select_related('student', 'reviewed_by')
    if not sees_all:
        requests_qs = requests_qs.filter(student=user)

    return render(request, 'internships/request_list.html', {
        'requests': requests_qs,
        'can_review': can_review,
        'can_create': is_student(user),
        'title': 'Review Queue' if sees_all else 'My Internship Requests',
    })


@login_required
def request_create(request):
    """Only students can create requests."""
    if not is_student(request.user):
        raise PermissionDenied
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.student = request.user
            internship.save()
            messages.success(request, "Your internship request has been submitted.")
            return redirect('request_list')
    else:
        form = InternshipRequestForm()
    return render(request, 'internships/request_form.html', {'form': form})


@login_required
@require_POST
def request_review(request, pk):
    """Lecturers approve or reject a pending request."""
    if not is_lecturer(request.user):
        raise PermissionDenied
    internship = get_object_or_404(InternshipRequest, pk=pk)
    action = request.POST.get('action')
    if internship.status != InternshipRequest.STATUS_PENDING:
        messages.warning(request, "This request has already been reviewed.")
    elif action in ('approve', 'reject'):
        internship.status = (InternshipRequest.STATUS_APPROVED if action == 'approve'
                             else InternshipRequest.STATUS_REJECTED)
        internship.reviewed_by = request.user
        internship.reviewed_at = timezone.now()
        internship.save()
        messages.success(request, f"Request {internship.get_status_display().lower()}.")
    else:
        messages.error(request, "Unknown action.")
    return redirect('request_list')
