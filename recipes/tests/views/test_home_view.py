"""Tests of the home view."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Tag, Follow

User = get_user_model()


class HomeViewTestCase(TestCase):
    """Tests of the home view."""

    fixtures = ['recipes/tests/fixtures/default_user.json']

    def setUp(self):
        self.url = reverse('home')
        self.user = User.objects.get(username='@johndoe')
        self.tag_breakfast = Tag.objects.create(name="Breakfast")
        self.tag_dinner = Tag.objects.create(name="Dinner")

    def test_home_url(self):
        self.assertEqual(self.url, '/')

    def test_get_home(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_home_accessible_when_logged_in(self):
        """Home page should be accessible to logged-in users."""
        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_home_redirect_chain_when_logged_in(self):
        """Test that logged-in users correctly resolve home without redirect issues."""
        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_home_context_variables(self):
        """Test that all required context variables are present."""
        response = self.client.get(self.url)
        context = response.context

        self.assertIn('recipes', context)
        self.assertIn('popular_recipes', context)
        self.assertIn('newest_recipes', context)
        self.assertIn('followed_recipes', context)
        self.assertIn('has_search', context)
        self.assertIn('query', context)
        self.assertIn('ingredients_raw', context)
        self.assertIn('selected_tag', context)

    def test_keyword_search_by_title(self):
        """Test searching recipes by title keyword."""
        recipe1 = Recipe.objects.create(
            title="Chicken Pasta",
            ingredients="chicken, pasta",
            steps="Cook it",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Beef Stew",
            ingredients="beef, vegetables",
            steps="Stew it",
            author=self.user
        )

        response = self.client.get(self.url, {'q': 'chicken'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)
        self.assertTrue(response.context['has_search'])

    def test_keyword_search_by_ingredients(self):
        """Test searching recipes by ingredients keyword."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice, lemon",
            steps="Cook it",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="Cook it",
            author=self.user
        )

        response = self.client.get(self.url, {'q': 'rice'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_keyword_search_by_steps(self):
        """Test searching recipes by steps keyword."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="Boil water and add pasta",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="ingredients",
            steps="Fry the meat",
            author=self.user
        )

        response = self.client.get(self.url, {'q': 'boil'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_ingredient_search_single(self):
        """Test searching by single ingredient."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="Cook it",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="Cook it",
            author=self.user
        )

        response = self.client.get(self.url, {'ingredients': 'chicken'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)
        self.assertTrue(response.context['has_search'])

    def test_ingredient_search_multiple_or_logic(self):
        """Test searching by multiple ingredients with OR logic."""
        recipe1 = Recipe.objects.create(
            title="Recipe 1",
            ingredients="chicken, rice",
            steps="Cook it",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Recipe 2",
            ingredients="beef, potatoes",
            steps="Cook it",
            author=self.user
        )
        recipe3 = Recipe.objects.create(
            title="Recipe 3",
            ingredients="pasta, cheese",
            steps="Cook it",
            author=self.user
        )

        # Search for chicken OR beef - should return recipe1 and recipe2
        response = self.client.get(self.url, {'ingredients': 'chicken, beef'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertIn(recipe2, recipes)
        self.assertNotIn(recipe3, recipes)

    def test_tag_filtering(self):
        """Test filtering recipes by tag."""
        recipe1 = Recipe.objects.create(
            title="Breakfast Recipe",
            ingredients="eggs, bread",
            steps="Cook it",
            author=self.user
        )
        recipe1.tags.add(self.tag_breakfast)

        recipe2 = Recipe.objects.create(
            title="Dinner Recipe",
            ingredients="meat, vegetables",
            steps="Cook it",
            author=self.user
        )
        recipe2.tags.add(self.tag_dinner)

        response = self.client.get(self.url, {'tag': 'Breakfast'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)
        self.assertEqual(response.context['selected_tag'], 'Breakfast')

    def test_combined_search_keyword_and_ingredients(self):
        """Test combining keyword search with ingredient search."""
        recipe1 = Recipe.objects.create(
            title="Chicken Pasta",
            ingredients="chicken, pasta, garlic",
            steps="Cook it",
            author=self.user
        )
        recipe2 = Recipe.objects.create(
            title="Beef Pasta",
            ingredients="beef, pasta",
            steps="Cook it",
            author=self.user
        )

        # Search for "chicken" keyword AND "pasta" ingredient
        response = self.client.get(self.url, {'q': 'chicken', 'ingredients': 'pasta'})
        recipes = list(response.context['recipes'])

        self.assertIn(recipe1, recipes)
        self.assertNotIn(recipe2, recipes)

    def test_pagination(self):
        """Test pagination of search results."""
        # Create 15 recipes
        for i in range(15):
            Recipe.objects.create(
                title=f"Recipe {i}",
                ingredients="ingredients",
                steps="steps",
                author=self.user
            )

        # First page should have 12 recipes
        response = self.client.get(self.url, {'q': 'Recipe', 'page': 1})
        self.assertEqual(len(response.context['recipes']), 12)
        self.assertIsNotNone(response.context['paginator'])
        self.assertTrue(response.context['has_search'])

    def test_pagination_second_page(self):
        """Test accessing second page of results."""
        for i in range(15):
            Recipe.objects.create(
                title=f"Recipe {i}",
                ingredients="ingredients",
                steps="steps",
                author=self.user
            )

        response = self.client.get(self.url, {'q': 'Recipe', 'page': 2})
        self.assertEqual(len(response.context['recipes']), 3)
        self.assertTrue(response.context['has_search'])

    def test_result_count(self):
        """Test that result count is displayed correctly."""
        for i in range(5):
            Recipe.objects.create(
                title=f"Recipe {i}",
                ingredients="ingredients",
                steps="steps",
                author=self.user
            )

        response = self.client.get(self.url, {'q': 'Recipe'})
        self.assertEqual(response.context['result_count'], 5)

    def test_no_search_no_pagination(self):
        """Test that pagination is not applied when there's no search."""
        Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(self.url)
        self.assertFalse(response.context['has_search'])
        self.assertIsNone(response.context['paginator'])
        self.assertIsNone(response.context['result_count'])

    def test_popular_recipes_displayed(self):
        """Test that popular recipes are included in context."""
        Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(self.url)
        popular = response.context['popular_recipes']
        self.assertIsNotNone(popular)

    def test_newest_recipes_displayed(self):
        """Test that newest recipes are included in context."""
        Recipe.objects.create(
            title="Recipe 1",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )

        response = self.client.get(self.url)
        newest = response.context['newest_recipes']
        self.assertIsNotNone(newest)

    def test_followed_recipes_when_not_logged_in(self):
        """Test that followed_recipes is None when user is not logged in."""
        response = self.client.get(self.url)
        self.assertIsNone(response.context['followed_recipes'])

    def test_followed_recipes_when_logged_in_no_follows(self):
        """Test that followed_recipes is None when user has no follows."""
        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url)
        self.assertIsNone(response.context['followed_recipes'])

    def test_followed_recipes_when_logged_in_with_follows(self):
        """Test that followed_recipes are displayed when user follows someone."""
        # Create another user
        other_user = User.objects.create_user(
            username='@otheruser',
            email='other@example.com',
            password='Password123'
        )

        # Create follow relationship
        Follow.objects.create(follower=self.user, following=other_user)

        # Create recipe by followed user
        recipe = Recipe.objects.create(
            title="Followed Recipe",
            ingredients="ingredients",
            steps="steps",
            author=other_user
        )

        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url)
        followed = response.context['followed_recipes']

        self.assertIsNotNone(followed)
        self.assertIn(recipe, followed)

    def test_empty_search_results(self):
        """Test empty search results."""
        response = self.client.get(self.url, {'q': 'nonexistent'})
        recipes = list(response.context['recipes'])
        self.assertEqual(len(recipes), 0)
        self.assertTrue(response.context['has_search'])

    def test_ingredient_list_parsing(self):
        """Test that ingredient list is properly parsed from comma-separated string."""
        response = self.client.get(self.url, {'ingredients': 'chicken, rice, lemon'})
        ingredient_list = response.context['ingredient_list']

        self.assertEqual(len(ingredient_list), 3)
        self.assertIn('chicken', ingredient_list)
        self.assertIn('rice', ingredient_list)
        self.assertIn('lemon', ingredient_list)

    def test_ingredient_list_whitespace_handling(self):
        """Test that ingredient list handles whitespace correctly."""
        response = self.client.get(self.url, {'ingredients': ' chicken , rice , lemon '})
        ingredient_list = response.context['ingredient_list']

        self.assertEqual(len(ingredient_list), 3)
        self.assertEqual(ingredient_list[0], 'chicken')
        self.assertEqual(ingredient_list[1], 'rice')
        self.assertEqual(ingredient_list[2], 'lemon')

    def test_case_insensitive_tag_search(self):
        """Test that tag search is case-insensitive."""
        recipe = Recipe.objects.create(
            title="Recipe",
            ingredients="ingredients",
            steps="steps",
            author=self.user
        )
        recipe.tags.add(self.tag_breakfast)

        # Search with lowercase
        response = self.client.get(self.url, {'tag': 'breakfast'})
        recipes = list(response.context['recipes'])
        self.assertIn(recipe, recipes)

        # Search with uppercase
        response = self.client.get(self.url, {'tag': 'BREAKFAST'})
        recipes = list(response.context['recipes'])
        self.assertIn(recipe, recipes)
