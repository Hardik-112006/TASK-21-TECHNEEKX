from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from profiles.models import Profile

User = get_user_model()

class AccountsAuthTestCase(TestCase):
    def setUp(self):
        self.register_url = reverse('accounts:register')
        self.login_url = reverse('accounts:login')
        self.logout_url = reverse('accounts:logout')
        self.home_url = reverse('accounts:home_redirect')
        self.user_data = {
            'username': 'johndoe',
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john@example.com',
            'password1': 'StrongPassword123!',
            'password2': 'StrongPassword123!',
        }

    def test_user_registration(self):
        response = self.client.post(self.register_url, self.user_data)
        self.assertRedirects(response, self.home_url)
        self.assertTrue(User.objects.filter(username='johndoe').exists())
        user = User.objects.get(username='johndoe')
        self.assertEqual(user.email, 'john@example.com')
        # Check automatic Profile creation via signal
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_duplicate_email_registration(self):
        User.objects.create_user(username='existinguser', email='john@example.com', password='Password123!')
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A user with that email address already exists.")

    def test_duplicate_username_registration(self):
        User.objects.create_user(username='johndoe', email='different@example.com', password='Password123!')
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A user with that username already exists.")

    def test_user_login_valid_username(self):
        user = User.objects.create_user(
            username='janedoe',
            email='jane@example.com',
            password='Password123!'
        )
        response = self.client.post(self.login_url, {
            'username': 'janedoe',
            'password': 'Password123!'
        })
        self.assertRedirects(response, self.home_url)

    def test_user_login_valid_email(self):
        user = User.objects.create_user(
            username='janedoe',
            email='jane@example.com',
            password='Password123!'
        )
        response = self.client.post(self.login_url, {
            'username': 'jane@example.com',
            'password': 'Password123!'
        })
        self.assertRedirects(response, self.home_url)

    def test_open_redirect_prevention(self):
        user = User.objects.create_user(
            username='janedoe',
            email='jane@example.com',
            password='Password123!'
        )
        # Attempt open redirect to malicious external site
        response = self.client.post(f"{self.login_url}?next=https://malicious-site.com", {
            'username': 'janedoe',
            'password': 'Password123!'
        })
        # Should safely redirect to default home_url instead of external domain
        self.assertRedirects(response, self.home_url)

    def test_user_login_invalid(self):
        User.objects.create_user(
            username='janedoe',
            email='jane@example.com',
            password='Password123!'
        )
        response = self.client.post(self.login_url, {
            'username': 'janedoe',
            'password': 'WrongPassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username/email or password.")

    def test_user_logout(self):
        user = User.objects.create_user(
            username='janedoe',
            email='jane@example.com',
            password='Password123!'
        )
        self.client.login(username='janedoe', password='Password123!')
        response = self.client.get(self.logout_url)
        self.assertRedirects(response, self.login_url)

    def test_protected_route(self):
        response = self.client.get(self.home_url)
        self.assertRedirects(response, f"{self.login_url}?next={self.home_url}")
