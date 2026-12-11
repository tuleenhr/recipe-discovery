from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import JsonResponse
from recipes.models import Recipe, Favorite


@login_required
def toggle_favorite(request, recipe_id):
    """Toggle favorite status for a recipe."""
    recipe = get_object_or_404(Recipe, id=recipe_id)

    # Check if already favorited
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        recipe=recipe
    )

    if not created:
        # Already favorited, so unfavorite
        favorite.delete()
        is_favorited = False
    else:
        # Newly favorited
        is_favorited = True

    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        favorite_count = recipe.favorited_by.count()
        return JsonResponse({
            'is_favorited': is_favorited,
            'favorite_count': favorite_count
        })

    # Otherwise redirect back to the page
    # Check POST first (from form), then GET, then referer, then default to home
    redirect_url = (
            request.POST.get('next') or
            request.GET.get('next') or
            request.META.get('HTTP_REFERER') or
            reverse('home')
    )

    # If redirect URL doesn't have an anchor and we have a recipe_id, add it
    if '#' not in redirect_url and request.POST.get('recipe_id'):
        recipe_id = request.POST.get('recipe_id')
        redirect_url = f"{redirect_url}#recipe-{recipe_id}"

    return redirect(redirect_url)


@login_required
def favorite_recipe(request, recipe_id):
    """Add a recipe to favorites."""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    Favorite.objects.get_or_create(user=request.user, recipe=recipe)

    redirect_url = request.GET.get('next', reverse('recipe_detail', args=[recipe_id]))
    return redirect(redirect_url)


@login_required
def unfavorite_recipe(request, recipe_id):
    """Remove a recipe from favorites."""
    recipe = get_object_or_404(Recipe, id=recipe_id)
    Favorite.objects.filter(user=request.user, recipe=recipe).delete()

    redirect_url = request.GET.get('next', reverse('recipe_detail', args=[recipe_id]))
    return redirect(redirect_url)

