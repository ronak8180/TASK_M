from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from tasks.models import Task

from .forms import ProfileUpdateForm
from .models import Profile


class AccountWorkflowTests(TestCase):
    def test_registration_page_renders_form(self):
        response = self.client.get(reverse('accounts:register'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create Account')
        self.assertContains(response, 'name="username"')

    def test_registration_creates_user_and_profile(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'phone': '1234567890',
            'address': 'Test address',
            'password1': 'StrongPass!927',
            'password2': 'StrongPass!927',
        })

        self.assertRedirects(response, reverse('accounts:login'))
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertEqual(user.profile.phone, '1234567890')

    def test_registration_rejects_duplicate_username(self):
        User.objects.create_user(
            username='existing_user',
            password='StrongPass!927',
        )

        response = self.client.post(reverse('accounts:register'), {
            'username': 'existing_user',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': 'StrongPass!927',
            'password2': 'StrongPass!927',
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn('username', response.context['form'].errors)

    def test_profile_form_save_false_does_not_persist_changes(self):
        user = User.objects.create_user(
            username='profile_user',
            email='old@example.com',
            password='StrongPass!927',
        )
        profile = Profile.objects.create(user=user, phone='111')
        form = ProfileUpdateForm(
            data={
                'first_name': 'Updated',
                'last_name': 'Person',
                'email': 'updated@example.com',
                'phone': '222',
                'address': 'New address',
            },
            instance=profile,
            user=user,
        )

        self.assertTrue(form.is_valid())
        form.save(commit=False)

        user.refresh_from_db()
        profile.refresh_from_db()
        self.assertEqual(user.email, 'old@example.com')
        self.assertEqual(profile.phone, '111')

    def test_login_redirects_to_personalized_dashboard(self):
        user = User.objects.create_user(
            username='task_user',
            password='StrongPass!927',
        )
        task = Task.objects.create(owner=user, title='My private task')

        response = self.client.post(reverse('accounts:login'), {
            'username': 'task_user',
            'password': 'StrongPass!927',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('accounts:dashboard'))
        response = self.client.get(reverse('accounts:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My Dashboard')
        self.assertContains(response, task.title)
        self.assertEqual(response.context['total_tasks'], 1)

    def test_invalid_login_does_not_authenticate_user(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'missing',
            'password': 'WrongPass!927',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_ignores_external_next_url(self):
        User.objects.create_user(
            username='safe_redirect_user',
            password='StrongPass!927',
        )

        response = self.client.post(
            f"{reverse('accounts:login')}?next=https://example.com",
            {
                'username': 'safe_redirect_user',
                'password': 'StrongPass!927',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('accounts:dashboard'))
