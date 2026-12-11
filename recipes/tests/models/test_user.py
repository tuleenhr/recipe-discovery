"""Unit tests for the User model."""
from django.core.exceptions import ValidationError
from django.test import TestCase
from recipes.models import User

class UserModelTestCase(TestCase):
    """Unit tests for the User model."""

    fixtures = [
        'recipes/tests/fixtures/default_user.json',
        'recipes/tests/fixtures/other_users.json'
    ]

    GRAVATAR_URL = "https://www.gravatar.com/avatar/363c1b0cd64dadffb867236a00e62986"

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')

    def test_valid_user(self):
        self._assert_user_is_valid()

    def test_username_cannot_be_blank(self):
        self.user.username = ''
        self._assert_user_is_invalid()

    def test_username_can_be_30_characters_long(self):
        self.user.username = '@' + 'x' * 29
        self._assert_user_is_valid()

    def test_username_cannot_be_over_30_characters_long(self):
        self.user.username = '@' + 'x' * 30
        self._assert_user_is_invalid()

    def test_username_must_be_unique(self):
        second_user = User.objects.get(username='@janedoe')
        self.user.username = second_user.username
        self._assert_user_is_invalid()

    def test_username_must_start_with_at_symbol(self):
        self.user.username = 'johndoe'
        self._assert_user_is_invalid()

    def test_username_must_contain_only_alphanumericals_after_at(self):
        self.user.username = '@john!doe'
        self._assert_user_is_invalid()

    def test_username_must_contain_at_least_3_alphanumericals_after_at(self):
        self.user.username = '@jo'
        self._assert_user_is_invalid()

    def test_username_may_contain_numbers(self):
        self.user.username = '@j0hndoe2'
        self._assert_user_is_valid()

    def test_username_must_contain_only_one_at(self):
        self.user.username = '@@johndoe'
        self._assert_user_is_invalid()


    def test_first_name_must_not_be_blank(self):
        self.user.first_name = ''
        self._assert_user_is_invalid()

    def test_first_name_need_not_be_unique(self):
        second_user = User.objects.get(username='@janedoe')
        self.user.first_name = second_user.first_name
        self._assert_user_is_valid()

    def test_first_name_may_contain_50_characters(self):
        self.user.first_name = 'x' * 50
        self._assert_user_is_valid()

    def test_first_name_must_not_contain_more_than_50_characters(self):
        self.user.first_name = 'x' * 51
        self._assert_user_is_invalid()


    def test_last_name_must_not_be_blank(self):
        self.user.last_name = ''
        self._assert_user_is_invalid()

    def test_last_name_need_not_be_unique(self):
        second_user = User.objects.get(username='@janedoe')
        self.user.last_name = second_user.last_name
        self._assert_user_is_valid()

    def test_last_name_may_contain_50_characters(self):
        self.user.last_name = 'x' * 50
        self._assert_user_is_valid()

    def test_last_name_must_not_contain_more_than_50_characters(self):
        self.user.last_name = 'x' * 51
        self._assert_user_is_invalid()


    def test_email_must_not_be_blank(self):
        self.user.email = ''
        self._assert_user_is_invalid()

    def test_email_must_be_unique(self):
        second_user = User.objects.get(username='@janedoe')
        self.user.email = second_user.email
        self._assert_user_is_invalid()

    def test_email_must_contain_username(self):
        self.user.email = '@example.org'
        self._assert_user_is_invalid()

    def test_email_must_contain_at_symbol(self):
        self.user.email = 'johndoe.example.org'
        self._assert_user_is_invalid()

    def test_email_must_contain_domain_name(self):
        self.user.email = 'johndoe@.org'
        self._assert_user_is_invalid()

    def test_email_must_contain_domain(self):
        self.user.email = 'johndoe@example'
        self._assert_user_is_invalid()

    def test_email_must_not_contain_more_than_one_at(self):
        self.user.email = 'johndoe@@example.org'
        self._assert_user_is_invalid()


    def test_full_name_must_be_correct(self):
        full_name = self.user.full_name()
        self.assertEqual(full_name, "John Doe")


    def test_default_gravatar(self):
        actual_gravatar_url = self.user.gravatar()
        expected_gravatar_url = self._gravatar_url(size=120)
        self.assertEqual(actual_gravatar_url, expected_gravatar_url)

    def test_custom_gravatar(self):
        actual_gravatar_url = self.user.gravatar(size=100)
        expected_gravatar_url = self._gravatar_url(size=100)
        self.assertEqual(actual_gravatar_url, expected_gravatar_url)

    def test_mini_gravatar(self):
        actual_gravatar_url = self.user.mini_gravatar()
        expected_gravatar_url = self._gravatar_url(size=60)
        self.assertEqual(actual_gravatar_url, expected_gravatar_url)

    def _gravatar_url(self, size):
        gravatar_url = f"{UserModelTestCase.GRAVATAR_URL}?size={size}&default=mp"
        return gravatar_url


    def _assert_user_is_valid(self):
        try:
            self.user.full_clean()
        except (ValidationError):
            self.fail('Test user should be valid')

    def _assert_user_is_invalid(self):
        with self.assertRaises(ValidationError):
            self.user.full_clean()


    #testing for follows
    def test_user_can_follow_another_user(self):
        other = User.objects.get(username='@janedoe')
        self.assertFalse(self.user.is_following(other))
        self.user.follow(other)
        self.assertTrue(self.user.is_following(other))

    def test_follow_creates_reverse_relationship(self):
        """A follow should appear in the follower's following_set and in the followee's followers_set."""
        follower = self.user
        followee = User.objects.get(username='@janedoe')

        self.assertEqual(follower.following_set.count(), 0)
        self.assertEqual(followee.followers_set.count(), 0)

        follower.follow(followee)

        self.assertEqual(follower.following_set.count(), 1)
        self.assertEqual(followee.followers_set.count(), 1)

        follow = follower.following_set.first()
        self.assertEqual(follow.follower, follower)
        self.assertEqual(follow.following, followee)




    def test_user_can_unfollow(self):
        other = User.objects.get(username='@janedoe')
        self.user.follow(other)
        self.assertTrue(self.user.is_following(other))
        self.user.unfollow(other)
        self.assertFalse(self.user.is_following(other))



    #testing for special friends
    def test_user_can_set_special_friend(self):
        other = User.objects.get(username='@janedoe')
        self.user.follow(other)
        self.user.set_special_friend(other, True)
        follow = self.user.following_set.get(following=other)
        self.assertTrue(follow.is_special_friend)


    def test_user_can_remove_special_friend(self):
        other = User.objects.get(username='@janedoe')

        # Must follow BEFORE setting special friend
        self.user.follow(other)

        # Now set special friend
        self.user.set_special_friend(other, True)
        follow = self.user.following_set.get(following=other)
        self.assertTrue(follow.is_special_friend)

        # Remove special friend
        self.user.set_special_friend(other, False)
        follow.refresh_from_db()
        self.assertFalse(follow.is_special_friend)


    
    def test_setting_special_friend_requires_existing_follow(self):
        other = User.objects.get(username='@janedoe')
        self.user.set_special_friend(other, True)
        self.assertFalse(self.user.is_following(other))
