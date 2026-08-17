from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Notification

@login_required
def notification_list_view(request):
    """
    Renders notifications list for the logged in user.
    """
    filter_type = request.GET.get('filter', 'all')
    notifications_qs = Notification.objects.filter(recipient=request.user).select_related('sender__profile')

    if filter_type == 'unread':
        notifications = notifications_qs.filter(is_read=False)
    else:
        notifications = notifications_qs

    unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()

    context = {
        'notifications': notifications,
        'filter_type': filter_type,
        'unread_count': unread_count,
    }
    return render(request, 'user_notifications/notification_list.html', context)

@login_required
def mark_read_view(request, pk):
    """
    Marks a single notification as read and redirects to its target URL or list view.
    """
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()

    if notification.target_url:
        return redirect(notification.target_url)
    
    return redirect('user_notifications:notification_list')

@login_required
def mark_all_read_view(request):
    """
    Marks all notifications for the user as read.
    """
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('user_notifications:notification_list')
