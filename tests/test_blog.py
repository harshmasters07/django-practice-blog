from datetime import timedelta

import pytest
from django.contrib.staticfiles import finders
from django.db import IntegrityError
from django.urls import reverse
from django.utils import timezone

from blog.models import Post

pytestmark = pytest.mark.django_db


def make_post(title, days_ago=None):
    """A post published some days ago. No number of days makes it a draft."""
    published_at = None if days_ago is None else timezone.now() - timedelta(days=days_ago)
    return Post.objects.create(
        title=title, slug=title.lower().replace(" ", "-"), body=f"Text of {title}", published_at=published_at
    )


def titles(response):
    return [post.title for post in response.context["posts"]]


def test_home_page_works_without_posts(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "No posts yet" in response.text


def test_pages_have_a_style_sheet(client):
    assert "/static/blog/style.css" in client.get("/").text
    assert finders.find("blog/style.css")


def test_home_lists_newest_post_first(client):
    make_post("Old", days_ago=5)
    make_post("New", days_ago=1)
    assert titles(client.get("/")) == ["New", "Old"]


def test_home_links_to_a_page_with_the_whole_post(client):
    post = make_post("Hello world", days_ago=1)
    home = client.get("/").text
    assert f'<a href="{post.get_absolute_url()}">Hello world</a>' in home
    assert "Text of Hello world" in home
    page = client.get(post.get_absolute_url()).text
    assert "<h1>Hello world</h1>" in page
    assert "<p>Text of Hello world</p>" in page


def test_post_appears_when_its_time_has_come(client):
    make_post("Now", days_ago=0)
    assert titles(client.get("/")) == ["Now"]


@pytest.mark.parametrize("days_ago", [None, -1], ids=["draft", "scheduled for tomorrow"])
def test_unpublished_posts_stay_hidden(client, days_ago):
    post = make_post("Secret", days_ago=days_ago)
    assert titles(client.get("/")) == []
    assert client.get(post.get_absolute_url()).status_code == 404


def test_two_posts_cannot_share_an_address():
    make_post("Same title", days_ago=1)
    with pytest.raises(IntegrityError):
        make_post("Same title", days_ago=2)


def test_long_lists_are_split_into_pages(client):
    for number in range(11):
        make_post(f"Post {number}", days_ago=number + 1)
    first_page = client.get("/")
    assert len(titles(first_page)) == 10
    assert 'href="?page=2"' in first_page.text
    assert titles(client.get("/?page=2")) == ["Post 10"]


def test_html_in_a_post_is_shown_as_text(client):
    post = make_post("Sneaky", days_ago=1)
    post.title = post.body = "<script>alert(1)</script>"
    post.save()
    for url in ["/", post.get_absolute_url()]:
        assert "<script>" not in client.get(url).text


def test_post_written_in_the_admin_appears_on_the_blog(admin_client):
    yesterday = timezone.now() - timedelta(days=1)
    form = {
        "title": "From the admin",
        "slug": "from-the-admin",
        "body": "Hello",
        "published_at_0": f"{yesterday:%Y-%m-%d}",
        "published_at_1": f"{yesterday:%H:%M:%S}",
    }
    response = admin_client.post(reverse("admin:blog_post_add"), form)
    assert response.status_code == 302
    assert titles(admin_client.get("/")) == ["From the admin"]


@pytest.mark.parametrize(
    "days_ago, linked", [(1, True), (None, False), (-1, False)], ids=["published", "draft", "scheduled"]
)
def test_admin_links_only_to_posts_readers_can_see(admin_client, days_ago, linked):
    post = make_post("Hello", days_ago=days_ago)
    form = admin_client.get(reverse("admin:blog_post_change", args=[post.pk])).text
    assert ("View on site" in form) == linked
