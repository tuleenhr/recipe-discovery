from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Recipe, Tag
from recipes.forms import RecipeForm
from recipes.tests.helpers import LogInTester
from with_asserts.mixin import AssertHTMLMixin

User = get_user_model()


class RecipeCreateViewTestCase(TestCase, LogInTester, AssertHTMLMixin):

    fixtures = ['recipes/tests/fixtures/default_user.json']

    def setUp(self):
        self.url = reverse('recipe_create')
        self.user = User.objects.get(username='@johndoe')
        self.tag1 = Tag.objects.create(name='Vegan')
        self.tag2 = Tag.objects.create(name='Quick')
        self.form_input = {
            'title': 'Test Recipe',
            'ingredients': 'Ingredient 1\nIngredient 2\nIngredient 3',
            'steps': 'Step 1: Do this\nStep 2: Do that\nStep 3: Finish',
            'difficulty': 'easy',
            'cook_time': 30,
            'tags': [self.tag1.id, self.tag2.id]
        }

    def test_create_recipe_url(self):
        self.assertEqual(self.url, '/recipes/create/')

    def test_get_create_recipe_redirects_when_not_logged_in(self):
        response = self.client.get(self.url)
        redirect_url = reverse('log_in') + f'?next={self.url}'
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_get_create_recipe_when_logged_in(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipe_create.html')
        form = response.context['form']
        self.assertTrue(isinstance(form, RecipeForm))
        self.assertFalse(form.is_bound)

    def test_create_recipe_form_has_correct_fields(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        self.assertContains(response, 'name="title"')
        self.assertContains(response, 'name="ingredients"')
        self.assertContains(response, 'name="steps"')
        self.assertContains(response, 'name="difficulty"')
        self.assertContains(response, 'name="cook_time"')
        self.assertContains(response, 'name="tags"')

    def test_successful_recipe_creation(self):
        self.client.login(username=self.user.username, password='Password123')
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, self.form_input, follow=True)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count + 1)
        recipe = Recipe.objects.get(title='Test Recipe')
        self.assertEqual(recipe.author, self.user)
        self.assertEqual(recipe.ingredients, self.form_input['ingredients'])
        self.assertEqual(recipe.steps, self.form_input['steps'])
        self.assertEqual(recipe.difficulty, 'easy')
        self.assertEqual(recipe.cook_time, 30)
        self.assertEqual(recipe.tags.count(), 2)
        response_url = reverse('dashboard')
        self.assertRedirects(response, response_url, status_code=302, target_status_code=200)

    def test_create_recipe_with_invalid_ingredients(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['ingredients'] = ''
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipe_create.html')
        form = response.context['form']
        self.assertTrue(form.is_bound)
        self.assertTrue(form.errors)

    def test_create_recipe_with_short_ingredients(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['ingredients'] = 'short'
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count)
        form = response.context['form']
        self.assertIn('ingredients', form.errors)

    def test_create_recipe_with_invalid_steps(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['steps'] = ''
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count)
        form = response.context['form']
        self.assertTrue(form.errors)

    def test_create_recipe_with_short_steps(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['steps'] = 'short'
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count)
        form = response.context['form']
        self.assertIn('steps', form.errors)


class RecipeEditViewTestCase(TestCase, LogInTester, AssertHTMLMixin):

    fixtures = ['recipes/tests/fixtures/default_user.json', 'recipes/tests/fixtures/other_users.json']

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.other_user = User.objects.get(username='@janedoe')
        self.tag = Tag.objects.create(name='Vegan')
        self.recipe = Recipe.objects.create(
            title='Original Recipe',
            ingredients='Original ingredients text here',
            steps='Original steps text here',
            author=self.user,
            difficulty='easy',
            cook_time=20
        )
        self.recipe.tags.add(self.tag)
        self.url = reverse('recipe_edit', kwargs={'recipe_id': self.recipe.id})
        self.form_input = {
            'title': 'Updated Recipe',
            'ingredients': 'Updated ingredients text here',
            'steps': 'Updated steps text here',
            'difficulty': 'medium',
            'cook_time': 45,
            'tags': [self.tag.id]
        }

    def test_edit_recipe_url(self):
        self.assertEqual(self.url, f'/recipes/{self.recipe.id}/edit/')

    def test_get_edit_recipe_redirects_when_not_logged_in(self):
        response = self.client.get(self.url)
        redirect_url = reverse('log_in') + f'?next={self.url}'
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_get_edit_recipe_when_logged_in_as_owner(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipe_edit.html')
        form = response.context['form']
        self.assertTrue(isinstance(form, RecipeForm))
        self.assertEqual(form.instance, self.recipe)

    def test_get_edit_recipe_redirects_when_not_owner(self):
        self.client.login(username=self.other_user.username, password='Password123')
        response = self.client.get(self.url, follow=True)
        redirect_url = reverse('recipe_detail', kwargs={'recipe_id': self.recipe.id})
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_successful_recipe_edit(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.post(self.url, self.form_input, follow=True)
        self.recipe.refresh_from_db()
        self.assertEqual(self.recipe.title, 'Updated Recipe')
        self.assertEqual(self.recipe.ingredients, 'Updated ingredients text here')
        self.assertEqual(self.recipe.steps, 'Updated steps text here')
        self.assertEqual(self.recipe.difficulty, 'medium')
        self.assertEqual(self.recipe.cook_time, 45)
        response_url = reverse('dashboard')
        self.assertRedirects(response, response_url, status_code=302, target_status_code=200)

    def test_edit_recipe_with_invalid_data(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['ingredients'] = ''
        response = self.client.post(self.url, self.form_input)
        self.assertEqual(response.status_code, 200)
        self.recipe.refresh_from_db()
        self.assertEqual(self.recipe.title, 'Original Recipe')
        form = response.context['form']
        self.assertTrue(form.errors)

    def test_non_owner_cannot_edit_recipe(self):
        self.client.login(username=self.other_user.username, password='Password123')
        response = self.client.post(self.url, self.form_input, follow=True)
        self.recipe.refresh_from_db()
        self.assertEqual(self.recipe.title, 'Original Recipe')


class RecipeDeleteViewTestCase(TestCase, LogInTester):

    fixtures = ['recipes/tests/fixtures/default_user.json', 'recipes/tests/fixtures/other_users.json']

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.other_user = User.objects.get(username='@janedoe')
        self.recipe = Recipe.objects.create(
            title='Recipe to Delete',
            ingredients='Some ingredients here',
            steps='Some steps here',
            author=self.user
        )
        self.url = reverse('recipe_delete', kwargs={'recipe_id': self.recipe.id})

    def test_delete_recipe_url(self):
        self.assertEqual(self.url, f'/recipes/{self.recipe.id}/delete/')

    def test_get_delete_recipe_redirects_when_not_logged_in(self):
        response = self.client.get(self.url)
        redirect_url = reverse('log_in') + f'?next={self.url}'
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_get_delete_recipe_confirmation_as_owner(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipe_confirm_delete.html')
        self.assertEqual(response.context['recipe'], self.recipe)

    def test_get_delete_recipe_redirects_when_not_owner(self):
        self.client.login(username=self.other_user.username, password='Password123')
        response = self.client.get(self.url, follow=True)
        redirect_url = reverse('recipe_detail', kwargs={'recipe_id': self.recipe.id})
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_successful_recipe_deletion(self):
        self.client.login(username=self.user.username, password='Password123')
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, follow=True)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count - 1)
        self.assertFalse(Recipe.objects.filter(id=self.recipe.id).exists())
        response_url = reverse('dashboard')
        self.assertRedirects(response, response_url, status_code=302, target_status_code=200)

    def test_non_owner_cannot_delete_recipe(self):
        self.client.login(username=self.other_user.username, password='Password123')
        before_count = Recipe.objects.count()
        response = self.client.post(self.url, follow=True)
        after_count = Recipe.objects.count()
        self.assertEqual(after_count, before_count)
        self.assertTrue(Recipe.objects.filter(id=self.recipe.id).exists())


class RecipeDetailViewTestCase(TestCase, AssertHTMLMixin):

    fixtures = ['recipes/tests/fixtures/default_user.json', 'recipes/tests/fixtures/other_users.json']

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.other_user = User.objects.get(username='@janedoe')
        self.tag1 = Tag.objects.create(name='Vegan')
        self.tag2 = Tag.objects.create(name='Quick')
        self.recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='Ingredient 1\nIngredient 2',
            steps='Step 1\nStep 2',
            author=self.user,
            difficulty='medium',
            cook_time=30
        )
        self.recipe.tags.add(self.tag1, self.tag2)
        self.url = reverse('recipe_detail', kwargs={'recipe_id': self.recipe.id})

    def test_recipe_detail_url(self):
        self.assertEqual(self.url, f'/recipes/{self.recipe.id}/')

    def test_get_recipe_detail(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipe_detail.html')
        self.assertEqual(response.context['recipe'], self.recipe)

    def test_recipe_detail_displays_title(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Test Recipe')

    def test_recipe_detail_displays_ingredients(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Ingredient 1')
        self.assertContains(response, 'Ingredient 2')

    def test_recipe_detail_displays_steps(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Step 1')
        self.assertContains(response, 'Step 2')

    def test_recipe_detail_displays_difficulty(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Medium')

    def test_recipe_detail_displays_cook_time(self):
        response = self.client.get(self.url)
        self.assertContains(response, '30 minutes')

    def test_recipe_detail_displays_tags(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Vegan')
        self.assertContains(response, 'Quick')

    def test_recipe_detail_displays_author(self):
        response = self.client.get(self.url)
        self.assertContains(response, self.user.username)

    def test_recipe_detail_shows_edit_delete_buttons_for_owner(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        edit_url = reverse('recipe_edit', kwargs={'recipe_id': self.recipe.id})
        delete_url = reverse('recipe_delete', kwargs={'recipe_id': self.recipe.id})
        self.assertContains(response, edit_url)
        self.assertContains(response, delete_url)

    def test_recipe_detail_hides_edit_delete_buttons_for_non_owner(self):
        self.client.login(username=self.other_user.username, password='Password123')
        response = self.client.get(self.url)
        edit_url = reverse('recipe_edit', kwargs={'recipe_id': self.recipe.id})
        delete_url = reverse('recipe_delete', kwargs={'recipe_id': self.recipe.id})
        self.assertNotContains(response, edit_url)
        self.assertNotContains(response, delete_url)

    def test_recipe_detail_without_optional_fields(self):
        recipe_no_optional = Recipe.objects.create(
            title='Simple Recipe',
            ingredients='Simple ingredients',
            steps='Simple steps',
            author=self.user
        )
        url = reverse('recipe_detail', kwargs={'recipe_id': recipe_no_optional.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Simple Recipe')
