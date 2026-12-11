from django.conf import settings
from django.db import models
from django.utils import timezone


class Tag(models.Model):
    name = models.CharField(max_length=20)

    def __str__(self):
        return self.name


class Recipe(models.Model):
    difficulty_easy = 'easy'
    difficulty_medium = 'medium'
    difficulty_hard = 'hard'

    difficulty_choices = [
        (difficulty_easy, 'Easy'),
        (difficulty_medium, 'Medium'),
        (difficulty_hard, 'Hard'),
    ]

    title = models.CharField(max_length=100, blank=False)
    ingredients = models.TextField(blank=False)
    steps = models.TextField(blank=False)
    image = models.ImageField(upload_to='recipe_images/', blank=True, null=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipes",
    )
    cook_time = models.IntegerField(blank=True, null=True, help_text="Cook time in minutes")
    difficulty = models.CharField(
        max_length=10,
        choices=difficulty_choices,
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    tags = models.ManyToManyField(Tag, blank=True)

    def __str__(self):
        return self.title

    def get_cook_time_display(self):
        """Return formatted cook time string (e.g., '2 hours 30 minutes' or '45 minutes')"""
        if not self.cook_time:
            return None

        hours = self.cook_time // 60
        minutes = self.cook_time % 60

        parts = []
        if hours > 0:
            parts.append(f"{hours} hour{'s' if hours > 1 else ''}")
        if minutes > 0:
            parts.append(f"{minutes} minute{'s' if minutes > 1 else ''}")

        return " ".join(parts) if parts else None


class RecipeComment(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="comments")
    name = models.CharField(max_length=255)
    body = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name}: {self.body[:30]}"