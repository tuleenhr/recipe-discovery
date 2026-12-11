from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from recipes.models import User, Follow, FollowRequest

#return IDs of users the given user follows and marks as special
def follow_context(user):
    
    following_ids = Follow.objects.filter(follower=user).values_list('following_id', flat=True)
    special_friend_ids = Follow.objects.filter(follower=user, is_special_friend=True).values_list('following_id', flat=True)
    pending_request_ids = FollowRequest.objects.filter(sender=user).values_list('receiver_id', flat=True)

    return {
        "following_ids": following_ids,
        "special_friend_ids": special_friend_ids,
        "pending_request_ids": pending_request_ids,
    }

#renderer for all views using people.html
def render_user_list(request, users, title):

    context = {
        "users": users,
        "title": title,
        **follow_context(request.user)
    }
    return render(request, "people.html", context)

#show all users except the current one
@login_required
def people(request):

    users = User.objects.exclude(id=request.user.id)
    return render_user_list(request, users, "Discover Your Chef Friends")

#show all users who follow the target user
@login_required
def followers_list(request, user_id):

    target_user = get_object_or_404(User, id=user_id)
    users = User.objects.filter(following_set__following=target_user)
    return render_user_list(request, users, f"Followers of {target_user.username}")

#show all users the target user follows
@login_required
def following_list(request, user_id):

    target_user = get_object_or_404(User, id=user_id)
    users = User.objects.filter(followers_set__follower=target_user)
    return render_user_list(request, users, f"{target_user.username} is Following")
