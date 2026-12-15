# accounts/tests.py

import datetime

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


class ProfileTests(TestCase):
    """Challenge A: profile page."""

    def setUp(self):
        from django.contrib.auth.models import Group
        self.user = User.objects.create_user(
            username='prof', password='S3curePass!x', email='prof@example.com',
            student_id='6509999999', faculty='Engineering')
        self.user.groups.add(Group.objects.create(name='Student'))

    def test_anonymous_redirects_to_login(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_profile_shows_all_fields(self):
        self.client.login(username='prof', password='S3curePass!x')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        for text in ('prof', 'prof@example.com', '6509999999', 'Engineering', 'Student'):
            self.assertContains(response, text)


class RegistrationTests(TestCase):
    """Challenge B: registration page."""

    VALID = {
        'username': 'newbie', 'first_name': 'New', 'last_name': 'Student',
        'email': 'newbie@example.com', 'student_id': '6511112222', 'faculty': 'Science',
        'password1': 'Xk9#mQ2vLp7', 'password2': 'Xk9#mQ2vLp7',
    }

    def test_register_page_loads(self):
        self.assertEqual(self.client.get(reverse('register')).status_code, 200)

    def test_register_saves_user_with_extra_fields_and_student_role(self):
        response = self.client.post(reverse('register'), self.VALID)
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='newbie')
        self.assertEqual(user.student_id, '6511112222')
        self.assertEqual(user.faculty, 'Science')
        self.assertTrue(user.groups.filter(name='Student').exists())

    def test_new_user_can_log_in(self):
        self.client.post(reverse('register'), self.VALID)
        response = self.client.post(reverse('login'), {'username': 'newbie', 'password': 'Xk9#mQ2vLp7'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_password_mismatch_is_rejected(self):
        data = dict(self.VALID, password2='different')
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newbie').exists())

    def test_duplicate_username_is_rejected(self):
        self.client.post(reverse('register'), self.VALID)
        response = self.client.post(reverse('register'), dict(self.VALID, email='other@example.com'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username='newbie').count(), 1)

    def test_logged_in_user_is_sent_to_dashboard(self):
        User.objects.create_user(username='x', password='S3curePass!x')
        self.client.login(username='x', password='S3curePass!x')
        self.assertRedirects(self.client.get(reverse('register')), reverse('dashboard'))


class DynamicDashboardTests(TestCase):
    """Challenge C: dashboard widgets switch by role."""

    def setUp(self):
        from django.contrib.auth.models import Group
        for name in ('Student', 'Lecturer', 'Admin'):
            Group.objects.create(name=name)
        self.student = User.objects.create_user(username='stu', password='S3curePass!x')
        self.student.groups.add(Group.objects.get(name='Student'))
        self.lecturer = User.objects.create_user(username='lec', password='S3curePass!x')
        self.lecturer.groups.add(Group.objects.get(name='Lecturer'))
        self.admin = User.objects.create_user(username='adm', password='S3curePass!x', is_staff=True)
        self.admin.groups.add(Group.objects.get(name='Admin'))
        self.norole = User.objects.create_user(username='nobody', password='S3curePass!x')

    def dash(self, username):
        self.client.login(username=username, password='S3curePass!x')
        return self.client.get(reverse('dashboard'))

    def test_student_sees_only_my_requests(self):
        r = self.dash('stu')
        self.assertContains(r, 'My Requests')
        self.assertNotContains(r, 'Review Queue')
        self.assertNotContains(r, 'User Controls')

    def test_lecturer_sees_only_review_queue(self):
        r = self.dash('lec')
        self.assertContains(r, 'Review Queue')
        self.assertNotContains(r, 'My Requests')
        self.assertNotContains(r, 'User Controls')

    def test_admin_sees_only_user_controls(self):
        r = self.dash('adm')
        self.assertContains(r, 'User Controls')
        self.assertNotContains(r, 'My Requests')
        self.assertNotContains(r, 'Review Queue')

    def test_user_without_role_sees_notice(self):
        r = self.dash('nobody')
        self.assertContains(r, 'No role has been assigned')
        for text in ('My Requests', 'Review Queue', 'User Controls'):
            self.assertNotContains(r, text)

    def test_pending_requests_appear_in_review_queue(self):
        from internships.models import InternshipRequest
        InternshipRequest.objects.create(student=self.student, company_name='Zeta Corp', position='Tester',
            start_date=datetime.date(2027, 1, 10), end_date=datetime.date(2027, 4, 10))
        self.assertContains(self.dash('lec'), 'Zeta Corp')
