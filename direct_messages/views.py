from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q, Max, Count
from django.urls import reverse
from django.core.exceptions import PermissionDenied

from .models import Message
from user_notifications.models import Notification
from network.models import Connection

User = get_user_model()

@login_required
def inbox_view(request):
    """
    Main messaging dashboard with conversation list on left.
    Optionally redirects to first conversation if available.
    """
    conversations = _get_conversations_list(request.user)

    search_query = request.GET.get('q', '').strip()
    user_search_results = []
    if search_query:
        user_search_results = User.objects.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        ).exclude(id=request.user.id).select_related('profile')[:10]

    context = {
        'conversations': conversations,
        'active_conversation_user': None,
        'messages_list': [],
        'search_query': search_query,
        'user_search_results': user_search_results,
    }
    return render(request, 'direct_messages/inbox.html', context)

@login_required
def conversation_view(request, username):
    """
    Two-column inbox view with an active conversation with target_user.
    """
    target_user = get_object_or_404(User, username=username)

    if target_user == request.user:
        messages.warning(request, "You cannot send messages to yourself.")
        return redirect('direct_messages:inbox')

    # Retrieve all messages between request.user and target_user
    messages_list = Message.objects.filter(
        (Q(sender=request.user, receiver=target_user) | Q(sender=target_user, receiver=request.user))
    ).select_related('sender__profile', 'receiver__profile').order_by('created_at')

    # Mark incoming messages as read
    Message.objects.filter(
        sender=target_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    conversations = _get_conversations_list(request.user)

    context = {
        'conversations': conversations,
        'active_conversation_user': target_user,
        'messages_list': messages_list,
        'search_query': '',
        'user_search_results': [],
    }
    return render(request, 'direct_messages/inbox.html', context)

@login_required
def send_message_view(request, username):
    """
    Send a message to target_user via POST.
    """
    if request.method != 'POST':
        return redirect('direct_messages:conversation', username=username)

    target_user = get_object_or_404(User, username=username)

    if target_user == request.user:
        messages.error(request, "You cannot send messages to yourself.")
        return redirect('direct_messages:inbox')

    content = request.POST.get('content', '').strip()
    if not content:
        messages.error(request, "Message cannot be empty.")
        return redirect('direct_messages:conversation', username=username)

    # Save message
    msg = Message.objects.create(
        sender=request.user,
        receiver=target_user,
        content=content
    )

    # Create notification for receiver
    sender_name = request.user.get_full_name() or request.user.username
    Notification.objects.create(
        recipient=target_user,
        sender=request.user,
        notification_type='new_message',
        message=f"{sender_name} sent you a message: '{content[:30]}{'...' if len(content) > 30 else ''}'",
        target_url=reverse('direct_messages:conversation', kwargs={'username': request.user.username})
    )

    return redirect('direct_messages:conversation', username=username)

@login_required
def start_conversation_view(request):
    """
    Allows user to pick a contact or search user to start a conversation.
    """
    query = request.GET.get('q', '').strip()
    if query:
        target_user = User.objects.filter(username__iexact=query).first()
        if target_user and target_user != request.user:
            return redirect('direct_messages:conversation', username=target_user.username)

    # Fetch accepted connections as default start conversation targets
    connections = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)),
        status='accepted'
    ).select_related('sender__profile', 'receiver__profile')

    connected_users = []
    for conn in connections:
        other_user = conn.receiver if conn.sender == request.user else conn.sender
        connected_users.append(other_user)

    return render(request, 'direct_messages/start_conversation.html', {
        'connected_users': connected_users,
        'query': query
    })

def _get_conversations_list(user):
    """
    Helper function to aggregate user conversations, latest message, and unread counts.
    """
    # Fetch all user IDs who exchanged messages with `user`
    sent_to = Message.objects.filter(sender=user).values_list('receiver_id', flat=True)
    received_from = Message.objects.filter(receiver=user).values_list('sender_id', flat=True)
    partner_ids = set(sent_to).union(set(received_from))

    partners = User.objects.filter(id__in=partner_ids).select_related('profile')

    conversations_data = []
    for partner in partners:
        latest_msg = Message.objects.filter(
            (Q(sender=user, receiver=partner) | Q(sender=partner, receiver=user))
        ).order_by('-created_at').first()

        unread_count = Message.objects.filter(
            sender=partner,
            receiver=user,
            is_read=False
        ).count()

        conversations_data.append({
            'partner': partner,
            'latest_message': latest_msg,
            'unread_count': unread_count,
        })

    # Sort conversations by latest message creation timestamp descending
    conversations_data.sort(
        key=lambda x: x['latest_message'].created_at if x['latest_message'] else None,
        reverse=True
    )
    return conversations_data
