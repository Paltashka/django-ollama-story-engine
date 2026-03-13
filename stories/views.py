"""HTML views for auth, home, story list and story detail"""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Chapter, Story
from .tasks import generate_chapter


def register_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("stories:home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect("stories:home")
        messages.error(request, "Please fix the form errors.")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("stories:home")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect("stories:home")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, "registration/login.html", {"form": form})


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("stories:home")


@login_required
def home_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        topic = (request.POST.get("topic") or "").strip()
        if not topic:
            messages.error(request, "Enter a story topic.")
            stories = Story.objects.filter(user=request.user).order_by("-created_at")[:10]
            return render(request, "stories/home.html", {"topic": "", "stories": stories})

        story = Story.objects.create(user=request.user, title=topic)
        Chapter.objects.create(story=story, chapter_number=1, status=Chapter.Status.PENDING)
        generate_chapter.delay(story_id=story.id, chapter_number=1)

        messages.success(request, "Story created. Chapter 1 generation started.")
        return redirect("stories:story_detail", story_id=story.id)

    stories = Story.objects.filter(user=request.user).order_by("-created_at")[:10]
    return render(request, "stories/home.html", {"stories": stories})


@login_required
def story_list(request: HttpRequest) -> HttpResponse:
    stories = Story.objects.filter(user=request.user)
    return render(request, "stories/story_list.html", {"stories": stories})


@login_required
def story_detail(request: HttpRequest, story_id: int) -> HttpResponse:
    story = get_object_or_404(Story, pk=story_id, user=request.user)
    chapters = story.chapters.order_by("chapter_number")
    return render(
        request,
        "stories/story_detail.html",
        {"story": story, "chapters": chapters},
    )
