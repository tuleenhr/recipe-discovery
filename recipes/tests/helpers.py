from django.urls import reverse
from with_asserts.mixin import AssertHTMLMixin

def reverse_with_next(url_name, next_url):
    """Extended version of reverse to generate URLs with redirects"""
    url = reverse(url_name)
    url += f"?next={next_url}"
    return url


class LogInTester:
    """Class support login in tests."""
 
    def _is_logged_in(self):
        """Returns True if a user is logged in.  False otherwise."""

        return '_auth_user_id' in self.client.session.keys()

class MenuTesterMixin(AssertHTMLMixin):
    """Class to extend tests with tools to check the presence of menu items."""

    def assert_menu(self, response, expect_password_link=True):
        """
        Check that menu is present.

        Args:
            expect_password_link (bool): whether the password link should be present
        """

        # Always expected for logged-in users
        with self.assertHTML(response, f'a[href="{reverse("log_out")}"]'):
            pass

        # Password link is conditional
        if expect_password_link:
            with self.assertHTML(response, f'a[href="{reverse("password")}"]'):
                pass
        else:
            self.assertNotHTML(response, f'a[href="{reverse("password")}"]')

    def assert_no_menu(self, response):
        """Check that no menu is present."""

        for url in [reverse('password'), reverse('profile'), reverse('log_out')]:
            self.assertNotHTML(response, f'a[href="{url}"]')
