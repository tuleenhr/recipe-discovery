"""Tests for the profile view."""
from django.contrib import messages
from django.test import TestCase
from django.urls import reverse

from recipes.forms import UserForm
from recipes.tests.helpers import reverse_with_next

from recipes.models import User, Follow, FollowRequest

class ProfileViewTest(TestCase):
    """Test suite for the profile view."""

    fixtures = [
        'recipes/tests/fixtures/default_user.json',
        'recipes/tests/fixtures/other_users.json'
    ]

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.url = reverse('profile')
        self.form_input = {
            'first_name': 'John2',
            'last_name': 'Doe2',
            'username': '@johndoe2',
            'email': 'johndoe2@example.org',
        }

    def test_profile_url(self):
        self.assertEqual(self.url, '/profile/')

    def test_get_profile(self):
        self.client.login(username=self.user.username, password='Password123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        form = response.context['form']
        self.assertTrue(isinstance(form, UserForm))
        self.assertEqual(form.instance, self.user)

    def test_get_profile_redirects_when_not_logged_in(self):
        redirect_url = reverse_with_next('log_in', self.url)
        response = self.client.get(self.url)
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)

    def test_unsuccesful_profile_update(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['username'] = 'BAD_USERNAME'
        before_count = User.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        form = response.context['form']
        self.assertTrue(isinstance(form, UserForm))
        self.assertTrue(form.is_bound)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, '@johndoe')
        self.assertEqual(self.user.first_name, 'John')
        self.assertEqual(self.user.last_name, 'Doe')
        self.assertEqual(self.user.email, 'johndoe@example.org')

    def test_unsuccessful_profile_update_due_to_duplicate_username(self):
        self.client.login(username=self.user.username, password='Password123')
        self.form_input['username'] = '@janedoe'
        before_count = User.objects.count()
        response = self.client.post(self.url, self.form_input)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        form = response.context['form']
        self.assertTrue(isinstance(form, UserForm))
        self.assertTrue(form.is_bound)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, '@johndoe')
        self.assertEqual(self.user.first_name, 'John')
        self.assertEqual(self.user.last_name, 'Doe')
        self.assertEqual(self.user.email, 'johndoe@example.org')

    def test_succesful_profile_update(self):
        self.client.login(username=self.user.username, password='Password123')
        before_count = User.objects.count()
        response = self.client.post(self.url, self.form_input, follow=True)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count)
        response_url = reverse('user_profile', kwargs={'user_id': self.user.id})
        self.assertRedirects(response, response_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'profile_page.html')
        messages_list = list(response.context['messages'])
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(messages_list[0].level, messages.SUCCESS)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, '@johndoe2')
        self.assertEqual(self.user.first_name, 'John2')
        self.assertEqual(self.user.last_name, 'Doe2')
        self.assertEqual(self.user.email, 'johndoe2@example.org')

    def test_post_profile_redirects_when_not_logged_in(self):
        redirect_url = reverse_with_next('log_in', self.url)
        response = self.client.post(self.url, self.form_input)
        self.assertRedirects(response, redirect_url, status_code=302, target_status_code=200)




class MyProfileViewTest(TestCase):
    fixtures = [
        "recipes/tests/fixtures/default_user.json",
        "recipes/tests/fixtures/other_users.json"
    ]

    def setUp(self):
        self.user = User.objects.get(username='@johndoe')
        self.url = reverse("my_profile")

    def test_my_profile_redirects_to_user_profile_when_logged_in(self):
        self.client.login(username=self.user.username, password="Password123")
        response = self.client.get(self.url)
        expected_url = reverse("user_profile", kwargs={"user_id": self.user.id})
        self.assertRedirects(response, expected_url)

    def test_my_profile_redirects_to_login_when_not_logged_in(self):
        response = self.client.get(self.url)
        login_url = reverse("log_in") + f"?next={self.url}"
        self.assertRedirects(response, login_url)


class UserProfileViewTest(TestCase):
    fixtures = [
        "recipes/tests/fixtures/default_user.json",
        "recipes/tests/fixtures/other_users.json"
    ]

    def setUp(self):
        self.owner = User.objects.get(username='@johndoe')
        self.other = User.objects.get(username='@janedoe')  
        self.url_other = reverse("user_profile", kwargs={"user_id": self.other.id})
        self.url_owner = reverse("user_profile", kwargs={"user_id": self.owner.id})

    def test_can_view_public_profile_of_other_user(self):
        self.other.is_public = True
        self.other.save()

        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_other)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "profile_page.html")
        self.assertFalse(response.context["is_owner"])

    def test_private_profile_blocks_non_followers(self):
        self.other.is_public = False
        self.other.save()

        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_other)

        self.assertRedirects(response, reverse("people"))

    def test_private_profile_allows_owner(self):
        self.other.is_public = False
        self.other.save()

        self.client.login(username=self.other.username, password="Password123")
        response = self.client.get(self.url_other)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_owner"])

    def test_private_profile_allows_followers(self):
        self.other.is_public = False
        self.other.save()

     
        Follow.objects.create(follower=self.owner, following=self.other)

        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_other)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["is_owner"])
        self.assertTrue(response.context["is_following"])


    def test_owner_sees_follow_requests(self):
        requester = User.objects.get(username='@johndoe')
        FollowRequest.objects.create(sender=requester, receiver=self.owner)

        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_owner)

        follow_requests = response.context["follow_requests"]
        self.assertEqual(follow_requests.count(), 1)
        self.assertEqual(follow_requests.first().sender, requester)

    def test_owner_sees_password_link_flag(self):
        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_owner)
        self.assertTrue(response.context["show_password_link"])


    def test_user_profile_context_values(self):
        self.other.is_public = True
        self.other.save()
        Follow.objects.create(follower=self.owner, following=self.other)

        self.client.login(username=self.owner.username, password="Password123")
        response = self.client.get(self.url_other)

        context = response.context

        self.assertEqual(context["user_obj"], self.other)
        self.assertFalse(context["is_owner"])
        self.assertEqual(context["followers_count"], self.other.followers_set.count())
        self.assertEqual(context["following_count"], self.other.following_set.count())
        self.assertTrue(context["is_following"])
        self.assertFalse(context["is_special_friend"]) 
