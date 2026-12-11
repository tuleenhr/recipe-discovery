from django.test import TestCase
from django.core.exceptions import ValidationError
from recipes.models import User, FollowRequest

class FollowRequestModelTestCase(TestCase):
    """Unit tests for the FollowRequest model."""

    fixtures = [
        'recipes/tests/fixtures/default_user.json',
        'recipes/tests/fixtures/other_users.json'
    ]

    def setUp(self):
        self.sender = User.objects.get(username='@johndoe')
        self.receiver = User.objects.get(username='@janedoe')

    def test_follow_request_can_be_created(self):
        req = FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)
        self.assertEqual(FollowRequest.objects.count(), 1)
        self.assertEqual(req.sender, self.sender)
        self.assertEqual(req.receiver, self.receiver)

    def test_follow_request_must_be_unique(self):
        FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)

        with self.assertRaises(ValidationError):
            duplicate = FollowRequest(sender=self.sender, receiver=self.receiver)
            duplicate.full_clean()  # triggers unique_together validation

    def test_string_representation(self):
        req = FollowRequest.objects.create(sender=self.sender, receiver=self.receiver)
        self.assertEqual(str(req), "@johndoe → @janedoe")

