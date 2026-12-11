"""Tests of follow-related views."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib import messages

from recipes.models import Follow

User = get_user_model()


class FollowViewTests(TestCase):
    """Tests of follow view."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='@user1',
            password='Password123',
            email='user1@test.com'
        )
        self.other = User.objects.create_user(
            username='@user2',
            password='Password123',
            email='user2@test.com'
        )

        self.follow_url = reverse('follow_user', args=[self.other.id])
        self.unfollow_url = reverse('unfollow_user', args=[self.other.id])
        self.add_special_url = reverse('add_special_friend', args=[self.other.id])
        self.remove_special_url = reverse('remove_special_friend', args=[self.other.id])


    def test_follow_requires_login(self):
        response = self.client.post(self.follow_url)
        login_url = f"{reverse('log_in')}?next={self.follow_url}"
        self.assertRedirects(response, login_url)


    def test_user_can_follow_another_user(self):
        self.client.login(username='@user1', password='Password123')
        self.client.post(self.follow_url, HTTP_REFERER=reverse('people'), follow=True)
        self.assertTrue(Follow.objects.filter (follower=self.user, following=self.other).exists())

    def test_user_can_unfollow(self):
        Follow.objects.create(follower=self.user, following=self.other)
        self.client.login(username='@user1', password='Password123')
        self.client.post(self.unfollow_url, HTTP_REFERER=reverse('people'), follow=True)
        self.assertFalse(Follow.objects.filter(follower=self.user, following=self.other).exists())

    def test_user_can_add_special_friend(self):
        Follow.objects.create(follower=self.user, following=self.other)
        self.client.login(username='@user1', password='Password123')
        self.client.post(self.add_special_url, HTTP_REFERER=reverse('people'), follow=True)
        follow = Follow.objects.get(follower=self.user, following=self.other)
        self.assertTrue(follow.is_special_friend)

    def test_user_can_remove_special_friend(self):
        Follow.objects.create(follower=self.user, following=self.other, is_special_friend=True)
        self.client.login(username='@user1', password='Password123')
        self.client.post(self.remove_special_url, HTTP_REFERER=reverse('people'), follow=True)
        follow = Follow.objects.get(follower=self.user, following=self.other)
        self.assertFalse(follow.is_special_friend)
