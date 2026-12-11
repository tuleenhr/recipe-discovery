from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from recipes.models import User, FollowRequest

@login_required
def send_follow_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)

    #public profiles-instant follow
    if receiver.is_public:
        request.user.follow(receiver)
        messages.success(request, f"You now follow {receiver.username}.")
        return redirect(request.META.get('HTTP_REFERER', 'people'))

    #private profile-request required
    FollowRequest.objects.get_or_create(sender=request.user, receiver=receiver)
    messages.success(request, f"Follow request sent to {receiver.username}.")
    return redirect(request.META.get('HTTP_REFERER', 'people'))

@login_required
@require_POST
def cancel_follow_request(request, user_id):
    FollowRequest.objects.filter(sender=request.user, receiver_id=user_id).delete()
    messages.success(request, "Follow request cancelled.")
    return redirect(request.META.get("HTTP_REFERER", "people"))

@login_required
def approve_request(request, req_id):
    follow_req = get_object_or_404(FollowRequest, id=req_id, receiver=request.user)
    follow_req.sender.follow(request.user)
    follow_req.delete()
    messages.success(request, f"You approved {follow_req.sender.username}.")
    return redirect("user_profile", user_id=request.user.id)


@login_required
def decline_request(request, req_id):
    follow_req = get_object_or_404(FollowRequest, id=req_id, receiver=request.user)
    follow_req.delete()
    messages.success(request, f"You declined {follow_req.sender.username}.")
    return redirect("user_profile", user_id=request.user.id)

