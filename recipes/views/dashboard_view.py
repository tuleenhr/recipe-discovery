from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from recipes.models import Recipe, Favorite


@login_required
def dashboard(request):
    """
    Display the current user's dashboard with their favorited recipes and created recipes.
    """
    current_user = request.user

    # Get all recipes the user has favorited
    favorited_recipes = Recipe.objects.filter(
        favorited_by__user=current_user
    ).order_by('-favorited_by__created_at').distinct()

    # Get all recipes the user has created
    my_recipes = Recipe.objects.filter(
        author=current_user
    ).order_by('-created_at')

    # Get favorited recipe IDs for the template
    favorited_recipe_ids = set(
        Favorite.objects.filter(user=current_user)
        .values_list('recipe_id', flat=True)
    )

    context = {
        'user': current_user,
        'favorited_recipes': favorited_recipes,
        'my_recipes': my_recipes,
        'favorited_recipe_ids': favorited_recipe_ids,
    }

    return render(request, 'dashboard.html', context)
