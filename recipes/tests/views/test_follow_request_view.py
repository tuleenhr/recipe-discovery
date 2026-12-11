"""Tests of follow request views."""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from recipes.models import Follow, FollowRequest

User = get_user_model()


class FollowRequestViewTests(TestCase):
    """Tests of follow request view."""

    def setUp(self):
        self.sender = User.objects.create_user(
            username='@sender',
            password='Password123',
            email='sender@test.com'
        )
        self.receiver = User.objects.create_user(
            username='@receiver',
            password='Password123',
            email='receiver@test.com',
            is_public=False
        )
        self.public_user = User.objects.create_user(
            username='@public',
            password='Password123',
            email='public@test.com',
            is_public=True
        )

        self.send_url = reverse('send_follow_request', args=[self.receiver.id])
        self.cancel_url = reverse('cancel_follow_request', args=[self.receiver.id])

    def test_send_follow_request_requires_login(self):
        response = self.client.get(self.send_url)
        login_url = f"{reverse('log_in')}?next={self.send_url}"
        self.assertRedirects(response, login_url)

    def test_send_follow_request_to_private_user_creates_request(self):
        self.client.login(username='@sender', password='Password123')
        self.client.get(self.send_url, HTTP_REFERER=reverse('people'), follow=True)
        self.assertTrue(FollowRequest.objects.filter(sender=self.sender, receiver=self.receiver).exists())
        self.assertFalse(Follow.objects.filter(follower=self.sender, following=self.receiver).exists())

    def test_send_follow_request_to_public_user_creates_follow(self):
        self.client.login(username='@sender', password='Password123')
        self.client.get(reverse('send_follow_request', args=[self.public_user.id]), HTTP_REFERER=reverse('people'), follow=True)
        self.assertTrue(Follow.objects.filter(follower=self.sender, following=self.public_user).exists())
        self.assertEqual(FollowRequest.objects.count(), 0)

    def test_send_follow_request_is_done_once(self):
        self.client.login(username='@sender', password='Password123')
        self.client.get(self.send_url)
        self.client.get(self.send_url)
        self.assertEqual(FollowRequest.objects.filter(sender=self.sender, receiver=self.receiver).count(), 1)

    def test_user_can_cancel_follow_request(self):
        FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)
        self.client.login(username='@sender', password='Password123')
        self.client.post(self.cancel_url, HTTP_REFERER=reverse('people'), follow=True)
        self.assertFalse(FollowRequest.objects.filter(sender=self.sender, receiver=self.receiver).exists())

    def test_user_can_approve_follow_request(self):
        follow_req = FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)
        self.client.login(username='@receiver', password='Password123')
        self.client.get(reverse('approve_request', args=[follow_req.id]), follow=True)
        self.assertTrue(Follow.objects.filter(follower=self.sender, following=self.receiver).exists())
        self.assertFalse(FollowRequest.objects.filter(id=follow_req.id).exists())

    def test_user_can_decline_follow_request(self):
        follow_req = FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)
        self.client.login(username='@receiver', password='Password123')
        self.client.get(reverse('decline_request', args=[follow_req.id]), follow=True)
        self.assertFalse(FollowRequest.objects.filter(id=follow_req.id).exists())
