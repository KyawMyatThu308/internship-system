# internships/views_apiview.py
# Part 3: explicit API implementation with APIView (written method by method).

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .scope import can_create_request, requests_visible_to
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    def get(self, request):
        requests = requests_visible_to(request.user)
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        if not can_create_request(request.user):
            return Response({'detail': 'Only students can create internship requests.'},
                            status=status.HTTP_403_FORBIDDEN)
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
