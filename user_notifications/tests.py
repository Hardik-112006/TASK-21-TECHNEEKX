from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from user_notifications.models import Notification

User = get_user_model()

class NotificationSystemTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='notif_user1', email='notif1@example.com', password='password123')
        self.user2 = User.objects.create_user(username='notif_user2', email='notif2@example.com', password='password123')
        self.client1 = Client()
        self.client1.login(username='notif_user1', password='password123')

    def test_notification_creation(self):
        notif = Notification.objects.create(
            recipient=self.user1,
            sender=self.user2,
            notification_type='follow',
            message='user2 followed you.',
            target_url='/profile/notif_user2/'
        )
        self.assertEqual(Notification.objects.count(), 1)
        self.assertFalse(notif.is_read)

    def test_mark_single_notification_read(self):
        notif = Notification.objects.create(
            recipient=self.user1,
            sender=self.user2,
            notification_type='follow',
            message='user2 followed you.',
            target_url='/profile/notif_user2/'
        )
        url = reverse('user_notifications:mark_read', kwargs={'pk': notif.pk})
        response = self.client1.get(url)
        self.assertRedirects(response, '/profile/notif_user2/')
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

    def test_mark_all_notifications_read(self):
        Notification.objects.create(recipient=self.user1, sender=self.user2, notification_type='follow', message='1')
        Notification.objects.create(recipient=self.user1, sender=self.user2, notification_type='post_like', message='2')

        url = reverse('user_notifications:mark_all_read')
        response = self.client1.get(url)
        self.assertRedirects(response, reverse('user_notifications:notification_list'))

        unread_count = Notification.objects.filter(recipient=self.user1, is_read=False).count()
        self.assertEqual(unread_count, 0)
