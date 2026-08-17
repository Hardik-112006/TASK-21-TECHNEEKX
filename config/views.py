from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.db.models import Q

from profiles.models import Profile
from companies.models import Company
from jobs.models import Job
from posts.models import Post

User = get_user_model()

def root_redirect(request):
    if request.user.is_authenticated:
        return redirect('posts:feed')
    return redirect('accounts:login')

def global_search_view(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', 'all').strip()

    people_results = []
    company_results = []
    job_results = []
    post_results = []

    if query:
        # Search People
        people_results = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(profile__headline__icontains=query) |
            Q(profile__bio__icontains=query) |
            Q(profile__location__icontains=query) |
            Q(skills__name__icontains=query)
        ).distinct().select_related('profile')

        # Search Companies
        company_results = Company.objects.filter(
            Q(name__icontains=query) |
            Q(industry__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        ).distinct()

        # Search Jobs
        job_results = Job.objects.filter(
            Q(title__icontains=query) |
            Q(company__name__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query)
        ).filter(is_active=True).distinct().select_related('company')

        # Search Posts
        post_results = Post.objects.filter(
            Q(content__icontains=query) |
            Q(author__username__icontains=query) |
            Q(author__first_name__icontains=query) |
            Q(author__last_name__icontains=query)
        ).distinct().select_related('author__profile').prefetch_related('likes', 'comments')

    total_results = (
        len(people_results) +
        len(company_results) +
        len(job_results) +
        len(post_results)
    )

    context = {
        'query': query,
        'category': category,
        'people_results': people_results,
        'company_results': company_results,
        'job_results': job_results,
        'post_results': post_results,
        'total_results': total_results,
        'people_count': len(people_results),
        'company_count': len(company_results),
        'job_count': len(job_results),
        'post_count': len(post_results),
    }
    return render(request, 'search/global_search.html', context)

def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)

def custom_403_view(request, exception=None):
    return render(request, '403.html', status=403)

def custom_500_view(request):
    return render(request, '500.html', status=500)
