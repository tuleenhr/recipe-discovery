"""Tests for the dashboard view."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Favorite, Tag

User = get_user_model()


class DashboardViewTestCase(TestCase):
    """Tests for the dashboard view."""

    fixtures = ['recipes/tests/fixtures/default_user.json']

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.url = reverse('dashboard')

    def test_dashboard_url(self):
        """Test that the dashboard URL is correct."""
        self.assertEqual(self.url, '/dashboard/')

    def test_dashboard_requires_login(self):
        """Test that dashboard requires authentication."""
        response = self.client.get(self.url)
        self.assertRedirects(response, f'/log_in/?next={self.url}')

    def test_dashboard_accessible_when_logged_in(self):
        """Test that dashboard is accessible when logged in."""
        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_dashboard_shows_user_recipes(self):
        """Test that dashboard displays user's own recipes."""
        self.client.login(username=self.user.username, password="Password123")

        recipe = Recipe.objects.create(
            title="My Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(self.url)
        self.assertIn('my_recipes', response.context)
        self.assertIn(recipe, response.context['my_recipes'])

    def test_dashboard_shows_favorited_recipes(self):
        """Test that dashboard displays user's favorited recipes."""
        self.client.login(username=self.user.username, password="Password123")

        other_user = User.objects.create_user(
            username='@otheruser',
            email='other@example.com',
            password='Password123'
        )

        recipe = Recipe.objects.create(
            title="Favorited Recipe",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        Favorite.objects.create(user=self.user, recipe=recipe)

        response = self.client.get(self.url)
        self.assertIn('favorited_recipes', response.context)
        self.assertIn(recipe, response.context['favorited_recipes'])

    def test_dashboard_empty_state_no_recipes(self):
        """Test that dashboard shows empty state when user has no recipes."""
        self.client.login(username=self.user.username, password="Password123")

        response = self.client.get(self.url)
        self.assertIn('my_recipes', response.context)
        self.assertEqual(response.context['my_recipes'].count(), 0)

    def test_dashboard_empty_state_no_favorites(self):
        """Test that dashboard shows empty state when user has no favorites."""
        self.client.login(username=self.user.username, password="Password123")

        response = self.client.get(self.url)
        self.assertIn('favorited_recipes', response.context)
        self.assertEqual(response.context['favorited_recipes'].count(), 0)

    def test_dashboard_orders_recipes_by_created_at(self):
        """Test that recipes are ordered by creation date (newest first)."""
        self.client.login(username=self.user.username, password="Password123")

        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(self.url)
        my_recipes = list(response.context['my_recipes'])

        # Most recent should be first
        self.assertEqual(my_recipes[0], recipe2)
        self.assertEqual(my_recipes[1], recipe1)

    def test_dashboard_orders_favorites_by_created_at(self):
        """Test that favorited recipes are ordered by favorite creation date."""
        self.client.login(username=self.user.username, password="Password123")

        other_user = User.objects.create_user(
            username='@otheruser',
            email='other@example.com',
            password='Password123'
        )

        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        # Favorite in order
        favorite1 = Favorite.objects.create(user=self.user, recipe=recipe1)
        favorite2 = Favorite.objects.create(user=self.user, recipe=recipe2)

        response = self.client.get(self.url)
        favorited_recipes = list(response.context['favorited_recipes'])

        # Most recently favorited should be first
        self.assertEqual(favorited_recipes[0], recipe2)
        self.assertEqual(favorited_recipes[1], recipe1)

    def test_dashboard_includes_favorited_recipe_ids(self):
        """Test that dashboard includes favorited recipe IDs for template."""
        self.client.login(username=self.user.username, password="Password123")

        recipe = Recipe.objects.create(
            title="Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        Favorite.objects.create(user=self.user, recipe=recipe)

        response = self.client.get(self.url)
        self.assertIn('favorited_recipe_ids', response.context)
        self.assertIn(recipe.id, response.context['favorited_recipe_ids'])

    def test_dashboard_only_shows_user_recipes(self):
        """Test that dashboard only shows recipes created by the user."""
        self.client.login(username=self.user.username, password="Password123")

        other_user = User.objects.create_user(
            username='@otheruser',
            email='other@example.com',
            password='Password123'
        )

        my_recipe = Recipe.objects.create(
            title="My Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        other_recipe = Recipe.objects.create(
            title="Other Recipe",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        response = self.client.get(self.url)
        my_recipes = list(response.context['my_recipes'])

        self.assertIn(my_recipe, my_recipes)
        self.assertNotIn(other_recipe, my_recipes)

    def test_dashboard_only_shows_user_favorites(self):
        """Test that dashboard only shows recipes favorited by the user."""
        self.client.login(username=self.user.username, password="Password123")

        other_user = User.objects.create_user(
            username='@otheruser',
            email='other@example.com',
            password='Password123'
        )

        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        # User favorites recipe1
        Favorite.objects.create(user=self.user, recipe=recipe1)

        # Other user favorites recipe2
        Favorite.objects.create(user=other_user, recipe=recipe2)

        response = self.client.get(self.url)
        favorited_recipes = list(response.context['favorited_recipes'])

        self.assertIn(recipe1, favorited_recipes)
        self.assertNotIn(recipe2, favorited_recipes)

