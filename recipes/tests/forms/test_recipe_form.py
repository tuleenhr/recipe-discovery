from django.test import TestCase
from recipes.forms import RecipeForm
from recipes.models import Tag


class RecipeFormTestCase(TestCase):

    def setUp(self):
        self.tag1 = Tag.objects.create(name='Vegan')
        self.tag2 = Tag.objects.create(name='Quick')
        self.form_input = {
            'title': 'Test Recipe',
            'ingredients': 'Ingredient 1\nIngredient 2\nIngredient 3',
            'steps': 'Step 1: Do this\nStep 2: Do that\nStep 3: Finish',
            'difficulty': 'easy',
            'cook_time': 30,
            'cook_time_unit': 'minutes',
            'tags': [self.tag1.id, self.tag2.id]
        }

    def test_form_has_necessary_fields(self):
        form = RecipeForm()
        self.assertIn('title', form.fields)
        self.assertIn('ingredients', form.fields)
        self.assertIn('steps', form.fields)
        self.assertIn('image', form.fields)
        self.assertIn('cook_time', form.fields)
        self.assertIn('difficulty', form.fields)
        self.assertIn('tags', form.fields)
        self.assertIn('cook_time_unit', form.fields)

    def test_valid_recipe_form(self):
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_bound)
        self.assertTrue(form.is_valid())

    def test_form_rejects_blank_title(self):
        self.form_input['title'] = ''
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_form_rejects_blank_ingredients(self):
        self.form_input['ingredients'] = ''
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('ingredients', form.errors)

    def test_form_rejects_whitespace_only_ingredients(self):
        self.form_input['ingredients'] = '   \n   \n   '
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('ingredients', form.errors)

    def test_form_rejects_short_ingredients(self):
        self.form_input['ingredients'] = 'short'
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('ingredients', form.errors)

    def test_form_accepts_ingredients_exactly_10_chars(self):
        self.form_input['ingredients'] = 'a' * 10
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_form_rejects_blank_steps(self):
        self.form_input['steps'] = ''
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('steps', form.errors)

    def test_form_rejects_whitespace_only_steps(self):
        self.form_input['steps'] = '   \n   \n   '
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('steps', form.errors)

    def test_form_rejects_short_steps(self):
        self.form_input['steps'] = 'short'
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('steps', form.errors)

    def test_form_accepts_steps_exactly_10_chars(self):
        self.form_input['steps'] = 'a' * 10
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_difficulty_field_not_required(self):
        self.form_input.pop('difficulty')
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_form_accepts_valid_difficulty_choices(self):
        for difficulty in ['easy', 'medium', 'hard']:
            self.form_input['difficulty'] = difficulty
            form = RecipeForm(data=self.form_input)
            self.assertTrue(form.is_valid())

    def test_cook_time_not_required(self):
        self.form_input.pop('cook_time')
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_cook_time_rejects_negative_values(self):
        self.form_input['cook_time'] = -10
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('cook_time', form.errors)

    def test_cook_time_rejects_zero(self):
        self.form_input['cook_time'] = 0
        form = RecipeForm(data=self.form_input)
        self.assertFalse(form.is_valid())
        self.assertIn('cook_time', form.errors)

    def test_cook_time_accepts_positive_values(self):
        self.form_input['cook_time'] = 45
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_cook_time_unit_has_correct_choices(self):
        form = RecipeForm()
        expected_choices = [('minutes', 'Minutes'), ('hours', 'Hours')]
        self.assertEqual(form.fields['cook_time_unit'].choices, expected_choices)

    def test_cook_time_unit_defaults_to_minutes(self):
        form = RecipeForm()
        self.assertEqual(form.fields['cook_time_unit'].initial, 'minutes')

    def test_tags_not_required(self):
        self.form_input.pop('tags')
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_form_accepts_multiple_tags(self):
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_form_saves_correctly(self):
        form = RecipeForm(data=self.form_input)
        self.assertTrue(form.is_valid())
        recipe = form.save(commit=False)
        self.assertEqual(recipe.title, 'Test Recipe')
        self.assertEqual(recipe.ingredients, self.form_input['ingredients'])
        self.assertEqual(recipe.steps, self.form_input['steps'])
        self.assertEqual(recipe.difficulty, 'easy')
        self.assertEqual(recipe.cook_time, 30)
