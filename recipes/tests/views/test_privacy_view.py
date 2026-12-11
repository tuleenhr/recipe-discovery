from django.test import TestCase
from django.urls import reverse
from django.contrib import messages
from recipes.models import User


class TogglePrivacyViewTest(TestCase):
    """Tests for the toggle_privacy view."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='@johndoe',
            password='Password123',
            email='john@example.com',
            first_name='John',
            last_name='Doe',
            is_public=True,  
        )
        self.url = reverse('toggle_privacy')

    def test_toggle_privacy_redirects_when_not_logged_in(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/log_in/', response.url)

    def test_toggle_privacy_turns_public_user_private(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.post(self.url, follow=True)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_public)  

        
        expected_url = reverse('user_profile', kwargs={'user_id': self.user.id})
        self.assertRedirects(response, expected_url)

        
        messages_list = list(response.context['messages'])
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(messages_list[0].message, "Your profile is now private!")

    def test_toggle_privacy_turns_private_user_public(self):
       
        self.user.is_public = False
        self.user.save()
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.post(self.url, follow=True)

        self.user.refresh_from_db()
        self.assertTrue(self.user.is_public)  

        expected_url = reverse('user_profile', kwargs={'user_id': self.user.id})
        self.assertRedirects(response, expected_url)

        messages_list = list(response.context['messages'])
        self.assertEqual(len(messages_list), 1)
        self.assertEqual(messages_list[0].message, "Your profile is now public!")
