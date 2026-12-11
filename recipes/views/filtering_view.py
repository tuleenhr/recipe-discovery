from django.shortcuts import render
from django.db.models import Q

from recipes.models import Recipe, Tag


# ========= HOMEPAGE SEARCH + SUGGESTIONS =========

def get_filtered_recipes(query=None, ingredients_raw=None, tag=None):
    """
    Returns (queryset, ingredient_list) filtered by:
    - query: keyword (matches title OR ingredients)
    - ingredients_raw: comma-separated ingredients string
    - tag: current selected tag (string)
    """
    query = (query or "").strip()
    ingredients_raw = (ingredients_raw or "").strip()
    tag = (tag or "").strip()

    # Split "chicken, rice" -> ["chicken", "rice"]
    ingredient_list = [
        ing.strip()
        for ing in ingredients_raw.split(",")
        if ing.strip()
    ]

    qs = Recipe.objects.all()

    # --- Keyword search: title, ingredients, or steps ---
    if query:
        qs = qs.filter(
            Q(title__icontains=query) |
            Q(ingredients__icontains=query) |
            Q(steps__icontains=query)
        )

    # --- Ingredient search: match ANY of the provided ingredients (OR logic) ---
    if ingredient_list:
        q_obj = Q()
        for ing in ingredient_list:
            q_obj |= Q(ingredients__icontains=ing)
        qs = qs.filter(q_obj)

    # --- Tag filter (Tag model, not string field) ---
    if tag:
        qs = qs.filter(tags__name__iexact=tag)

    return qs.distinct(), ingredient_list


def get_popular_recipes(limit=6):
    """
    Most popular recipes - ordered by number of favorites.
    Returns recipes with the most favorites first.
    """
    from django.db.models import Count
    return Recipe.objects.annotate(
        favorite_count=Count('favorited_by')
    ).order_by('-favorite_count', '-created_at')[:limit]


def get_newest_recipes(limit=6):
    """
    Get the newest recipes (most recently created).
    """
    return Recipe.objects.order_by("-id")[:limit]


def get_random_featured_recipes(limit=2):
    """
    Get random recipes for the featured section.
    """
    import random
    recipes = list(Recipe.objects.all())
    if len(recipes) <= limit:
        return recipes
    return random.sample(recipes, limit)


def get_ingredient_suggestions(ingredient_list, limit=6):
    """
    Suggest recipes that contain ANY of the given ingredients.
    Used for 'Cook with what you have'.
    """
    if not ingredient_list:
        return None

    qs = Recipe.objects.all()
    q_obj = Q()
    for ing in ingredient_list:
        q_obj |= Q(ingredients__icontains=ing)

    return qs.filter(q_obj).distinct()[:limit]


def get_tag_suggestions(tag, limit=6):
    """
    Suggestions based on dietary preferences or tags (Tag model).
    """
    tag = (tag or "").strip()
    if not tag:
        return None

    return (
        Recipe.objects
        .filter(tags__name__iexact=tag)
        .distinct()[:limit]
    )


def get_followed_recipes_for_user(user, limit=6):
    """
    Get recipes from users that the current user follows.
    Returns None if user is not authenticated.
    """
    if not user or not user.is_authenticated:
        return None

    from recipes.models import Follow

    # Get IDs of users that the current user follows
    following_ids = Follow.objects.filter(follower=user).values_list('following_id', flat=True)

    if not following_ids:
        return None

    # Get recipes from followed users
    return Recipe.objects.filter(author_id__in=following_ids).order_by('-id')[:limit]


def recipe_list(request):
    """
    Filtering page with multiple tags, difficulty, and sorting.
    """
    from recipes.models import Favorite

    tags = request.GET.get("tag", "")
    selected_tags = [tag.strip() for tag in tags.split(",") if tag.strip()]
    selected_difficulty = request.GET.get("difficulty", "")
    recipes = Recipe.objects.all()

    # filter by multiple tags
    for tag in selected_tags:
        recipes = recipes.filter(tags__name=tag)

    # filter by difficulty
    if selected_difficulty:
        recipes = recipes.filter(difficulty=selected_difficulty)

    # sorting
    sort = request.GET.get("sort", "")
    if sort == "newest":
        recipes = recipes.order_by("-created_at")
    elif sort == "oldest":
        recipes = recipes.order_by("created_at")
    elif sort == "az":
        recipes = recipes.order_by("title")
    elif sort == "za":
        recipes = recipes.order_by("-title")
    elif sort == "cook_time_asc":
        recipes = recipes.order_by("cook_time").exclude(cook_time__isnull=True)
    elif sort == "cook_time_desc":
        recipes = recipes.order_by("-cook_time").exclude(cook_time__isnull=True)
    else:
        recipes = recipes.order_by("-created_at")  # default to newest

    # build tag links (preserve difficulty and sort when clicking tags)
    all_tags = Tag.objects.all()
    tag_links = []
    for tag_obj in all_tags:
        if tag_obj.name in selected_tags:
            new_tags = [t for t in selected_tags if t != tag_obj.name]
        else:
            new_tags = selected_tags + [tag_obj.name]

        query_parts = []
        if new_tags:
            query_parts.append(f"tag={','.join(new_tags)}")
        if selected_difficulty:
            query_parts.append(f"difficulty={selected_difficulty}")
        if sort:
            query_parts.append(f"sort={sort}")

        url = "?" + "&".join(query_parts) if query_parts else "?"

        tag_links.append((tag_obj, url))

    # Get favorited recipe IDs for authenticated users
    favorited_recipe_ids = set()
    if request.user.is_authenticated:
        favorited_recipe_ids = set(
            Favorite.objects.filter(user=request.user)
            .values_list('recipe_id', flat=True)
        )

    context = {
        "recipes": recipes,
        "selected_tags": selected_tags,
        "selected_difficulty": selected_difficulty,
        "all_tags": all_tags,
        "sort": sort,
        "tag_links": tag_links,
        "favorited_recipe_ids": favorited_recipe_ids,
    }

    return render(request, "recipe_list.html", context)


def recipes_by_multiple_tags(request, tag_slugs):
    """
    View that filters recipes by multiple tag names in the URL.
    Example: /recipes/tags/breakfast+quick/
    """
    if not tag_slugs or tag_slugs == "":
        return render(
            request,
            "recipes/by_tags.html",
            {
                "recipes": Recipe.objects.none(),
                "tags": Tag.objects.none(),
                "tag_names": "",
            },
        )

    tag_names = [name.strip() for name in tag_slugs.split("+") if name.strip()]
    tags = Tag.objects.filter(name__in=tag_names)

    if not tags.exists():
        return render(
            request,
            "recipes/by_tags.html",
            {
                "recipes": Recipe.objects.none(),
                "tags": tags,
                "tag_names": tag_names,
                "error": "No tags found",
            },
        )

    recipes = Recipe.objects.all()
    for tag in tags:
        recipes = recipes.filter(tags=tag)

    return render(
        request,
        "recipes/by_tags.html",
        {
            "recipes": recipes,
            "tags": tags,
            "tag_names": tag_names,
        },
    )