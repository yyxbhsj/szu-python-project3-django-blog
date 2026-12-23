"""Create the demo accounts and the two opening dispatches.

Safe to run again: existing accounts are refreshed, and existing posts are
left exactly as their authors last edited them. Databases seeded by an earlier
version of this demo are upgraded in place: the old ``mina`` account is
renamed to ``p1nutter`` so its two posts keep their original owner.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from blogs.models import BlogPost

DEMO_PASSWORD = "orbital-demo-2026"
ADMIN_PASSWORD = "orbital-admin-2026"
AUTHOR_USERNAME = "p1nutter"

POSTS = [
    {
        "title": "A small radio, still listening",
        "age": timedelta(days=1, hours=3),
        "text": (
            "Last week I opened the old radio on my desk. It is a plain beige "
            "box from before I was born, and it still hisses when I turn the "
            "dial. I meant to fix it. Instead I spent an evening listening to "
            "the space between stations.\n\n"
            "That hiss made me think about the first lines of Python I ever "
            "wrote. Both felt like looking for a signal in static: try "
            "something, watch what comes back, adjust. A loop that finally "
            "prints the right list is a little like finding a clear voice on "
            "the dial.\n\n"
            "Now I am learning to build small web things. Nothing grand yet — "
            "a page that remembers a note, a button that answers, a tiny "
            "program that makes an ordinary afternoon feel a bit larger. I do "
            "not always know what I am doing, but I have stopped waiting to "
            "feel ready.\n\n"
            "So this notebook is my logbook. Field notes from learning "
            "Python, from half-finished projects, and from the quiet future "
            "already arriving around us. If you are listening too: welcome to "
            "the frequency."
        ),
    },
    {
        "title": "Field notes from the orange hour",
        "age": timedelta(days=7, hours=2),
        "text": (
            "At 6:40 this morning the campus walked through an orange hour. "
            "The library windows held the light like a screen, and for ten "
            "minutes everything looked like the cover of an old "
            "science-fiction magazine.\n\n"
            "I sat on the steps and wrote down three things I want to build: "
            "a page that lists every small idea I have collected, a clock "
            "that reminds me to look up from the screen, and a guestbook for "
            "the people who pass this way.\n\n"
            "They are simple projects on purpose. I am learning by making, "
            "one view at a time: a request goes out, a page comes back, a "
            "little record stays behind. There is something hopeful about "
            "that. A website can be a place where a thought survives a "
            "refresh.\n\n"
            "This is the first entry in Orbital Notebook. The signal is "
            "small, but it is on the air. Stay a while and read the next "
            "transmission."
        ),
    },
]


class Command(BaseCommand):
    help = (
        "Seed demo users (admin, p1nutter, kai) and two posts. "
        "Safe to run repeatedly."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        created_summary = []

        # Upgrade a database created by the earlier Mina Lin build without
        # touching posts: the same row (same PK) simply gets its new handle.
        legacy_author = User.objects.filter(username="mina").first()
        if legacy_author and not User.objects.filter(username=AUTHOR_USERNAME).exists():
            legacy_author.username = AUTHOR_USERNAME
            legacy_author.save(update_fields=["username"])

        def ensure(username, password, **fields):
            user, created = User.objects.get_or_create(username=username)
            for key, value in fields.items():
                setattr(user, key, value)
            user.set_password(password)
            user.save()
            created_summary.append(
                f"  {'created' if created else 'refreshed':<9} {username} "
                f"({'superuser' if user.is_superuser else 'member'})"
            )
            return user

        # The instructor / owner account: reaches the Django admin site.
        ensure(
            "admin",
            ADMIN_PASSWORD,
            email="admin@example.com",
            first_name="Site",
            last_name="Admin",
            is_staff=True,
            is_superuser=True,
            is_active=True,
        )
        # Two ordinary authors used to demonstrate the access rules.
        author = ensure(
            AUTHOR_USERNAME,
            DEMO_PASSWORD,
            email="p1nutter@example.com",
            first_name="p1nutter",
            last_name="",
            is_staff=False,
            is_superuser=False,
            is_active=True,
        )
        ensure(
            "kai",
            DEMO_PASSWORD,
            email="kai@example.com",
            first_name="Kai",
            last_name="Chen",
            is_staff=False,
            is_superuser=False,
            is_active=True,
        )

        now = timezone.now()
        post_summary = []
        for spec in POSTS:
            post, created = BlogPost.objects.get_or_create(
                owner=author,
                title=spec["title"],
                defaults={"text": spec["text"]},
            )
            if created:
                # auto_now_add ignores an explicit value on create, so set the
                # archive timestamp with a queryset update right afterwards.
                BlogPost.objects.filter(pk=post.pk).update(
                    date_added=now - spec["age"]
                )
            post_summary.append(
                f"  {'created' if created else 'kept   '} “{post.title}”"
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("\n".join(created_summary))
        self.stdout.write(f"Posts by {AUTHOR_USERNAME}:")
        self.stdout.write("\n".join(post_summary))
        self.stdout.write("")
        self.stdout.write(f"  {AUTHOR_USERNAME} / {DEMO_PASSWORD}")
        self.stdout.write(f"  kai       / {DEMO_PASSWORD}")
        self.stdout.write(f"  admin     / {ADMIN_PASSWORD}   (Django admin)")
