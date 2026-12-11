from django.test import TestCase
from django.core.exceptions import ValidationError
from recipes.models import User, Follow

class FollowModelTestCase(TestCase):
    """Unit tests for the Follow model."""

    fixtures = [
        'recipes/tests/fixtures/default_user.json',
        'recipes/tests/fixtures/other_users.json'
    ]

    def setUp(self):
        self.follower = User.objects.get(username='@johndoe')
        self.following = User.objects.get(username='@janedoe')

    def test_follow_relationship_can_be_created(self):
        follow = Follow.objects.create(follower=self.follower, following=self.following)
        self.assertEqual(Follow.objects.count(), 1)
        self.assertEqual(follow.follower, self.follower)
        self.assertEqual(follow.following, self.following)
        self.assertFalse(follow.is_special_friend)

    def test_follow_relationship_must_be_unique(self):
        Follow.objects.create(follower=self.follower, following=self.following)
        duplicate = Follow(follower=self.follower, following=self.following)
        with self.assertRaises(ValidationError):
            duplicate.full_clean()  

    def test_special_friend_can_be_set(self):
        follow = Follow.objects.create(follower=self.follower, following=self.following)
        follow.is_special_friend = True
        follow.save()
        follow.refresh_from_db()
        self.assertTrue(follow.is_special_friend)

    
    def test_str_representation(self):
        follow = Follow.objects.create(follower=self.follower, following=self.following)
        self.assertEqual(str(follow), f"{self.follower} follows {self.following}")