from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model

from .models import Post, Comment, Like
from .forms import PostForm, CommentForm
from network.models import Connection, Follow
from profiles.models import Profile

User = get_user_model()

@login_required
def feed_view(request):
    search_query = request.GET.get('q', '').strip()

    # Calculate user feed IDs (self + connections + followed users)
    connected_user_ids = set(Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)),
        status='accepted'
    ).values_list('sender_id', flat=True)).union(
        set(Connection.objects.filter(
            (Q(sender=request.user) | Q(receiver=request.user)),
            status='accepted'
        ).values_list('receiver_id', flat=True))
    )

    following_user_ids = set(Follow.objects.filter(follower=request.user).values_list('following_id', flat=True))
    feed_user_ids = connected_user_ids.union(following_user_ids).union({request.user.id})

    # Posts Query
    posts_qs = Post.objects.select_related('author__profile').prefetch_related('likes', 'comments__author__profile')

    if search_query:
        posts = posts_qs.filter(
            Q(content__icontains=search_query) |
            Q(author__username__icontains=search_query) |
            Q(author__first_name__icontains=search_query) |
            Q(author__last_name__icontains=search_query)
        )
    else:
        posts = posts_qs.filter(author_id__in=feed_user_ids)

    # Attach user_has_liked property helper
    liked_post_ids = set(Like.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))
    for post in posts:
        post.is_liked_by_user = post.id in liked_post_ids

    # Sidebar data
    profile, _ = Profile.objects.get_or_create(user=request.user)
    followers_count = request.user.follower_relations.count()
    following_count = request.user.following_relations.count()
    connections_count = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)),
        status='accepted'
    ).count()

    # Recommendations
    exclude_ids = connected_user_ids.union({request.user.id})
    recommendations = User.objects.exclude(id__in=exclude_ids).select_related('profile')[:5]

    post_form = PostForm()
    comment_form = CommentForm()

    context = {
        'posts': posts,
        'post_form': post_form,
        'comment_form': comment_form,
        'profile': profile,
        'followers_count': followers_count,
        'following_count': following_count,
        'connections_count': connections_count,
        'recommendations': recommendations,
        'search_query': search_query,
    }
    return render(request, 'posts/feed.html', context)

@login_required
def post_detail_view(request, pk):
    post = get_object_or_404(
        Post.objects.select_related('author__profile').prefetch_related('likes', 'comments__author__profile'),
        pk=pk
    )
    is_liked_by_user = Like.objects.filter(user=request.user, post=post).exists()
    comment_form = CommentForm()

    context = {
        'post': post,
        'is_liked_by_user': is_liked_by_user,
        'comment_form': comment_form,
    }
    return render(request, 'posts/post_detail.html', context)

@login_required
def post_create_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Your post has been published!")
        else:
            messages.error(request, "Could not publish post. Please check the content.")
    return redirect('posts:feed')

@login_required
def post_edit_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied("You are not authorized to edit this post.")

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('posts:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(request, 'posts/post_form.html', {'form': form, 'post': post})

@login_required
def post_delete_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied("You are not authorized to delete this post.")

    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully.")
    return redirect('posts:feed')

from user_notifications.models import Notification
from django.urls import reverse

@login_required
def toggle_like_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like_obj = Like.objects.filter(user=request.user, post=post).first()

    if like_obj:
        like_obj.delete()
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        liked = True
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='post_like',
                message=f"{request.user.get_full_name() or request.user.username} liked your post.",
                target_url=reverse('posts:post_detail', kwargs={'pk': post.pk})
            )

    likes_count = post.likes.count()

    # Return JSON for AJAX requests
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')
    if is_ajax:
        return JsonResponse({
            'liked': liked,
            'likes_count': likes_count
        })

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('posts:feed')

@login_required
def comment_create_view(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment added!")
            if post.author != request.user:
                Notification.objects.create(
                    recipient=post.author,
                    sender=request.user,
                    notification_type='post_comment',
                    message=f"{request.user.get_full_name() or request.user.username} commented on your post.",
                    target_url=reverse('posts:post_detail', kwargs={'pk': post.pk})
                )
        else:
            messages.error(request, "Comment cannot be empty.")
    
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('posts:post_detail', pk=post_id)

@login_required
def comment_edit_view(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        raise PermissionDenied("You are not authorized to edit this comment.")

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, "Comment updated!")
            return redirect('posts:post_detail', pk=comment.post.pk)
    else:
        form = CommentForm(instance=comment)

    return render(request, 'posts/comment_form.html', {'form': form, 'comment': comment})

@login_required
def comment_delete_view(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        raise PermissionDenied("You are not authorized to delete this comment.")

    post_id = comment.post.pk
    if request.method == 'POST':
        comment.delete()
        messages.success(request, "Comment deleted.")
        
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('posts:post_detail', pk=post_id)
