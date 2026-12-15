# seed_roles.py
# Creates the three role groups and two DEMO accounts for local testing.
#
# Run from the project root (with the venv active):
#     python seed_roles.py
#
# The demo accounts exist only to test role-based access on your own computer.
# Do not use these passwords on any real or deployed system.
# The script is safe to run more than once.

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

User = get_user_model()

DEMO_PASSWORD = "DemoPass#2026"

# Step 5.1: roles
for role in ("Student", "Lecturer", "Admin"):
    group, created = Group.objects.get_or_create(name=role)
    print(f"Group {role}: {'created' if created else 'already exists'}")

# Demo accounts: (username, first, last, student_id, faculty, group)
demo_users = [
    ("student1", "Somchai", "Student", "6501234567", "Information Technology", "Student"),
    ("lecturer1", "Lalita", "Lecturer", None, "Information Technology", "Lecturer"),
]

for username, first, last, student_id, faculty, role in demo_users:
    user, created = User.objects.get_or_create(
        username=username,
        defaults=dict(first_name=first, last_name=last, email=f"{username}@example.com",
                      student_id=student_id, faculty=faculty),
    )
    if created:
        user.set_password(DEMO_PASSWORD)
        user.save()
    user.groups.add(Group.objects.get(name=role))
    print(f"User {username}: {'created' if created else 'already exists'} -> group {role}")

print("Groups:", list(Group.objects.values_list("name", flat=True)))
