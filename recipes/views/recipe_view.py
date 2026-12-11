from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from recipes.models import Recipe, Follow, Favorite
from recipes.forms import RecipeForm, ReportForm


@login_required
def create_recipe(request):
    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user

            # Convert cook_time from hours to minutes if needed
            cook_time_unit = form.cleaned_data.get("cook_time_unit", "minutes")
            if recipe.cook_time and cook_time_unit == "hours":
                recipe.cook_time = recipe.cook_time * 60

            recipe.save()
            form.save_m2m()
            return redirect(reverse("home"))
    else:
        form = RecipeForm()

    return render(request, "recipe_create.html", {"form": form})


@login_required
def edit_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.user != recipe.author:
        return redirect(reverse("recipe_detail", args=[recipe_id]))

    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            recipe = form.save(commit=False)

            # Convert cook_time from hours to minutes if needed
            cook_time_unit = form.cleaned_data.get("cook_time_unit", "minutes")
            if recipe.cook_time and cook_time_unit == "hours":
                recipe.cook_time = recipe.cook_time * 60

            recipe.save()
            form.save_m2m()
            return redirect(reverse("home"))
    else:
        form = RecipeForm(instance=recipe)

    return render(request, "recipe_edit.html", {"form": form, "recipe": recipe})


@login_required
def delete_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.user != recipe.author:
        return redirect(reverse("recipe_detail", args=[recipe_id]))

    if request.method == "POST":
        recipe.delete()
        return redirect(reverse("home"))

    return render(request, "recipe_confirm_delete.html", {"recipe": recipe})


@login_required
def report_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, pk=recipe_id)

    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.recipe = recipe
            report.reporter = request.user
            report.save()
            return redirect(reverse("home"))
    else:
        form = ReportForm()

    return render(request, "report_recipe.html", {"form": form, "recipe": recipe})


def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    can_comment = False
    is_favorited = False
    favorite_count = recipe.favorited_by.count()

    if request.user.is_authenticated:
        if request.user == recipe.author:
            can_comment = True
        else:
            can_comment = Follow.objects.filter(
                follower=request.user,
                following=recipe.author,
                is_special_friend=True
            ).exists()

        is_favorited = Favorite.objects.filter(
            user=request.user,
            recipe=recipe
        ).exists()

    comments = recipe.comments.all().order_by("-date_added")

    return render(
        request,
        "recipe_detail.html",
        {
            "recipe": recipe,
            "can_comment": can_comment,
            "comments": comments,
            "is_favorited": is_favorited,
            "favorite_count": favorite_count,
        }
    )