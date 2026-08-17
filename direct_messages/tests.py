from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from direct_messages.models import Message

User = get_user_model()

class MessagingSystemTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', email='user1@example.com', password='password123', first_name='Alice')
        self.user2 = User.objects.create_user(username='user2', email='user2@example.com', password='password123', first_name='Bob')
        self.user3 = User.objects.create_user(username='user3', email='user3@example.com', password='password123', first_name='Charlie')
        self.client1 = Client()
        self.client1.login(username='user1', password='password123')

    def test_send_message_success(self):
        url = reverse('direct_messages:send_message', kwargs={'username': 'user2'})
        response = self.client1.post(url, {'content': 'Hello Bob!'})
        self.assertRedirects(response, reverse('direct_messages:conversation', kwargs={'username': 'user2'}))
        self.assertEqual(Message.objects.count(), 1)
        msg = Message.objects.first()
        self.assertEqual(msg.sender, self.user1)
        self.assertEqual(msg.receiver, self.user2)
        self.assertEqual(msg.content, 'Hello Bob!')
        self.assertFalse(msg.is_read)

    def test_conversation_authorization_and_read_status(self):
        msg = Message.objects.create(sender=self.user2, receiver=self.user1, content='Hey Alice!')
        self.assertFalse(msg.is_read)

        url = reverse('direct_messages:conversation', kwargs={'username': 'user2'})
        response = self.client1.get(url)
        self.assertEqual(response.status_code, 200)

        # Refresh message status
        msg.refresh_from_db()
        self.assertTrue(msg.is_read)

    def test_cannot_message_self(self):
        url = reverse('direct_messages:send_message', kwargs={'username': 'user1'})
        response = self.client1.post(url, {'content': 'Self message'})
        self.assertRedirects(response, reverse('direct_messages:inbox'))
        self.assertEqual(Message.objects.count(), 0)

    def test_unread_messages_count(self):
        Message.objects.create(sender=self.user2, receiver=self.user1, content='Unread 1')
        Message.objects.create(sender=self.user2, receiver=self.user1, content='Unread 2')
        Message.objects.create(sender=self.user3, receiver=self.user1, content='Unread 3')

        url = reverse('direct_messages:inbox')
        response = self.client1.get(url)
        self.assertEqual(response.context['conversations'][0]['unread_count'] + response.context['conversations'][1]['unread_count'], 3)
