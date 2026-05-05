from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Article,Author,Tag
import unicodedata

def normalize_text(text):
    if not text:
        return text
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    return text

def blog(request):
    articles=Article.objects.all()
    authors=Author.objects.all()
    tags=Tag.objects.all()
    author_username=request.GET.get('author')
    tag_title=request.GET.get('tag')
    search_query=request.GET.get('search')
    if author_username:
        articles = articles.filter(author__user__username=author_username)
    if tag_title:
        articles = articles.filter(tags__title=tag_title)
    if search_query:
        normalized_query = normalize_text(search_query)
        articles = articles.filter(
            Q(title__unaccent__icontains=normalized_query) | 
            Q(description__unaccent__icontains=normalized_query)
        ).distinct()
    
    paginator = Paginator(articles, 3)
    page = request.GET.get('page')
    try:
        articles = paginator.page(page)
    except PageNotAnInteger:
        articles = paginator.page(1)
    except EmptyPage:
        articles = paginator.page(paginator.num_pages)
    
    return render(request,'blog.html',context={'articles':articles,'authors':authors,'tags':tags})



def blog_detail(request,id):
    article=Article.objects.get(id=id)
    return render(request,'blog-detail.html',context={'article':article})
