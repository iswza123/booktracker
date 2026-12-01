from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class SignUpTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {"username": "newreader", "password1": "a-Strong-pass-123", "password2": "a-Strong-pass-123"},
        )
        self.assertRedirects(response, reverse("book-list"))
        self.assertTrue(get_user_model().objects.filter(username="newreader").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("signup"),
            {"username": "newreader", "password1": "a-Strong-pass-123", "password2": "different"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(get_user_model().objects.filter(username="newreader").exists())
