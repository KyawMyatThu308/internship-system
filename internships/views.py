# internships/views.py
# Part 4: the API refactored with DRF Generic Views.

from rest_framework import generics
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import InternshipRequest
from .permissions import OwnerWhilePendingOrStaff
from .scope import can_create_request, requests_visible_to
from .serializers import InternshipRequestSerializer


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        # Students see only their own requests; lecturers and admins see all.
        queryset = requests_visible_to(self.request.user)

        # Challenge B: filter by status, e.g. /api/v1/internships/?status=APPROVED
        status_param = self.request.query_params.get('status')
        if status_param:
            wanted = status_param.strip().upper()
            allowed = [value for value, _label in InternshipRequest.STATUS_CHOICES]
            if wanted not in allowed:
                raise ValidationError(
                    {'status': f"Invalid status '{status_param}'. Choose one of: {', '.join(allowed)}."})
            queryset = queryset.filter(status=wanted)
        return queryset

    def perform_create(self, serializer):
        if not can_create_request(self.request.user):
            raise PermissionDenied('Only students can create internship requests.')
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [*generics.RetrieveUpdateDestroyAPIView.permission_classes, OwnerWhilePendingOrStaff]

    def get_queryset(self):
        # A student who asks for someone else's request gets 404, not the data.
        return requests_visible_to(self.request.user)
