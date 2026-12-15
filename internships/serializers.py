# internships/serializers.py

from rest_framework import serializers

from .models import InternshipRequest


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        # 'student' is read-only: the view sets it from the logged-in user
        # (serializer.save(student=request.user)), so a client does not send it.
        read_only_fields = ['id', 'student', 'status', 'created_at']
