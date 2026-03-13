"""URL routes for pages and chapter API under the same app namespace"""
from django.urls import path

from . import api
from . import views

app_name = "stories"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("stories/", views.story_list, name="story_list"),
    path("story/<int:story_id>/", views.story_detail, name="story_detail"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("api/chapter/<int:chapter_id>/", api.ChapterDetailView.as_view(), name="chapter_detail"),
    path(
        "api/chapter/<int:chapter_id>/choose/",
        api.ChapterChooseView.as_view(),
        name="chapter_choose",
    ),
]
