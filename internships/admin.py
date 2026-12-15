# internships/admin.py
# Admin / Staff manage ALL internship request records here.

from django.contrib import admin

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'company_name', 'position', 'status', 'created_at', 'reviewed_by')
    list_filter = ('status', 'created_at')
    search_fields = ('student__username', 'company_name', 'position')
    list_editable = ('status',)
