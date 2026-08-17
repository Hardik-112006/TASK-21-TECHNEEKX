from .models import Notification
from direct_messages.models import Message

def counts(request):
    if request.user.is_authenticated:
        unread_notifications_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        unread_messages_count = Message.objects.filter(receiver=request.user, is_read=False).count()
    else:
        unread_notifications_count = 0
        unread_messages_count = 0

    return {
        'unread_notifications_count': unread_notifications_count,
        'unread_messages_count': unread_messages_count,
    }
