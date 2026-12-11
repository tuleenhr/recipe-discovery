from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages

@login_required
def toggle_privacy(request):
    user = request.user
    user.is_public = not user.is_public
    user.save()
    if user.is_public:
        messages.success(request, "Your profile is now public!")
    else:
        messages.success(request, "Your profile is now private!")
    return redirect('user_profile', user_id=request.user.id)

