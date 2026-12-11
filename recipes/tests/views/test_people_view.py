from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from recipes.models import Follow, FollowRequest
from recipes.views.people_view import follow_context

User = get_user_model()


class PeopleViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='@user1', password='Password123',
            first_name="A", last_name="A", email="a@test.com"
        )
        self.other = User.objects.create_user(
            username='@user2', password='Password123',
            first_name="B", last_name="B", email="b@test.com"
        )
        self.third = User.objects.create_user(
            username='@user3', password='Password123',
            first_name="C", last_name="C", email="c@test.com"
        )

        self.client.login(username='@user1', password='Password123')

    def test_follow_context_returns_correct_ids(self):
        #@user1 follows @user2
        Follow.objects.create(follower=self.user, following=self.other)
        #@user1 sends follow request to @user3
        FollowRequest.objects.create(sender=self.user, receiver=self.third)
        context = follow_context(self.user)
        self.assertIn(self.other.id, context["following_ids"])
        self.assertNotIn(self.third.id, context["following_ids"])
        self.assertIn(self.third.id, context["pending_request_ids"])

    def test_follow_context_includes_special_friends(self):
        #@user1 follows @user2 and marks them as special friend
        Follow.objects.create(follower=self.user, following=self.other, is_special_friend=True)
        context = follow_context(self.user)
        self.assertIn(self.other.id, context["special_friend_ids"])
        self.assertIn(self.other.id, context["following_ids"])

    def test_people_view_excludes_logged_in_user(self):
        response = self.client.get(reverse("people"))
        users = response.context["users"]
        usernames = [u.username for u in users]
        self.assertNotIn(self.user.username, usernames)
        self.assertIn(self.other.username, usernames)
        self.assertIn(self.third.username, usernames)

    def test_people_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("people"))
        self.assertEqual(response.status_code, 302)

    def test_followers_list_shows_correct_followers(self):
        Follow.objects.create(follower=self.other, following=self.user)
        response = self.client.get(reverse("followers_list", args=[self.user.id]))
        users = response.context["users"]
        self.assertEqual(list(users), [self.other])

    def test_following_list_shows_correct_users(self):
        #@user follows @third
        Follow.objects.create(follower=self.user, following=self.third)
        response = self.client.get(reverse("following_list", args=[self.user.id]))
        users = response.context["users"]
        self.assertEqual(list(users), [self.third])
