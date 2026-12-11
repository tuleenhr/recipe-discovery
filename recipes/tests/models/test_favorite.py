"""Tests for the Favorite model."""
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Favorite, Tag

User = get_user_model()


class FavoriteModelTestCase(TestCase):
    """Unit tests for the Favorite model."""

    fixtures = ['recipes/tests/fixtures/default_user.json']

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.recipe = Recipe.objects.create(
            title="Test Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

    def test_favorite_can_be_created(self):
        """Test that a favorite relationship can be created."""
        favorite = Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.assertEqual(Favorite.objects.count(), 1)
        self.assertEqual(favorite.user, self.user)
        self.assertEqual(favorite.recipe, self.recipe)

    def test_favorite_must_be_unique(self):
        """Test that a user can only favorite a recipe once."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)

        # Try to create duplicate
        duplicate = Favorite(user=self.user, recipe=self.recipe)
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_str_representation(self):
        """Test the string representation of Favorite."""
        favorite = Favorite.objects.create(user=self.user, recipe=self.recipe)
        expected = f"{self.user.username} favorited {self.recipe.title}"
        self.assertEqual(str(favorite), expected)

    def test_favorite_ordering(self):
        """Test that favorites are ordered by created_at descending."""
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        favorite1 = Favorite.objects.create(user=self.user, recipe=self.recipe)
        favorite2 = Favorite.objects.create(user=self.user, recipe=recipe2)

        favorites = list(Favorite.objects.all())
        # Most recent should be first
        self.assertEqual(favorites[0], favorite2)
        self.assertEqual(favorites[1], favorite1)

    def test_favorite_related_name(self):
        """Test that related names work correctly."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)

        # Test user.favorites
        self.assertEqual(self.user.favorites.count(), 1)

        # Test recipe.favorited_by
        self.assertEqual(self.recipe.favorited_by.count(), 1)

    def test_cascade_delete_user(self):
        """Test that favorites are deleted when user is deleted."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.user.delete()
        self.assertEqual(Favorite.objects.count(), 0)

    def test_cascade_delete_recipe(self):
        """Test that favorites are deleted when recipe is deleted."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.recipe.delete()
        self.assertEqual(Favorite.objects.count(), 0)

