
from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin_test",
            password="Admin@2026Secure!",
            role=User.Role.ADMIN
        )

        self.auditor = User.objects.create_user(
            username="auditor_test",
            password="Auditor@2026Secure!",
            role=User.Role.AUDITOR
        )

    def test_admin_can_login(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {
                "username": "admin_test",
                "password": "Admin@2026Secure!"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_invalid_password_rejected(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {
                "username": "admin_test",
                "password": "WrongPassword@2026"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_auditor_cannot_manage_users(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.get("/api/v1/auth/users/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_refresh_token_rotation_blacklists_old_token(self):
        refresh = RefreshToken.for_user(self.admin)
        old_refresh_token = str(refresh)

        response = self.client.post(
            "/api/v1/auth/refresh/",
            {"refresh": old_refresh_token},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        new_refresh_token = response.data["refresh"]
        self.assertNotEqual(new_refresh_token, old_refresh_token)

        # Old refresh token must be rejected
        old_response = self.client.post(
            "/api/v1/auth/refresh/",
            {"refresh": old_refresh_token},
            format="json"
        )

        self.assertEqual(
            old_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_new_refresh_token_can_be_used(self):
        refresh = RefreshToken.for_user(self.admin)

        response = self.client.post(
            "/api/v1/auth/refresh/",
            {"refresh": str(refresh)},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        new_refresh_token = response.data["refresh"]

        # New refresh token should work
        second_response = self.client.post(
            "/api/v1/auth/refresh/",
            {"refresh": new_refresh_token},
            format="json"
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK
        )
