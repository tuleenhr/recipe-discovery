from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic.edit import UpdateView
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from recipes.forms import UserForm
from recipes.models import User, Follow, FollowRequest


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """
    Allow authenticated users to view and update their profile information.

    This class-based view displays a user profile editing form and handles
    updates to the authenticated user’s profile. Access is restricted to
    logged-in users via `LoginRequiredMixin`.
    """

    model = UserForm
    template_name = "profile.html"
    form_class = UserForm

    def get_object(self):
        """
        Retrieve the user object to be edited.

        This ensures that users can only update their own profile, rather
        than any other user’s data.

        Returns:
            User: The currently authenticated user instance.
        """
        user = self.request.user
        return user

    def get_success_url(self):
        """
        Determine the redirect URL after a successful profile update.

        Also adds a success message to inform the user that their profile
        was successfully updated.

        Returns:
            str: The URL to redirect to (typically the dashboard or user home).
        """
        messages.add_message(self.request, messages.SUCCESS, "Profile updated!")
        return reverse('user_profile', kwargs={'user_id': self.request.user.id})
   

@login_required
def my_profile(request):
    return redirect('user_profile', user_id=request.user.id)

#takes you to the page of any user you choose
@login_required
def user_profile(request, user_id):

    user_obj = get_object_or_404(User, id=user_id)
    is_owner = user_obj == request.user
    follow_obj = Follow.objects.filter(follower=request.user, following=user_obj).first()
    is_following = bool(follow_obj)

    if not user_obj.is_public and not is_owner and not is_following:
        messages.error(request, "This profile is private.")
        return redirect('people')

    follow_requests = None
    if is_owner:
        follow_requests = FollowRequest.objects.filter(receiver=request.user)
    
    recipes = user_obj.recipes.all().order_by("-created_at")

    context = {
        'user_obj': user_obj,
        'is_owner': is_owner,
        'followers_count': user_obj.followers_set.count(),
        'following_count': user_obj.following_set.count(),
        'is_following': bool(follow_obj),
        'is_special_friend': follow_obj.is_special_friend if follow_obj else False,
        'follow_requests': follow_requests,
        'recipes': recipes,
        'show_password_link': is_owner
        
    }

    return render(request, 'profile_page.html', context)

#check django documentation for page redirects
