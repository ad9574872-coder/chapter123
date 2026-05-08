from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger
from django.views.generic import ListView
from taggit.models import Tag
from django.db import models
from django.db.models import Count
from .forms import EmailPostForm, SearchForm
from .models import Post
# Create your views here.
def post_list(request, tag_slug=None):
    post_list = Post.published.all()
    tag = None

    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        post_list = post_list.filter(tags__in=[tag])

    # Pagination with 3 posts per page
    paginator = Paginator(post_list, 3)
    page_number = request.GET.get('page', 1)
    try:
       posts = paginator.page(page_number)
    except PageNotAnInteger:
    # If page_number is not an integer get the first page
          posts = paginator.page(1)
    except EmptyPage:
      # If page_number is out of range get last page of resul
     posts = paginator.page(paginator.num_pages)

    return render(
        request,'blog/post/list.html',
        {'posts':posts, 'tag': tag}
    )
from django.http import Http404
def post_detail(request,year, month, day, post):
    post = get_object_or_404(
        Post,
        status=Post.Status.PUBLISHED,
        slug=post,
        publish__year=year,
        publish__month=month,
        publish__day=day)

    # Get tags
    post_tags_ids = post.tags.values_list('id', flat=True)

    # Find similar posts
    similar_posts = Post.published.filter(
        tags__in=post_tags_ids
    ).exclude(id=post.id)

    # Count same tags
    similar_posts = similar_posts.annotate(
        same_tags=Count('tags')
    ).order_by('-same_tags', '-publish')[:4]

    return render(request,'blog/post/detail.html',{'post': post, 'similar_posts': similar_posts})
class PostListView(ListView):
    """
    Alternative post list view
    """
    queryset = Post.published.all()
    context_object_name = 'posts'
    paginate_by = 3
    template_name = 'blog/post/list.html'
def post_share(request, post_id):
    # Retrieve post by id
    post = get_object_or_404(
    Post,
    id=post_id,
    status=Post.Status.PUBLISHED
    )
    if request.method == 'POST':
    # Form was submitted
     form = EmailPostForm(request.POST)
    if form.is_valid():
    # Form fields passed validation
     cd = form.cleaned_data
    # ... send email
    else:
     form = EmailPostForm()
    return render(request,'blog/post/share.html',{'post': post,'form': form})

def post_search(request):
    form = SearchForm()
    query = None
    results = []
    
    if 'query' in request.GET:
        form = SearchForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data['query']
            results = Post.published.filter(
                models.Q(title__icontains=query) | models.Q(body__icontains=query)
            ).distinct()
            
    return render(
        request,
        'blog/post/search.html',
        {
            'form': form,
            'query': query,
            'results': results
        }
    )