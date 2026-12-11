from django.db import models
from django.conf import settings



class Follow(models.Model):
    follower = models.ForeignKey("recipes.User", related_name="following_set", on_delete=models.CASCADE)
    following = models.ForeignKey("recipes.User", related_name="followers_set", on_delete=models.CASCADE)
    is_special_friend = models.BooleanField(default=False)

    class Meta:
        unique_together = ('follower', 'following') #only follow one person once

    def __str__(self):
        return f"{self.follower} follows {self.following}"
