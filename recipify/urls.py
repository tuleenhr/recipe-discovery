from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from recipes import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # authentication
    path('log_in/', views.LogInView.as_view(), name='log_in'),
    path('log_out/', views.log_out, name='log_out'),
    path('password/', views.PasswordView.as_view(), name='password'),
    path('sign_up/', views.SignUpView.as_view(), name='sign_up'),

    # profile
    path('profile/', views.ProfileUpdateView.as_view(), name='profile'),
    path("me/", views.my_profile, name="my_profile"),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),

    # people
    path('people/', views.people, name='people'),
    path('followers/<int:user_id>/', views.followers_list, name='followers_list'),
    path('following/<int:user_id>/', views.following_list, name='following_list'),

    # follow/unfollow
    path('follow/<int:user_id>/', views.follow_user, name='follow_user'),
    path('unfollow/<int:user_id>/', views.unfollow_user, name='unfollow_user'),

    # privacy
    path('toggle-privacy/', views.toggle_privacy, name='toggle_privacy'),

    # special friend
    path('add-special-friend/<int:user_id>/', views.add_special_friend, name='add_special_friend'),
    path('remove-special-friend/<int:user_id>/', views.remove_special_friend, name='remove_special_friend'),

    # follow requests
    path('request-follow/<int:user_id>/', views.send_follow_request, name='send_follow_request'),
    path('approve-request/<int:req_id>/', views.approve_request, name='approve_request'),
    path('decline-request/<int:req_id>/', views.decline_request, name='decline_request'),
    path("cancel-request/<int:user_id>/", views.cancel_follow_request, name="cancel_follow_request"),

    # create recipe
    path('recipes/create/', views.create_recipe, name='recipe_create'),

    # Filtering
    path('recipes/filter/', views.recipe_list, name='recipe_list'),

    # Tag filtering through url (multiple tags)
    path('recipes/tags/<str:tag_slugs>/', views.recipes_by_multiple_tags, name='by_tags'),

    # CRUD
    path('recipes/<int:recipe_id>/', views.recipe_detail, name='recipe_detail'),
    path('recipes/<int:recipe_id>/edit/', views.edit_recipe, name='recipe_edit'),
    path('recipes/<int:recipe_id>/delete/', views.delete_recipe, name='recipe_delete'),

    # Reporting (user-side)
    path('recipes/<int:recipe_id>/report/', views.report_recipe, name='report_recipe'),

    # Full recipe list
    path('recipes/', views.recipe_list, name='list'),

    # Moderation (Navid's feature)
    path("moderation/reports/", views.moderation_reports, name="moderation_reports"),
    path("moderation/reports/<int:report_id>/update/", views.update_report_status, name="update_report_status"),

    path("recipes/<int:recipe_id>/comments/add/", views.add_comment, name="add_comment"),

    # Favorites
    path("recipes/<int:recipe_id>/favorite/", views.toggle_favorite, name="toggle_favorite"),
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
