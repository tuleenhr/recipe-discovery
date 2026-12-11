from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from recipes.models import User

@login_required
@require_POST
def follow_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    request.user.follow(user)
    messages.success(request, f"You are now following {user.username}!")
    return redirect(request.META.get('HTTP_REFERER', 'people'))

@login_required
@require_POST
def unfollow_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    request.user.unfollow(user)
    messages.success(request, f"You unfollowed {user.username}.")
    return redirect(request.META.get('HTTP_REFERER', 'people'))

@login_required
@require_POST
def add_special_friend(request, user_id):
    friend = get_object_or_404(User, id=user_id)
    request.user.set_special_friend(friend, True)
    return redirect(request.META.get('HTTP_REFERER', 'people'))

@login_required
@require_POST
def remove_special_friend(request, user_id):
    friend = get_object_or_404(User, id=user_id)
    request.user.set_special_friend(friend, False)
    return redirect(request.META.get('HTTP_REFERER', 'people'))

