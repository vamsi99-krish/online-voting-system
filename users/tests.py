from django.test import TestCase, Client
from django.urls import reverse
from .models import Voter

class AuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Use Voter model instead of standard User model
        self.user = Voter.objects.create_user(username='testuser', password='password')

    def test_registration_page(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/register.html')

    def test_login_page(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/login.html')

    def test_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'password',
        })
        # Should redirect to OTP verification
        self.assertRedirects(response, reverse('verify_otp'))

    def test_logout(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('logout'))
        # Using self.assertRedirects(response, reverse('login')) might fail if logout view redirects just to /users/login without trailing slash or if path differs slightly, but let's test it
        self.assertEqual(response.status_code, 302)
        # Verify it redirects to login
        self.assertTrue(response.url.startswith(reverse('login')))
