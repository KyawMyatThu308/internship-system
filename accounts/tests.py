# accounts/tests.py

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='tester', password='S3curePass!x', student_id='6501234567', faculty='IT')

    def test_custom_user_model_is_used(self):
        self.assertEqual(User._meta.label, 'accounts.CustomUser')
        self.assertEqual(self.user.student_id, '6501234567')

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_login_success_redirects_to_dashboard(self):
        response = self.client.post(reverse('login'), {'username': 'tester', 'password': 'S3curePass!x'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_failure_stays_on_login_page(self):
        response = self.client.post(reverse('login'), {'username': 'tester', 'password': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password.')

    def test_dashboard_shows_user_after_login(self):
        self.client.login(username='tester', password='S3curePass!x')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'tester')

    def test_logout_redirects_to_login(self):
        self.client.login(username='tester', password='S3curePass!x')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 302)


class RoleBasedAccessTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import Group
        student_group = Group.objects.create(name='Student')
        lecturer_group = Group.objects.create(name='Lecturer')
        self.student = User.objects.create_user(username='stu', password='S3curePass!x')
        self.student.groups.add(student_group)
        self.lecturer = User.objects.create_user(username='lec', password='S3curePass!x')
        self.lecturer.groups.add(lecturer_group)
        self.admin = User.objects.create_superuser(username='adm', password='S3curePass!x')

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_student_gets_403(self):
        self.client.login(username='stu', password='S3curePass!x')
        response = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, 'Access Denied', status_code=403)

    def test_lecturer_can_view(self):
        self.client.login(username='lec', password='S3curePass!x')
        self.assertEqual(self.client.get(reverse('lecturer_dashboard')).status_code, 200)

    def test_superuser_can_view(self):
        self.client.login(username='adm', password='S3curePass!x')
        self.assertEqual(self.client.get(reverse('lecturer_dashboard')).status_code, 200)
