"""Extended tests for filtering view functionality."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Tag
from recipes.views.filtering_view import (
    get_filtered_recipes,
    get_popular_recipes,
    get_newest_recipes,
    get_followed_recipes_for_user,
    get_ingredient_suggestions,
    get_tag_suggestions,
)

User = get_user_model()


class FilteringFunctionsTestCase(TestCase):
    """Tests for filtering helper functions."""

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass")
        self.tag_breakfast = Tag.objects.create(name="Breakfast")
        self.tag_dinner = Tag.objects.create(name="Dinner")
        self.tag_vegan = Tag.objects.create(name="Vegan")

    def test_get_filtered_recipes_no_filters(self):
        """Test get_filtered_recipes with no filters returns all recipes."""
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

        recipes, ingredient_list = get_filtered_recipes()

        self.assertEqual(recipes.count(), 2)
        self.assertEqual(ingredient_list, [])

    def test_get_filtered_recipes_keyword_title(self):
        """Test keyword search by title."""
        recipe1 = Recipe.objects.create(
            title="Chicken Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Beef Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        recipes, _ = get_filtered_recipes(query="Chicken")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_get_filtered_recipes_keyword_ingredients(self):
        """Test keyword search by ingredients."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="steps",
            author=self.user
        )

        recipes, _ = get_filtered_recipes(query="rice")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_get_filtered_recipes_keyword_steps(self):
        """Test keyword search by steps."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="Boil water first",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="Fry the meat",
            author=self.user
        )

        recipes, _ = get_filtered_recipes(query="boil")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_get_filtered_recipes_ingredient_single(self):
        """Test ingredient search with single ingredient."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="steps",
            author=self.user
        )

        recipes, ingredient_list = get_filtered_recipes(ingredients_raw="chicken")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)
        self.assertEqual(ingredient_list, ['chicken'])

    def test_get_filtered_recipes_ingredient_multiple_or(self):
        """Test ingredient search with multiple ingredients (OR logic)."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="steps",
            author=self.user
        )
        recipe3 = Recipe.objects.create(
            title="Recipe 3",
            ingredients="pasta, cheese",
            steps="steps",
            author=self.user
        )

        # Search for chicken OR beef - should return recipe1 and recipe2
        recipes, ingredient_list = get_filtered_recipes(ingredients_raw="chicken, beef")

        self.assertIn(recipe1, recipes)
        self.assertIn(recipe2, recipes)
        self.assertNotIn(recipe3, recipes)
        self.assertEqual(len(ingredient_list), 2)

    def test_get_filtered_recipes_tag_filter(self):
        """Test tag filtering."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe1.tags.add(self.tag_breakfast)

        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2.tags.add(self.tag_dinner)

        recipes, _ = get_filtered_recipes(tag="Breakfast")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_get_filtered_recipes_combined_filters(self):
        """Test combining multiple filters."""
        recipe1 = Recipe.objects.create(
            title="Chicken Breakfast",
            ingredients="chicken, eggs",
            steps="steps",
            author=self.user
        )
        recipe1.tags.add(self.tag_breakfast)

        recipe2 = Recipe.objects.create(
            title="Beef Breakfast",
            ingredients="beef, eggs",
            steps="steps",
            author=self.user
        )
        recipe2.tags.add(self.tag_breakfast)

        # Search for "chicken" keyword AND "Breakfast" tag
        recipes, _ = get_filtered_recipes(query="chicken", tag="Breakfast")

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_get_popular_recipes(self):
        """Test get_popular_recipes returns recipes."""
        for i in range(10):
            Recipe.objects.create(
                title=f"Recipe {i}",
                ingredients="ingredients",
                steps="steps",
                author=self.user
            )

        popular = get_popular_recipes(limit=5)
        self.assertEqual(len(popular), 5)

    def test_get_newest_recipes(self):
        """Test get_newest_recipes returns newest recipes."""
        for i in range(10):
            Recipe.objects.create(
                title=f"Recipe {i}",
                ingredients="ingredients",
                steps="steps",
                author=self.user
            )

        newest = get_newest_recipes(limit=5)
        self.assertEqual(len(newest), 5)

    def test_get_ingredient_suggestions(self):
        """Test get_ingredient_suggestions returns recipes with ingredients."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="steps",
            author=self.user
        )

        suggestions = get_ingredient_suggestions(['chicken'], limit=5)

        self.assertIsNotNone(suggestions)
        self.assertIn(recipe1, suggestions)
        self.assertNotIn(recipe2, suggestions)

    def test_get_ingredient_suggestions_empty_list(self):
        """Test get_ingredient_suggestions with empty list returns None."""
        suggestions = get_ingredient_suggestions([])
        self.assertIsNone(suggestions)

    def test_get_tag_suggestions(self):
        """Test get_tag_suggestions returns recipes with tag."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe1.tags.add(self.tag_breakfast)

        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2.tags.add(self.tag_dinner)

        suggestions = get_tag_suggestions("Breakfast", limit=5)

        self.assertIsNotNone(suggestions)
        self.assertIn(recipe1, suggestions)
        self.assertNotIn(recipe2, suggestions)

    def test_get_tag_suggestions_empty_tag(self):
        """Test get_tag_suggestions with empty tag returns None."""
        suggestions = get_tag_suggestions("")
        self.assertIsNone(suggestions)

    def test_get_followed_recipes_for_user_not_authenticated(self):
        """Test get_followed_recipes_for_user returns None for anonymous user."""
        result = get_followed_recipes_for_user(None)
        self.assertIsNone(result)

    def test_get_followed_recipes_for_user_no_follows(self):
        """Test get_followed_recipes_for_user returns None when user has no follows."""
        result = get_followed_recipes_for_user(self.user)
        self.assertIsNone(result)

    def test_get_followed_recipes_for_user_with_follows(self):
        """Test get_followed_recipes_for_user returns recipes from followed users."""
        from recipes.models import Follow

        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='pass'
        )

        Follow.objects.create(follower=self.user, following=other_user)

        recipe = Recipe.objects.create(
            title="Followed Recipe",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        result = get_followed_recipes_for_user(self.user, limit=5)

        self.assertIsNotNone(result)
        self.assertIn(recipe, result)


class RecipeListViewExtendedTestCase(TestCase):
    """Extended tests for recipe_list view with difficulty and sorting."""

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass")
        self.tag_breakfast = Tag.objects.create(name="Breakfast")
        self.tag_dinner = Tag.objects.create(name="Dinner")

    def test_difficulty_filtering_easy(self):
        """Test filtering recipes by easy difficulty."""
        recipe1 = Recipe.objects.create(
            title="Easy Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="easy"
        )
        recipe2 = Recipe.objects.create(
            title="Medium Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="medium"
        )

        response = self.client.get(reverse('recipe_list'), {'difficulty': 'easy'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_difficulty_filtering_medium(self):
        """Test filtering recipes by medium difficulty."""
        recipe1 = Recipe.objects.create(
            title="Easy Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="easy"
        )
        recipe2 = Recipe.objects.create(
            title="Medium Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="medium"
        )

        response = self.client.get(reverse('recipe_list'), {'difficulty': 'medium'})
        recipes = list(response.context['recipes'])

        self.assertNotIn(recipe1, recipes)
        self.assertIn(recipe2, recipes)

    def test_cook_time_sorting_ascending(self):
        """Test sorting recipes by cook time ascending."""
        recipe1 = Recipe.objects.create(
            title="Long Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=120
        )
        recipe2 = Recipe.objects.create(
            title="Short Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=30
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'cook_time_asc'})
        recipes = list(response.context['recipes'])

        # Shortest first
        self.assertEqual(recipes[0], recipe2)
        self.assertEqual(recipes[1], recipe1)

    def test_cook_time_sorting_descending(self):
        """Test sorting recipes by cook time descending."""
        recipe1 = Recipe.objects.create(
            title="Long Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=120
        )
        recipe2 = Recipe.objects.create(
            title="Short Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=30
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'cook_time_desc'})
        recipes = list(response.context['recipes'])

        # Longest first
        self.assertEqual(recipes[0], recipe1)
        self.assertEqual(recipes[1], recipe2)

    def test_cook_time_sorting_excludes_null(self):
        """Test that cook time sorting excludes recipes with null cook_time."""
        recipe1 = Recipe.objects.create(
            title="Recipe with Time",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=30
        )
        recipe2 = Recipe.objects.create(
            title="Recipe without Time",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            cook_time=None
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'cook_time_asc'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_combined_filters_difficulty_and_tag(self):
        """Test combining difficulty filter with tag filter."""
        recipe1 = Recipe.objects.create(
            title="Easy Breakfast",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="easy"
        )
        recipe1.tags.add(self.tag_breakfast)

        recipe2 = Recipe.objects.create(
            title="Easy Dinner",
            ingredients="ingredients",
            steps="steps",
            author=self.user,
            difficulty="easy"
        )
        recipe2.tags.add(self.tag_dinner)

        response = self.client.get(reverse('recipe_list'), {
            'difficulty': 'easy',
            'tag': 'Breakfast'
        })
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_sorting_newest(self):
        """Test sorting by newest."""
        recipe1 = Recipe.objects.create(
            title="Old Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="New Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'newest'})
        recipes = list(response.context['recipes'])

        # Newest first
        self.assertEqual(recipes[0], recipe2)
        self.assertEqual(recipes[1], recipe1)

    def test_sorting_oldest(self):
        """Test sorting by oldest."""
        recipe1 = Recipe.objects.create(
            title="Old Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="New Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'oldest'})
        recipes = list(response.context['recipes'])

        # Oldest first
        self.assertEqual(recipes[0], recipe1)
        self.assertEqual(recipes[1], recipe2)

    def test_sorting_az(self):
        """Test sorting alphabetically A-Z."""
        recipe1 = Recipe.objects.create(
            title="Apple Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Banana Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'az'})
        recipes = list(response.context['recipes'])

        self.assertEqual(recipes[0], recipe1)
        self.assertEqual(recipes[1], recipe2)

    def test_sorting_za(self):
        """Test sorting alphabetically Z-A."""
        recipe1 = Recipe.objects.create(
            title="Apple Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Banana Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(reverse('recipe_list'), {'sort': 'za'})
        recipes = list(response.context['recipes'])

        self.assertEqual(recipes[0], recipe2)
        self.assertEqual(recipes[1], recipe1)