# accounts/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from internships.models import InternshipRequest

from .forms import CustomUserCreationForm
from .roles import has_group, is_admin_role


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard(request):
    """Challenge C: the dashboard content switches with the user's role (group)."""
    user = request.user
    context = {
        'user': user,
        'show_student': has_group(user, 'Student'),
        'show_lecturer': has_group(user, 'Lecturer'),
        'show_admin': is_admin_role(user),   # Admin group or superuser
    }

    if context['show_student']:
        mine = InternshipRequest.objects.filter(student=user)
        context['my_requests'] = mine[:3]
        context['my_counts'] = {
            'total': mine.count(),
            'pending': mine.filter(status=InternshipRequest.STATUS_PENDING).count(),
            'approved': mine.filter(status=InternshipRequest.STATUS_APPROVED).count(),
            'rejected': mine.filter(status=InternshipRequest.STATUS_REJECTED).count(),
        }

    if context['show_lecturer']:
        pending = InternshipRequest.objects.filter(
            status=InternshipRequest.STATUS_PENDING).select_related('student').order_by('created_at')
        context['pending_count'] = pending.count()
        context['pending_requests'] = pending[:5]

    if context['show_admin']:
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Group
        User = get_user_model()
        context['user_total'] = User.objects.count()
        context['group_counts'] = [
            (g.name, g.user_set.count()) for g in Group.objects.order_by('name')
        ]
        context['request_total'] = InternshipRequest.objects.count()

    return render(request, 'accounts/dashboard.html', context)


@login_required
def lecturer_dashboard(request):
    # Check if user belongs to 'Lecturer' group or is superuser
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied  # Triggers 403 Forbidden Response
    return render(request, 'accounts/lecturer_dashboard.html')


def get_user_roles(user):
    """Return the list of role names for a user (group names, plus Superuser)."""
    roles = list(user.groups.values_list('name', flat=True))
    if user.is_superuser and 'Admin' not in roles:
        roles.append('Superuser')
    return roles


@login_required
def profile(request):
    """Challenge A: show the logged-in user's own profile."""
    return render(request, 'accounts/profile.html', {
        'profile_user': request.user,
        'roles': get_user_roles(request.user),
    })


def register(request):
    """Challenge B: create a new Student account."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})
