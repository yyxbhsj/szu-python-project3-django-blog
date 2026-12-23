import math

from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """One public dispatch in the notebook."""

    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
    )

    class Meta:
        ordering = ["-date_added", "-id"]
        verbose_name = "blog post"
        verbose_name_plural = "blog posts"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blogs:post_detail", kwargs={"post_id": self.pk})

    @property
    def author_name(self):
        """Full name when the account has one, otherwise the username."""

        return self.owner.get_full_name().strip() or self.owner.get_username()

    @property
    def reading_minutes(self):
        words = len(self.text.split())
        return max(1, math.ceil(words / 200))
