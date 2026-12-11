from django import forms
from django.core.exceptions import ValidationError
from recipes.models import Recipe, Report, RecipeComment


class RecipeForm(forms.ModelForm):
    TIME_UNIT_CHOICES = [
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
    ]

    difficulty = forms.ChoiceField(
        choices=Recipe.difficulty_choices,
        widget=forms.RadioSelect(),
        required=False
    )

    cook_time = forms.IntegerField(
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={'min': '1', 'placeholder': 'Enter time'}),
        label='Cook time'
    )

    cook_time_unit = forms.ChoiceField(
        choices=TIME_UNIT_CHOICES,
        initial='minutes',
        required=False,
        label='Unit'
    )

    class Meta:
        model = Recipe
        fields = ["title", "ingredients", "steps", "image", "cook_time", "difficulty", "tags"]
        widgets = {
            'tags': forms.CheckboxSelectMultiple(),
        }

    def clean_ingredients(self):
        ingredients = self.cleaned_data.get('ingredients')
        if not ingredients or not ingredients.strip():
            raise ValidationError("Ingredients can't be empty.")
        if len(ingredients.strip()) < 10:
            raise ValidationError("Ingredients should be at least 10 characters long.")
        return ingredients

    def clean_steps(self):
        steps = self.cleaned_data.get('steps')
        if not steps or not steps.strip():
            raise ValidationError("Steps can't be empty.")
        if len(steps.strip()) < 10:
            raise ValidationError("Steps should be at least 10 characters long.")
        return steps


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["reason"]
        widgets = {
            "reason": forms.Textarea(attrs={"rows": 4}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = RecipeComment
        fields = ["body"]   
        widgets = {
            "body": forms.Textarea(attrs={"rows": 4}),
        }

