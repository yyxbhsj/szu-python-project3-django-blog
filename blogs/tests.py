from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.template.defaultfilters import date as date_filter
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()
PASSWORD = "orbital-demo-2026"


class BlogTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.p1nutter = User.objects.create_user(
            username="p1nutter", password=PASSWORD, first_name="p1nutter"
        )
        cls.kai = User.objects.create_user(
            username="kai", password=PASSWORD, first_name="Kai", last_name="Chen"
        )
        cls.staff = User.objects.create_user(
            username="staffer",
            password=PASSWORD,
            is_staff=True,
        )
        cls.admin = User.objects.create_superuser(
            username="admin", password="orbital-admin-2026", email="admin@example.com"
        )
        now = timezone.now()
        cls.newest = BlogPost.objects.create(
            owner=cls.p1nutter,
            title="A small radio, still listening",
            text="First paragraph about a radio.\n\nLast line of the radio story.",
        )
        cls.older = BlogPost.objects.create(
            owner=cls.p1nutter,
            title="Field notes from the orange hour",
            text="The complete orange-hour text, with its final sentence intact.",
        )
        cls.kai_post = BlogPost.objects.create(
            owner=cls.kai,
            title="Kai writes about the night bus",
            text="A post owned by Kai, not by p1nutter.",
        )
        BlogPost.objects.filter(pk=cls.newest.pk).update(
            date_added=now - timedelta(days=1)
        )
        BlogPost.objects.filter(pk=cls.older.pk).update(
            date_added=now - timedelta(days=7)
        )
        BlogPost.objects.filter(pk=cls.kai_post.pk).update(
            date_added=now - timedelta(days=14)
        )
        cls.newest.refresh_from_db()
        cls.older.refresh_from_db()
        cls.kai_post.refresh_from_db()

    # ------------------------------------------------------------------ public
    def test_homepage_is_public_and_introduces_the_author(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blogs/home.html")
        self.assertContains(response, "p1nutter")
        self.assertContains(response, "I turn late-night ideas into small Python experiments")
        self.assertContains(response, "bugs that become lessons")
        self.assertNotContains(response, "Mina Lin")
        self.assertContains(response, "Hi, I’m")
        self.assertContains(response, "About the author")

    def test_homepage_wires_scroll_reveal_and_page_motion(self):
        response = self.client.get(reverse("blogs:home"))
        body = response.content.decode()
        self.assertContains(response, "blogs/css/motion.css")
        self.assertContains(response, "blogs/js/motion.js")
        self.assertContains(response, "data-scroll-progress")
        # The three modules of the dispatch grid fly in from the right.
        self.assertGreaterEqual(body.count('data-reveal="right"'), 3)
        self.assertIn('class="post-cell" data-reveal="right"', body)
        self.assertIn('class="about__panel" data-reveal="panel"', body)

    def test_homepage_lists_every_post_newest_first_with_dates_and_links(self):
        response = self.client.get(reverse("blogs:home"))
        posts = list(response.context["posts"])
        self.assertEqual(posts, [self.newest, self.older, self.kai_post])
        body = response.content.decode()
        self.assertLess(body.index(self.newest.title), body.index(self.older.title))
        self.assertLess(body.index(self.older.title), body.index(self.kai_post.title))
        for post in (self.newest, self.older, self.kai_post):
            self.assertContains(response, post.title)
            self.assertContains(response, post.get_absolute_url())
            self.assertContains(response, date_filter(post.date_added, "j M Y"))
            self.assertEqual(post.author_name, post.owner.get_full_name())

    def test_guest_can_read_the_full_post_text(self):
        response = self.client.get(self.newest.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blogs/post_detail.html")
        self.assertContains(response, self.newest.title)
        self.assertContains(response, "First paragraph about a radio.")
        self.assertContains(response, "Last line of the radio story.")
        self.assertNotContains(response, "Edit this post")

    def test_unknown_post_returns_404(self):
        self.assertEqual(self.client.get("/posts/99999/").status_code, 404)

    # ------------------------------------------------------------- authentication
    def test_guest_trying_to_open_new_post_form_is_sent_to_login(self):
        response = self.client.get(reverse("blogs:post_new"))
        expected = reverse("blogs:login") + "?next=" + reverse("blogs:post_new")
        self.assertRedirects(response, expected, fetch_redirect_response=False)

    def test_guest_post_to_new_is_redirected_and_creates_nothing(self):
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse("blogs:post_new"), {"title": "Guest post", "text": "Should not exist."}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("blogs:login")))
        self.assertEqual(BlogPost.objects.count(), before)
        self.assertFalse(BlogPost.objects.filter(title="Guest post").exists())

    def test_guest_trying_to_open_or_post_an_edit_is_sent_to_login(self):
        edit_url = reverse("blogs:post_edit", args=[self.newest.pk])
        self.assertEqual(self.client.get(edit_url).status_code, 302)
        self.assertTrue(self.client.get(edit_url)["Location"].startswith(reverse("blogs:login")))
        response = self.client.post(edit_url, {"title": "Hacked", "text": "Hacked."})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("blogs:login")))
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, "A small radio, still listening")

    def test_login_page_renders_and_valid_credentials_sign_in(self):
        page = self.client.get(reverse("blogs:login"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Identify your call sign.")
        self.assertContains(page, "Demo accounts for this local build")
        self.assertContains(page, "p1nutter / orbital-demo-2026")
        response = self.client.post(
            reverse("blogs:login"), {"username": "p1nutter", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("blogs:home"))
        session = self.client.session
        self.assertEqual(str(session["_auth_user_id"]), str(self.p1nutter.pk))

    def test_login_supports_next_redirect(self):
        target = reverse("blogs:post_new")
        response = self.client.post(
            reverse("blogs:login") + "?next=" + target,
            {"username": "p1nutter", "password": PASSWORD, "next": target},
        )
        self.assertRedirects(response, target)

    def test_wrong_password_does_not_sign_in(self):
        response = self.client.post(
            reverse("blogs:login"), {"username": "p1nutter", "password": "not-the-password"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(response, "Please enter a correct username and password")

    def test_logout_requires_post_and_then_signs_out(self):
        self.client.force_login(self.p1nutter)
        self.assertEqual(self.client.get(reverse("blogs:logout")).status_code, 405)
        response = self.client.post(reverse("blogs:logout"))
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_signup_creates_and_signs_in_an_ordinary_member(self):
        response = self.client.post(
            reverse("blogs:signup"),
            {
                "username": "newauthor",
                "first_name": "New",
                "last_name": "Author",
                "password1": "Quiet-orbit-signal-42!",
                "password2": "Quiet-orbit-signal-42!",
            },
        )
        self.assertRedirects(response, reverse("blogs:home"))
        user = User.objects.get(username="newauthor")
        self.assertEqual(user.get_full_name(), "New Author")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(str(self.client.session["_auth_user_id"]), str(user.pk))

    # ------------------------------------------------------------------ new post
    def test_new_post_get_requires_login_and_exposes_only_title_and_text(self):
        self.client.force_login(self.p1nutter)
        response = self.client.get(reverse("blogs:post_new"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blogs/post_new.html")
        self.assertEqual(list(response.context["form"].fields), ["title", "text"])
        self.assertContains(response, "Publish dispatch")

    def test_signed_in_user_can_publish_and_owner_is_the_signed_in_user(self):
        self.client.force_login(self.p1nutter)
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse("blogs:post_new"),
            {
                "title": "  A fresh signal  ",
                "text": "  Hello from the workbench.\n\nA second paragraph.  ",
                "owner": self.kai.pk,  # forged extra field — must be ignored
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), before + 1)
        post = BlogPost.objects.order_by("-id").first()
        self.assertEqual(post.title, "A fresh signal")
        self.assertEqual(post.text, "Hello from the workbench.\n\nA second paragraph.")
        self.assertEqual(post.owner, self.p1nutter)
        self.assertRedirects(response, post.get_absolute_url())
        # It is persisted and now the newest item on the public homepage.
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 200)
        self.assertEqual(list(BlogPost.objects.all())[0], post)

    def test_another_account_publishes_with_its_own_owner(self):
        self.client.force_login(self.kai)
        response = self.client.post(
            reverse("blogs:post_new"),
            {"title": "Kai publishes too", "text": "A short note from Kai."},
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="Kai publishes too")
        self.assertEqual(post.owner, self.kai)
        self.assertNotEqual(post.owner, self.p1nutter)

    def test_invalid_new_post_does_not_save_anything(self):
        self.client.force_login(self.p1nutter)
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse("blogs:post_new"), {"title": "   ", "text": "   "}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), before)
        self.assertFormError(
            response.context["form"], "title", "Every dispatch needs a title."
        )
        self.assertFormError(
            response.context["form"],
            "text",
            "The page is still empty — write a line or two.",
        )

    # ----------------------------------------------------------------- edit post
    def test_owner_can_open_edit_form_preloaded_with_existing_content(self):
        self.client.force_login(self.p1nutter)
        response = self.client.get(
            reverse("blogs:post_edit", args=[self.newest.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "blogs/post_edit.html")
        self.assertEqual(
            list(response.context["form"].fields), ["title", "text"]
        )
        self.assertEqual(
            response.context["form"].initial["title"], self.newest.title
        )
        self.assertEqual(
            response.context["form"].initial["text"], self.newest.text
        )
        self.assertContains(response, self.newest.title)
        self.assertContains(response, self.newest.text.splitlines()[0])
        self.assertContains(response, "Author check passed")

    def test_owner_edit_updates_the_same_post_without_duplicating_it(self):
        self.client.force_login(self.p1nutter)
        before_count = BlogPost.objects.count()
        old_date = self.newest.date_added
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.newest.pk]),
            {"title": "A small radio, now with a clearer signal", "text": "Revised text."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), before_count)
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, "A small radio, now with a clearer signal")
        self.assertEqual(self.newest.text, "Revised text.")
        self.assertEqual(self.newest.owner, self.p1nutter)
        self.assertEqual(self.newest.date_added, old_date)
        self.assertRedirects(response, self.newest.get_absolute_url())
        self.assertEqual(
            self.client.get(self.newest.get_absolute_url()).context["post"], self.newest
        )
        # The old title is gone from the public log.
        self.assertNotContains(
            self.client.get(reverse("blogs:home")), "A small radio, still listening"
        )

    def test_invalid_owner_edit_shows_errors_and_keeps_original(self):
        self.client.force_login(self.p1nutter)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.newest.pk]),
            {"title": "", "text": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, "A small radio, still listening")
        self.assertEqual(self.newest.text, "First paragraph about a radio.\n\nLast line of the radio story.")

    def test_another_signed_in_account_is_refused_before_form_processing(self):
        self.client.force_login(self.kai)
        url = reverse("blogs:post_edit", args=[self.newest.pk])
        original = (self.newest.title, self.newest.text, self.newest.owner_id)
        count = BlogPost.objects.count()

        # GET is refused with our custom 403 page.
        get_response = self.client.get(url)
        self.assertEqual(get_response.status_code, 403)
        self.assertTemplateUsed(get_response, "blogs/403.html")
        self.assertContains(get_response, "Transmission refused", status_code=403)
        self.assertContains(get_response, "Kai Chen", status_code=403)
        self.assertContains(get_response, "p1nutter", status_code=403)
        self.assertNotIn("form", get_response.context)
        self.assertNotContains(get_response, self.newest.text, status_code=403)

        # POST with even invalid data is still refused immediately: no 200
        # form re-render, no save, and the original record is untouched.
        post_response = self.client.post(url, {"title": "", "text": ""})
        self.assertEqual(post_response.status_code, 403)
        self.assertTemplateUsed(post_response, "blogs/403.html")
        self.assertNotIn("form", post_response.context)
        post_response = self.client.post(
            url, {"title": "Overwritten by Kai", "text": "This must never be saved."}
        )
        self.assertEqual(post_response.status_code, 403)
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, original[0])
        self.assertEqual(self.newest.text, original[1])
        self.assertEqual(self.newest.owner_id, original[2])
        self.assertEqual(BlogPost.objects.count(), count)

    def test_staff_membership_does_not_bypass_the_owner_check(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.newest.pk]),
            {"title": "Staff edit", "text": "Staff edit."},
        )
        self.assertEqual(response.status_code, 403)
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, "A small radio, still listening")

    def test_superuser_also_uses_admin_for_others_posts_not_the_public_edit_view(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.newest.pk]),
            {"title": "Admin wrote here", "text": "This must not be saved."},
        )
        self.assertEqual(response.status_code, 403)
        self.assertIn("admin", response.content.decode())
        self.newest.refresh_from_db()
        self.assertEqual(self.newest.title, "A small radio, still listening")

    def test_editing_a_missing_post_is_404_for_signed_in_user(self):
        self.client.force_login(self.p1nutter)
        response = self.client.get(reverse("blogs:post_edit", args=[99999]))
        self.assertEqual(response.status_code, 404)

    # ------------------------------------------------------------- UI consistency
    def test_edit_actions_are_shown_only_to_each_posts_owner(self):
        home_url = reverse("blogs:home")
        p1nutter_post_edit = reverse("blogs:post_edit", args=[self.newest.pk])
        kai_post_edit = reverse("blogs:post_edit", args=[self.kai_post.pk])

        # Visitor
        guest_home = self.client.get(home_url)
        self.assertNotContains(guest_home, p1nutter_post_edit)
        self.assertNotContains(guest_home, kai_post_edit)
        self.assertNotContains(guest_home, "Edit post")
        self.assertNotContains(
            self.client.get(self.newest.get_absolute_url()), "Edit this post"
        )

        # p1nutter sees Edit on her own dispatch only.
        self.client.force_login(self.p1nutter)
        p1nutter_home = self.client.get(home_url)
        self.assertContains(p1nutter_home, p1nutter_post_edit)
        self.assertNotContains(p1nutter_home, kai_post_edit)
        own_detail = self.client.get(self.newest.get_absolute_url())
        self.assertContains(own_detail, "Edit this post")
        self.assertContains(own_detail, p1nutter_post_edit)
        other_detail = self.client.get(self.kai_post.get_absolute_url())
        self.assertNotContains(other_detail, kai_post_edit)
        self.assertContains(other_detail, "Read-only for you")

        # Kai sees Edit on his dispatch, never on p1nutter's.
        self.client.force_login(self.kai)
        kai_home = self.client.get(home_url)
        self.assertContains(kai_home, kai_post_edit)
        self.assertNotContains(kai_home, p1nutter_post_edit)
        self.assertContains(self.client.get(self.kai_post.get_absolute_url()), "Edit this post")
        p1nutter_detail_for_kai = self.client.get(self.newest.get_absolute_url())
        self.assertNotContains(p1nutter_detail_for_kai, p1nutter_post_edit)
        self.assertContains(p1nutter_detail_for_kai, "Read-only for you")
        self.assertContains(p1nutter_detail_for_kai, "Kai Chen")

    def test_homepage_empty_state_and_new_post_prompt(self):
        BlogPost.objects.all().delete()
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The airwaves are quiet.")
        self.assertEqual(list(response.context["posts"]), [])
        self.assertNotContains(response, "post-card__title")

    # -------------------------------------------------------------------- model
    def test_model_helpers(self):
        self.assertEqual(str(self.newest), self.newest.title)
        self.assertEqual(
            self.newest.get_absolute_url(),
            reverse("blogs:post_detail", kwargs={"post_id": self.newest.pk}),
        )
        self.assertEqual(self.newest.author_name, "p1nutter")
        unnamed = BlogPost(title="A title", text="one two three", owner=self.staff)
        self.assertEqual(unnamed.author_name, "staffer")
        self.assertEqual(unnamed.reading_minutes, 1)

    def test_admin_is_available_and_lists_blog_posts(self):
        admin_page = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(admin_page.status_code, 302)  # requires staff login first
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.newest.title)


class SeedDemoCommandTests(TestCase):
    def test_seed_is_idempotent_and_upgrades_the_legacy_author_account(self):
        call_command("seed_demo", stdout=StringIO())
        author = User.objects.get(username="p1nutter")
        original_pk = author.pk
        self.assertEqual(author.get_full_name(), "p1nutter")
        self.assertEqual(author.email, "p1nutter@example.com")
        self.assertEqual(author.blog_posts.count(), 2)
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertTrue(User.objects.get(username="kai").check_password(PASSWORD))
        self.assertTrue(
            User.objects.get(username="admin").check_password("orbital-admin-2026")
        )

        # Running again keeps both starter posts and their timestamps.
        before_ids = list(BlogPost.objects.order_by("pk").values_list("pk", flat=True))
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertEqual(
            list(BlogPost.objects.order_by("pk").values_list("pk", flat=True)), before_ids
        )

        # A database seeded by the earlier build has `mina`; upgrade in place.
        author.username = "mina"
        author.save(update_fields=["username"])
        call_command("seed_demo", stdout=StringIO())
        upgraded = User.objects.get(username="p1nutter")
        self.assertEqual(upgraded.pk, original_pk)
        self.assertFalse(User.objects.filter(username="mina").exists())
        self.assertEqual(
            set(upgraded.blog_posts.values_list("pk", flat=True)), set(before_ids)
        )
        self.assertEqual(upgraded.get_full_name(), "p1nutter")
