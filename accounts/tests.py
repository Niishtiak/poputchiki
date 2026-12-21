import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class AccountsAuthTests(TestCase):
    def setUp(self) -> None:
        self.username = "testuser"
        self.email = "testuser@example.com"
        self.password = "StrongPass123!"
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password,
        )

    def test_register_success_logs_in_and_normalizes_email(self) -> None:
        response = self.client.post(
            reverse("register"),
            data={
                "username": "newuser",
                "email": "  NewUser@Example.COM  ",
                "password1": "NewStrongPass123!",
                "password2": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/trips/")
        self.assertIn("_auth_user_id", self.client.session)

        created_user = User.objects.get(username="newuser")
        self.assertEqual(created_user.email, "newuser@example.com")

    def test_register_duplicate_email_fails(self) -> None:
        response = self.client.post(
            reverse("register"),
            data={
                "username": "anotheruser",
                "email": "TESTUSER@example.com",
                "password1": "NewStrongPass123!",
                "password2": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="anotheruser").exists())
        self.assertContains(
            response,
            "Пользователь с таким email уже зарегистрирован.",
        )

    def test_login_and_logout(self) -> None:
        logged_in = self.client.login(username=self.username, password=self.password)
        self.assertTrue(logged_in)

        logout_response = self.client.post(reverse("logout"))
        self.assertEqual(logout_response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_password_change_flow(self) -> None:
        self.client.login(username=self.username, password=self.password)
        new_password = "ChangedPass456!"

        response = self.client.post(
            reverse("password_change"),
            data={
                "old_password": self.password,
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )
        self.assertRedirects(response, reverse("password_change_done"))

        self.client.logout()
        self.assertTrue(self.client.login(username=self.username, password=new_password))

    def test_password_reset_full_flow(self) -> None:
        response = self.client.post(
            reverse("password_reset"),
            data={"email": self.email},
        )
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)

        reset_email = mail.outbox[0]
        self.assertIn(self.email, reset_email.to)

        match = re.search(r"https?://[^/\s]+(/accounts/reset/[^\s]+)", reset_email.body)
        self.assertIsNotNone(match, f"Ссылка сброса не найдена в письме:\n{reset_email.body}")
        reset_path = match.group(1)

        confirm_get = self.client.get(reset_path, follow=True)
        self.assertEqual(confirm_get.status_code, 200)

        new_password = "ResetPass789!"
        confirm_post = self.client.post(
            confirm_get.request["PATH_INFO"],
            data={
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )
        self.assertRedirects(confirm_post, reverse("password_reset_complete"))
        self.assertTrue(self.client.login(username=self.username, password=new_password))

    def test_password_reset_invalid_token_shows_page_without_500(self) -> None:
        response = self.client.get(
            reverse("password_reset_confirm", kwargs={"uidb64": "Mg", "token": "invalid-token"})
        )
        self.assertEqual(response.status_code, 200)