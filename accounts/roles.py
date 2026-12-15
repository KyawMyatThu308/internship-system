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
