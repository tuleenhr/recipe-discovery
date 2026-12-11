from django.shortcuts import render, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from recipes.models import Favorite
from .filtering_view import (
    get_filtered_recipes,
    get_popular_recipes,
    get_newest_recipes,
    get_ingredient_suggestions,
    get_tag_suggestions,
    get_followed_recipes_for_user,
    get_random_featured_recipes,
)


def home(request):
    query = request.GET.get("q", "")
    ingredients_raw = request.GET.get("ingredients", "")
    tag = request.GET.get("tag", "")
    page = request.GET.get("page", 1)

    recipes, ingredient_list = get_filtered_recipes(
        query=query,
        ingredients_raw=ingredients_raw,
        tag=tag,
    )

    # Only paginate if there's an active search
    has_search = bool(query or ingredient_list or tag)

    # Pagination for search results (only used when has_search=True)
    paginator = Paginator(recipes, 12)
    try:
        recipes_page = paginator.page(page)
    except PageNotAnInteger:
        recipes_page = paginator.page(1)
    except EmptyPage:
        recipes_page = paginator.page(paginator.num_pages)

    popular_recipes = get_popular_recipes()
    newest_recipes = get_newest_recipes()
    ingredient_suggestions = get_ingredient_suggestions(ingredient_list)
    tag_suggestions = get_tag_suggestions(tag)
    followed_recipes = get_followed_recipes_for_user(request.user)
    featured_recipes = get_random_featured_recipes(limit=2)

    # Get user's favorited recipe IDs if authenticated
    favorited_recipe_ids = set()
    if request.user.is_authenticated:
        favorited_recipe_ids = set(
            Favorite.objects.filter(user=request.user).values_list("recipe_id", flat=True)
        )

    context = {
        "recipes": recipes_page if has_search else recipes,
        "recipes_paginated": recipes_page if has_search else None,
        "paginator": paginator if has_search else None,
        "has_search": has_search,
        "result_count": recipes.count() if has_search else None,
        "query": query,
        "ingredients_raw": ingredients_raw,
        "ingredient_list": ingredient_list,
        "selected_tag": tag,
        "popular_recipes": popular_recipes,
        "newest_recipes": newest_recipes,
        "ingredient_suggestions": ingredient_suggestions,
        "tag_suggestions": tag_suggestions,
        "followed_recipes": followed_recipes,
        "featured_recipes": featured_recipes,
        "favorited_recipe_ids": favorited_recipe_ids,
    }
    return render(request, "home.html", context)