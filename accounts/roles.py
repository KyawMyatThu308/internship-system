# accounts/roles.py
# Small helpers that answer "which role does this user have?" in one place.


def has_group(user, name):
    return user.is_authenticated and user.groups.filter(name=name).exists()


def is_student(user):
    return has_group(user, 'Student')


def is_lecturer(user):
    return has_group(user, 'Lecturer') or user.is_superuser


def is_admin_role(user):
    return has_group(user, 'Admin') or user.is_superuser


def get_user_roles(user):
    """Return the list of role names for a user (group names, plus Superuser)."""
    roles = [g.name for g in user.groups.all()]   # uses prefetched groups when available
    if user.is_superuser and 'Admin' not in roles:
        roles.append('Superuser')
    return roles
