from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "date_added")
    list_filter = ("owner", "date_added")
    search_fields = ("title", "text", "owner__username")
    readonly_fields = ("date_added",)
    fields = ("title", "text", "owner", "date_added")
    ordering = ("-date_added",)
    list_per_page = 25
