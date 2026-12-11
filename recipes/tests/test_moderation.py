from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Report

User = get_user_model()


class ReportRecipeViewTests(TestCase):
    """Tests for users reporting a recipe."""

    def setUp(self):
        # Create a user
        self.user = User.objects.create_user(
            username="@testuser",
            email="test@example.com",
            password="Password123",
        )

        # Create a recipe authored by the same user
        self.recipe = Recipe.objects.create(
            title="Test Recipe",
            ingredients="Test ingredients",
            author=self.user,
        )

    def test_get_report_form(self):
        """A logged-in user should see the report form."""
        self.client.login(username="@testuser", password="Password123")
        url = reverse("report_recipe", args=[self.recipe.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "report_recipe.html")
        self.assertIn("form", response.context)

    def test_post_valid_report(self):
        """Posting a valid report should create a Report object."""
        self.client.login(username="@testuser", password="Password123")
        url = reverse("report_recipe", args=[self.recipe.id])
        data = {"reason": "Inappropriate content"}

        before = Report.objects.count()
        response = self.client.post(url, data)
        after = Report.objects.count()

        self.assertEqual(after, before + 1)
        self.assertEqual(response.status_code, 302)  # redirect
        report = Report.objects.last()
        self.assertEqual(report.recipe, self.recipe)
        self.assertEqual(report.reporter, self.user)
        self.assertEqual(report.reason, "Inappropriate content")


class ModerationViewTests(TestCase):
    """Tests for moderation dashboard (staff-only)."""

    def setUp(self):
        # normal user
        self.user = User.objects.create_user(
            username="@normal",
            email="normal@example.com",
            password="Password123",
        )

        # staff user
        self.staff = User.objects.create_user(
            username="@staff",
            email="staff@example.com",
            password="Password123",
            is_staff=True,
        )

        # recipe
        self.recipe = Recipe.objects.create(
            title="Moderation Test Recipe",
            ingredients="Something",
            author=self.user,
        )

        # report
        self.report = Report.objects.create(
            reporter=self.user,
            recipe=self.recipe,
            reason="Bad content",
        )

    def test_normal_user_cannot_access_moderation(self):
        """Non-staff users should NOT access moderation dashboard."""
        self.client.login(username="@normal", password="Password123")
        url = reverse("moderation_reports")
        response = self.client.get(url)

        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, (302, 403))  # redirect to login

    def test_staff_can_access_moderation(self):
        """Staff users should access moderation dashboard."""
        self.client.login(username="@staff", password="Password123")
        url = reverse("moderation_reports")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "moderation_reports.html")
        self.assertIn("reports", response.context)

    def test_staff_can_update_status(self):
        """Staff should be able to update report status."""
        self.client.login(username="@staff", password="Password123")

        url = reverse("update_report_status", args=[self.report.id])
        data = {"status": "resolved"}

        response = self.client.post(url, data)

        # Must redirect back to moderation page
        self.assertEqual(response.status_code, 302)

        self.report.refresh_from_db()
        self.assertEqual(self.report.status, "resolved")