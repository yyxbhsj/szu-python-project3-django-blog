from django.utils import timezone

from .persona import AUTHOR, TOPICS


def site_context(request):
    """Template data available to every page (author profile + viewer label)."""

    viewer = request.user
    if getattr(viewer, "is_authenticated", False):
        viewer_name = viewer.get_full_name().strip() or viewer.get_username()
        viewer_initial = viewer_name[:1].upper()
    else:
        viewer_name = ""
        viewer_initial = ""
    return {
        "author": AUTHOR,
        "topics": TOPICS,
        "viewer_name": viewer_name,
        "viewer_initial": viewer_initial,
        "current_year": timezone.localdate().year,
    }
