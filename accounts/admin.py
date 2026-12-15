# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # Show the extra fields next to the standard user columns
    list_display = ('username', 'email', 'first_name', 'last_name', 'student_id', 'faculty', 'is_staff')
    list_filter = UserAdmin.list_filter + ('faculty',)
    search_fields = UserAdmin.search_fields + ('student_id', 'faculty')

    # Add the extra fields to the edit form and the "add user" form
    fieldsets = UserAdmin.fieldsets + (
        ('Student Information', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Student Information', {'fields': ('student_id', 'faculty')}),
    )
