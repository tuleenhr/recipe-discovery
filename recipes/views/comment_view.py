from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from recipes.models import Recipe, Follow
from recipes.forms import CommentForm


@login_required
def add_comment(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    can_comment = False

    if request.user == recipe.author:
        can_comment = True
    else:
        can_comment = Follow.objects.filter(follower=request.user, following=recipe.author, is_special_friend=True).exists()

    if not can_comment:
        messages.error(request, "Only special friends can add comments.")
        return redirect("recipe_detail", recipe_id=recipe.id)

    comments = recipe.comments.all()

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.recipe = recipe
            comment.name = request.user.username
            comment.save()
            return redirect("recipe_detail", recipe_id=recipe.id)
    else:
        form = CommentForm()

    return render(
        request,"add_comment.html",{"recipe": recipe, "comments": comments, "form": form})
