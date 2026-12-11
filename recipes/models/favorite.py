from django.db import models
from django.conf import settings


class Favorite(models.Model):
    """Model to track which users have favorited which recipes."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites"
    )
    recipe = models.ForeignKey(
        "recipes.Recipe",
        on_delete=models.CASCADE,
        related_name="favorited_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'recipe')  # A user can only favorite a recipe once
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} favorited {self.recipe.title}"

