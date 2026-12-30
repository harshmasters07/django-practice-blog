from django.views.generic import DetailView, ListView

from .models import Post


class HomeView(ListView):
    template_name = "blog/home.html"
    context_object_name = "posts"
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.published()


class PostView(DetailView):
    template_name = "blog/post.html"

    def get_queryset(self):
        return Post.objects.published()
