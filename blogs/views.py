from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EditPostForm, NewPostForm, OrbitAuthenticationForm, SignupForm
from .models import BlogPost


def home(request):
    """Public homepage: a short introduction and every post, newest first."""

    posts = list(BlogPost.objects.select_related("owner").all())
    return render(
        request,
        "blogs/home.html",
        {"posts": posts, "post_count": len(posts)},
    )


def post_detail(request, post_id):
    """Public post page: anyone may read the full text."""

    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=post_id)
    return render(
        request,
        "blogs/post_detail.html",
        {"post": post, "can_edit": _can_edit(request, post)},
    )


def _can_edit(request, post):
    return request.user.is_authenticated and request.user.pk == post.owner_id


@login_required
def post_new(request):
    """Create a post owned by the signed-in user."""

    if request.method == "POST":
        form = NewPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(
                request, "Transmission received — your dispatch is now live."
            )
            return redirect(post.get_absolute_url())
    else:
        form = NewPostForm()
    return render(request, "blogs/post_new.html", {"form": form})


@login_required
def post_edit(request, post_id):
    """Update an existing post. Ownership is checked before any form work."""

    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=post_id)

    # SECURITY BOUNDARY: a different signed-in account is refused here,
    # before the request data is bound to a form or saved.
    if request.user.pk != post.owner_id:
        return render(
            request,
            "blogs/403.html",
            {"post": post, "viewer_name": _viewer_name(request)},
            status=403,
        )

    if request.method == "POST":
        form = EditPostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save()
            messages.success(
                request, "Changes saved — the same dispatch now carries your update."
            )
            return redirect(post.get_absolute_url())
    else:
        form = EditPostForm(instance=post)
    return render(request, "blogs/post_edit.html", {"form": form, "post": post})


class OrbitLoginView(LoginView):
    template_name = "blogs/login.html"
    authentication_form = OrbitAuthenticationForm
    redirect_authenticated_user = True


class OrbitLogoutView(LogoutView):
    next_page = "blogs:home"


def signup(request):
    if request.user.is_authenticated:
        return redirect("blogs:home")
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(
                request,
                "Welcome aboard. Your account is ready — you can publish a dispatch.",
            )
            return redirect("blogs:home")
    else:
        form = SignupForm()
    return render(request, "blogs/signup.html", {"form": form})


def _viewer_name(request):
    user = request.user
    return user.get_full_name().strip() or user.get_username()
