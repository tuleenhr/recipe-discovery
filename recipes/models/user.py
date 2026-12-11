from django.core.validators import RegexValidator
from django.contrib.auth.models import AbstractUser
from django.db import models
from libgravatar import Gravatar
from .follow import Follow


class User(AbstractUser):
    """Model used for user authentication, and team member related information."""

    username = models.CharField(
        max_length=30,
        unique=True,
        validators=[RegexValidator(
            regex=r'^@\w{3,}$',
            message='Username must consist of @ followed by at least three alphanumericals'
        )]
    )
    first_name = models.CharField(max_length=50, blank=False)
    last_name = models.CharField(max_length=50, blank=False)
    email = models.EmailField(unique=True, blank=False)
    bio = models.TextField(blank=True, null=True)

    is_public = models.BooleanField(default=True) 


    class Meta:
        """Model options."""

        ordering = ['last_name', 'first_name']

    def full_name(self):
        """Return a string containing the user's full name."""

        return f'{self.first_name} {self.last_name}'

    def gravatar(self, size=120):
        """Return a URL to the user's gravatar."""

        gravatar_object = Gravatar(self.email)
        gravatar_url = gravatar_object.get_image(size=size, default='mp')
        return gravatar_url

    def mini_gravatar(self):
        """Return a URL to a miniature version of the user's gravatar."""
        
        return self.gravatar(size=60)
    
    def follow(self, other_user):
        if other_user != self:
            Follow.objects.get_or_create(follower=self, following=other_user)

    def unfollow(self, other_user):
        Follow.objects.filter(follower=self, following=other_user).delete()

    def is_following(self, other_user):
        return Follow.objects.filter(follower=self, following=other_user).exists()

    def set_special_friend(self, other_user, value=True):
        try:
            follow = Follow.objects.get(follower=self, following=other_user)
        except Follow.DoesNotExist:
            return  

        follow.is_special_friend = value
        follow.save()

