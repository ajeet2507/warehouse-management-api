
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
        self.technician = User.objects.create_user(
            username="technician_test",
            password="Technician@2026Secure!",
            role=User.Role.TECHNICIAN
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

    def test_admin_can_create_user(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "username": "created_user",
                "email": "created@example.com",
                "password": "CreatedUser@2026!",
                "role": "TECHNICIAN",
                "is_active": True,
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="created_user")
        self.assertTrue(user.check_password("CreatedUser@2026!"))

    def test_admin_password_reset_changes_authentication_password(self):
        target = User.objects.create_user(
            username="password_target",
            password="OldPassword@2026!",
            role=User.Role.AUDITOR
        )
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/v1/auth/users/{target.id}/",
            {
                "email": target.email,
                "role": "AUDITOR",
                "is_active": True,
                "password": "ResetPassword@2026!",
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        target.refresh_from_db()
        self.assertTrue(target.check_password("ResetPassword@2026!"))

        login_response = self.client.post(
            "/api/v1/auth/login/",
            {
                "username": "password_target",
                "password": "ResetPassword@2026!",
            },
            format="json"
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)

    def test_blank_password_does_not_change_existing_password(self):
        target = User.objects.create_user(
            username="blank_password_target",
            password="ExistingPassword@2026!",
            role=User.Role.TECHNICIAN
        )
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/v1/auth/users/{target.id}/",
            {
                "email": "blank-target@example.com",
                "role": "TECHNICIAN",
                "is_active": True,
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        target.refresh_from_db()
        self.assertTrue(target.check_password("ExistingPassword@2026!"))

    def test_non_admin_cannot_manage_users(self):
        for user in (self.auditor, self.technician):
            self.client.force_authenticate(user=user)
            response = self.client.get("/api/v1/auth/users/")
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_cannot_deactivate_self(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/v1/auth/users/{self.admin.id}/",
            {"is_active": False},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_admin_can_deactivate_another_user(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"/api/v1/auth/users/{self.auditor.id}/",
            {"is_active": False},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.auditor.refresh_from_db()
        self.assertFalse(self.auditor.is_active)
