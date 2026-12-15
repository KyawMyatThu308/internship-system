# internships/tests.py

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
import datetime

from .models import InternshipRequest

User = get_user_model()
PW = 'S3curePass!x'
START = datetime.date(2027, 1, 10)
END = datetime.date(2027, 4, 10)


class InternshipRequestTests(TestCase):
    """Challenge D: students create, lecturers review, admin manages."""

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
        self.req1 = InternshipRequest.objects.create(student=self.s1, company_name='Acme', position='Dev', start_date=START, end_date=END)
        self.req2 = InternshipRequest.objects.create(student=self.s2, company_name='Beta', position='QA', start_date=START, end_date=END)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse('request_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_student_creates_request_and_it_starts_pending(self):
        self.client.login(username='s1', password=PW)
        response = self.client.post(reverse('request_create'), {'company_name': 'Gamma', 'position': 'Intern', 'start_date': '2027-02-01', 'end_date': '2027-05-01'})
        self.assertRedirects(response, reverse('request_list'))
        created = InternshipRequest.objects.get(company_name='Gamma')
        self.assertEqual(created.student, self.s1)
        self.assertEqual(created.status, 'PENDING')

    def test_student_sees_only_own_requests(self):
        self.client.login(username='s1', password=PW)
        response = self.client.get(reverse('request_list'))
        self.assertContains(response, 'Acme')
        self.assertNotContains(response, 'Beta')

    def test_lecturer_sees_all_requests(self):
        self.client.login(username='lec', password=PW)
        response = self.client.get(reverse('request_list'))
        self.assertContains(response, 'Acme')
        self.assertContains(response, 'Beta')

    def test_lecturer_cannot_create_request(self):
        self.client.login(username='lec', password=PW)
        self.assertEqual(self.client.get(reverse('request_create')).status_code, 403)

    def test_lecturer_approves_and_rejects(self):
        self.client.login(username='lec', password=PW)
        self.client.post(reverse('request_review', args=[self.req1.pk]), {'action': 'approve'})
        self.client.post(reverse('request_review', args=[self.req2.pk]), {'action': 'reject'})
        self.req1.refresh_from_db(); self.req2.refresh_from_db()
        self.assertEqual(self.req1.status, 'APPROVED')
        self.assertEqual(self.req1.reviewed_by, self.lec)
        self.assertEqual(self.req2.status, 'REJECTED')

    def test_student_cannot_review(self):
        self.client.login(username='s1', password=PW)
        response = self.client.post(reverse('request_review', args=[self.req1.pk]), {'action': 'approve'})
        self.assertEqual(response.status_code, 403)
        self.req1.refresh_from_db()
        self.assertEqual(self.req1.status, 'PENDING')

    def test_review_requires_post(self):
        self.client.login(username='lec', password=PW)
        self.assertEqual(self.client.get(reverse('request_review', args=[self.req1.pk])).status_code, 405)

    def test_reviewed_request_cannot_be_changed_again(self):
        self.client.login(username='lec', password=PW)
        self.client.post(reverse('request_review', args=[self.req1.pk]), {'action': 'approve'})
        self.client.post(reverse('request_review', args=[self.req1.pk]), {'action': 'reject'})
        self.req1.refresh_from_db()
        self.assertEqual(self.req1.status, 'APPROVED')

    def test_admin_site_lists_requests(self):
        self.client.login(username='adm', password=PW)
        response = self.client.get('/admin/internships/internshiprequest/')
        self.assertContains(response, 'Acme')
        self.assertContains(response, 'Beta')

    def test_form_rejects_end_date_before_start_date(self):
        self.client.login(username='s1', password=PW)
        response = self.client.post(reverse('request_create'), {
            'company_name': 'Delta', 'position': 'Intern',
            'start_date': '2027-05-01', 'end_date': '2027-02-01'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(InternshipRequest.objects.filter(company_name='Delta').exists())
