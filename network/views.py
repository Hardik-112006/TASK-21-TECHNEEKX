from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q
from django.urls import reverse

from .models import Follow, Connection
from user_notifications.models import Notification

User = get_user_model()

@login_required
def network_dashboard_view(request):
    # Pending incoming requests
    pending_incoming = Connection.objects.filter(receiver=request.user, status='pending').select_related('sender__profile')
    
    # Pending sent requests
    pending_outgoing = Connection.objects.filter(sender=request.user, status='pending').select_related('receiver__profile')
    
    # Accepted connections
    accepted_connections = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)),
        status='accepted'
    ).select_related('sender__profile', 'receiver__profile')

    connected_user_ids = set()
    for conn in accepted_connections:
        connected_user_ids.add(conn.sender.id if conn.sender != request.user else conn.receiver.id)

    # Exclude self, already connected, and pending requests from recommendations
    pending_user_ids = set(pending_incoming.values_list('sender_id', flat=True)).union(
        set(pending_outgoing.values_list('receiver_id', flat=True))
    )
    exclude_ids = connected_user_ids.union(pending_user_ids).union({request.user.id})

    recommendations = User.objects.exclude(id__in=exclude_ids).select_related('profile')[:12]

    context = {
        'pending_incoming': pending_incoming,
        'pending_outgoing': pending_outgoing,
        'accepted_connections': accepted_connections,
        'recommendations': recommendations,
    }
    return render(request, 'network/dashboard.html', context)

@login_required
def follow_user_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        messages.error(request, "You cannot follow yourself.")
    else:
        follow_obj, created = Follow.objects.get_or_create(follower=request.user, following=target_user)
        if created:
            messages.success(request, f"You are now following {target_user.get_full_name() or target_user.username}.")
            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                notification_type='follow',
                message=f"{request.user.get_full_name() or request.user.username} started following you.",
                target_url=reverse('profiles:profile_detail', kwargs={'username': request.user.username})
            )
        else:
            messages.info(request, f"You are already following {target_user.username}.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('profiles:profile_detail', username=target_user.username)

@login_required
def unfollow_user_view(request, username):
    target_user = get_object_or_404(User, username=username)
    deleted, _ = Follow.objects.filter(follower=request.user, following=target_user).delete()
    if deleted:
        messages.success(request, f"You unfollowed {target_user.username}.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('profiles:profile_detail', username=target_user.username)

@login_required
def send_connection_request_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        messages.error(request, "You cannot connect with yourself.")
        return redirect('profiles:profile_detail', username=target_user.username)

    existing = Connection.objects.filter(
        (Q(sender=request.user, receiver=target_user) | Q(sender=target_user, receiver=request.user))
    ).first()

    if existing:
        if existing.status == 'accepted':
            messages.info(request, f"You are already connected with {target_user.username}.")
        elif existing.status == 'pending':
            messages.info(request, "A connection request is already pending.")
        elif existing.status in ['rejected', 'cancelled']:
            existing.sender = request.user
            existing.receiver = target_user
            existing.status = 'pending'
            existing.save()
            messages.success(request, f"Connection request sent to {target_user.username}!")
            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                notification_type='connection_request',
                message=f"{request.user.get_full_name() or request.user.username} sent you a connection request.",
                target_url=reverse('network:dashboard')
            )
    else:
        Connection.objects.create(sender=request.user, receiver=target_user, status='pending')
        messages.success(request, f"Connection request sent to {target_user.username}!")
        Notification.objects.create(
            recipient=target_user,
            sender=request.user,
            notification_type='connection_request',
            message=f"{request.user.get_full_name() or request.user.username} sent you a connection request.",
            target_url=reverse('network:dashboard')
        )

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('profiles:profile_detail', username=target_user.username)

@login_required
def accept_connection_request_view(request, pk):
    conn = get_object_or_404(Connection, pk=pk, receiver=request.user, status='pending')
    conn.status = 'accepted'
    conn.save()
    messages.success(request, f"You connected with {conn.sender.username}!")
    
    Notification.objects.create(
        recipient=conn.sender,
        sender=request.user,
        notification_type='connection_accepted',
        message=f"{request.user.get_full_name() or request.user.username} accepted your connection request.",
        target_url=reverse('profiles:profile_detail', kwargs={'username': request.user.username})
    )

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('network:dashboard')

@login_required
def reject_connection_request_view(request, pk):
    conn = get_object_or_404(Connection, pk=pk, receiver=request.user, status='pending')
    conn.status = 'rejected'
    conn.save()
    messages.info(request, f"Ignored connection request from {conn.sender.username}.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('network:dashboard')

@login_required
def cancel_connection_request_view(request, pk):
    conn = get_object_or_404(Connection, pk=pk, sender=request.user, status='pending')
    conn.delete()
    messages.info(request, "Connection request cancelled.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('network:dashboard')

@login_required
def remove_connection_view(request, username):
    target_user = get_object_or_404(User, username=username)
    deleted, _ = Connection.objects.filter(
        (Q(sender=request.user, receiver=target_user) | Q(sender=target_user, receiver=request.user))
    ).delete()

    if deleted:
        messages.success(request, f"Removed {target_user.username} from your connections.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('profiles:profile_detail', username=target_user.username)

@login_required
def followers_list_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    followers = User.objects.filter(following_relations__following=profile_user).select_related('profile')
    context = {
        'profile_user': profile_user,
        'users_list': followers,
        'list_title': f"Followers of {profile_user.username}",
    }
    return render(request, 'network/user_list.html', context)

@login_required
def following_list_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    following = User.objects.filter(follower_relations__follower=profile_user).select_related('profile')
    context = {
        'profile_user': profile_user,
        'users_list': following,
        'list_title': f"People followed by {profile_user.username}",
    }
    return render(request, 'network/user_list.html', context)
