# internships/test_api.py
# Tests for the JSON API (Lab 06).

import base64
import datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import InternshipRequest

User = get_user_model()
PW = 'S3curePass!x'
START = datetime.date(2027, 1, 10)
END = datetime.date(2027, 4, 10)

PAYLOAD = {'company_name': 'Acme', 'position': 'Backend Intern',
           'start_date': '2027-02-01', 'end_date': '2027-05-01'}


def basic(username, password=PW):
    return 'Basic ' + base64.b64encode(f'{username}:{password}'.encode()).decode()


class ApiTestBase(APITestCase):
    def setUp(self):
        student_g = Group.objects.create(name='Student')
        lecturer_g = Group.objects.create(name='Lecturer')
        self.s1 = User.objects.create_user(username='s1', password=PW)
        self.s2 = User.objects.create_user(username='s2', password=PW)
        self.s1.groups.add(student_g)
        self.s2.groups.add(student_g)
        self.lec = User.objects.create_user(username='lec', password=PW)
        self.lec.groups.add(lecturer_g)
        self.admin = User.objects.create_superuser(username='adm', password=PW)
        self.r1 = InternshipRequest.objects.create(
            student=self.s1, company_name='Acme', position='Dev', start_date=START, end_date=END)
        self.r2 = InternshipRequest.objects.create(
            student=self.s2, company_name='Beta', position='QA', start_date=START, end_date=END)


class APIViewVersionTests(ApiTestBase):
    """Part 3: the explicit APIView endpoint."""
    url = '/api/v1/apiview/internships/'

    def test_requires_login(self):
        self.assertIn(self.client.get(self.url).status_code, (401, 403))

    def test_get_returns_200_and_list(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['student_username'] in ('s1', 's2'), True)

    def test_student_sees_only_own(self):
        self.client.force_authenticate(self.s1)
        data = self.client.get(self.url).data
        self.assertEqual([r['company_name'] for r in data], ['Acme'])

    def test_post_creates_201_with_student_from_login(self):
        self.client.force_authenticate(self.s1)
        response = self.client.post(self.url, PAYLOAD, format='json')
        self.assertEqual(response.status_code, 201)
        created = InternshipRequest.objects.get(position='Backend Intern')
        self.assertEqual(created.student, self.s1)
        self.assertEqual(created.status, 'PENDING')

    def test_client_cannot_set_status_or_student(self):
        self.client.force_authenticate(self.s1)
        payload = dict(PAYLOAD, status='APPROVED', student=self.s2.pk)
        self.client.post(self.url, payload, format='json')
        created = InternshipRequest.objects.get(position='Backend Intern')
        self.assertEqual(created.status, 'PENDING')
        self.assertEqual(created.student, self.s1)

    def test_post_missing_fields_returns_400(self):
        self.client.force_authenticate(self.s1)
        response = self.client.post(self.url, {'company_name': 'Only name'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('position', response.data)

    def test_lecturer_cannot_create(self):
        self.client.force_authenticate(self.lec)
        self.assertEqual(self.client.post(self.url, PAYLOAD, format='json').status_code, 403)

    def test_basic_auth_works_for_postman(self):
        response = self.client.get(self.url, HTTP_AUTHORIZATION=basic('adm'))
        self.assertEqual(response.status_code, 200)


class GenericViewsTests(ApiTestBase):
    """Parts 4 and 5: the final CRUD endpoints (what Postman tests)."""
    list_url = '/api/v1/internships/'

    def detail(self, obj):
        return f'/api/v1/internships/{obj.pk}/'

    def test_requires_login(self):
        self.assertIn(self.client.get(self.list_url).status_code, (401, 403))
        self.assertIn(self.client.delete(self.detail(self.r1)).status_code, (401, 403))

    def test_get_list_200_empty_array_when_nothing_visible(self):
        InternshipRequest.objects.all().delete()
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_get_list_scoping(self):
        self.client.force_authenticate(self.s1)
        self.assertEqual(len(self.client.get(self.list_url).data), 1)
        self.client.force_authenticate(self.lec)
        self.assertEqual(len(self.client.get(self.list_url).data), 2)

    def test_post_201(self):
        self.client.force_authenticate(self.s1)
        response = self.client.post(self.list_url, PAYLOAD, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['student_username'], 's1')
        self.assertEqual(response.data['status'], 'PENDING')

    def test_post_400_on_bad_data(self):
        self.client.force_authenticate(self.s1)
        self.assertEqual(self.client.post(self.list_url, {}, format='json').status_code, 400)

    def test_post_forbidden_for_lecturer(self):
        self.client.force_authenticate(self.lec)
        self.assertEqual(self.client.post(self.list_url, PAYLOAD, format='json').status_code, 403)

    def test_get_detail_200(self):
        self.client.force_authenticate(self.s1)
        response = self.client.get(self.detail(self.r1))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['company_name'], 'Acme')

    def test_get_detail_404_for_unknown_id(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get('/api/v1/internships/9999/').status_code, 404)

    def test_student_cannot_see_someone_elses_request(self):
        self.client.force_authenticate(self.s1)
        self.assertEqual(self.client.get(self.detail(self.r2)).status_code, 404)

    def test_put_200_updates_company_and_position(self):
        self.client.force_authenticate(self.s1)
        body = dict(PAYLOAD, company_name='Acme Updated', position='Senior Intern')
        response = self.client.put(self.detail(self.r1), body, format='json')
        self.assertEqual(response.status_code, 200)
        self.r1.refresh_from_db()
        self.assertEqual((self.r1.company_name, self.r1.position), ('Acme Updated', 'Senior Intern'))

    def test_patch_200_partial_update(self):
        self.client.force_authenticate(self.s1)
        response = self.client.patch(self.detail(self.r1), {'position': 'QA Intern'}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_put_cannot_change_status(self):
        self.client.force_authenticate(self.s1)
        self.client.put(self.detail(self.r1), dict(PAYLOAD, status='APPROVED'), format='json')
        self.r1.refresh_from_db()
        self.assertEqual(self.r1.status, 'PENDING')

    def test_delete_204(self):
        self.client.force_authenticate(self.s1)
        response = self.client.delete(self.detail(self.r1))
        self.assertEqual(response.status_code, 204)
        self.assertFalse(InternshipRequest.objects.filter(pk=self.r1.pk).exists())

    def test_student_cannot_delete_reviewed_request(self):
        self.r1.status = 'APPROVED'
        self.r1.save()
        self.client.force_authenticate(self.s1)
        self.assertEqual(self.client.delete(self.detail(self.r1)).status_code, 403)
        self.assertTrue(InternshipRequest.objects.filter(pk=self.r1.pk).exists())

    def test_staff_can_delete_any_request(self):
        self.r1.status = 'REJECTED'
        self.r1.save()
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.delete(self.detail(self.r1)).status_code, 204)
