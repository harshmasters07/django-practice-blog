from django.contrib import admin

from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "published_at"]
    list_filter = ["published_at"]
    search_fields = ["title", "body"]
    prepopulated_fields = {"slug": ["title"]}

    def view_on_site(self, post):
        """Drafts and scheduled posts have no page yet, so they get no link."""
        return post.get_absolute_url() if Post.objects.published().contains(post) else None
