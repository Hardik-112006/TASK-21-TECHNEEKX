from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Follow, Connection

User = get_user_model()

class NetworkTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', email='alice@example.com', password='Password123!')
        self.user2 = User.objects.create_user(username='bob', email='bob@example.com', password='Password123!')
        self.user3 = User.objects.create_user(username='charlie', email='charlie@example.com', password='Password123!')

    def test_follow_and_unfollow_user(self):
        self.client.login(username='alice', password='Password123!')
        
        # Follow bob
        response = self.client.post(reverse('network:follow', kwargs={'username': 'bob'}))
        self.assertTrue(Follow.objects.filter(follower=self.user1, following=self.user2).exists())
        
        # Unfollow bob
        response = self.client.post(reverse('network:unfollow', kwargs={'username': 'bob'}))
        self.assertFalse(Follow.objects.filter(follower=self.user1, following=self.user2).exists())

    def test_prevent_self_follow(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('network:follow', kwargs={'username': 'alice'}))
        self.assertFalse(Follow.objects.filter(follower=self.user1, following=self.user1).exists())

    def test_send_connection_request(self):
        self.client.login(username='alice', password='Password123!')
        
        # Send connection request to bob
        response = self.client.post(reverse('network:connect', kwargs={'username': 'bob'}))
        self.assertTrue(Connection.objects.filter(sender=self.user1, receiver=self.user2, status='pending').exists())

    def test_prevent_self_connection(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('network:connect', kwargs={'username': 'alice'}))
        self.assertFalse(Connection.objects.filter(sender=self.user1, receiver=self.user1).exists())

    def test_accept_connection_request(self):
        conn = Connection.objects.create(sender=self.user1, receiver=self.user2, status='pending')
        
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('network:accept_request', kwargs={'pk': conn.pk}))
        
        conn.refresh_from_db()
        self.assertEqual(conn.status, 'accepted')

    def test_reject_connection_request(self):
        conn = Connection.objects.create(sender=self.user1, receiver=self.user2, status='pending')
        
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('network:reject_request', kwargs={'pk': conn.pk}))
        
        conn.refresh_from_db()
        self.assertEqual(conn.status, 'rejected')

    def test_cancel_connection_request(self):
        conn = Connection.objects.create(sender=self.user1, receiver=self.user2, status='pending')
        
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('network:cancel_request', kwargs={'pk': conn.pk}))
        
        self.assertFalse(Connection.objects.filter(pk=conn.pk).exists())

    def test_remove_connection(self):
        conn = Connection.objects.create(sender=self.user1, receiver=self.user2, status='accepted')
        
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('network:remove_connection', kwargs={'username': 'bob'}))
        
        self.assertFalse(Connection.objects.filter(pk=conn.pk).exists())
