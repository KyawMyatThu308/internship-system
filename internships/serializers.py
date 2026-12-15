# internships/serializers.py

from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.roles import get_user_roles

from .models import InternshipRequest

User = get_user_model()


class StudentSerializer(serializers.ModelSerializer):
    """Challenge A: the student's details shown inside each internship request."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def get_role(self, user):
        return ', '.join(get_user_roles(user)) or 'No role'


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.ReadOnlyField(source='student.username')
    # Challenge A: nested student fields (username, email, role) instead of the raw student id
    student = StudentSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        # 'student' is set by the view from the logged-in user
        # (serializer.save(student=request.user)), so a client never sends it.
        read_only_fields = ['id', 'student', 'status', 'created_at']

    def validate(self, attrs):
        """Challenge C: start_date must be strictly earlier than end_date.
        On a partial update (PATCH) a missing date is taken from the saved request."""
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {'end_date': 'End date must be later than the start date (start_date must be before end_date).'})
        return attrs
