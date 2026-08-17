from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db.utils import IntegrityError
from .models import Post, Comment, Like
from network.models import Connection, Follow

User = get_user_model()

class PostsTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', email='alice@example.com', password='Password123!')
        self.user2 = User.objects.create_user(username='bob', email='bob@example.com', password='Password123!')
        self.user3 = User.objects.create_user(username='charlie', email='charlie@example.com', password='Password123!')

    def test_post_creation(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('posts:post_create'), {'content': 'Hello ConnectSphere world!'})
        self.assertRedirects(response, reverse('posts:feed'))
        self.assertEqual(Post.objects.filter(author=self.user1).count(), 1)
        post = Post.objects.get(author=self.user1)
        self.assertEqual(post.content, 'Hello ConnectSphere world!')

    def test_post_edit_and_delete_authorization(self):
        post = Post.objects.create(author=self.user1, content='Original Post')
        
        # User2 tries to edit User1's post -> HTTP 403
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('posts:post_edit', kwargs={'pk': post.pk}), {'content': 'Hacked Post'})
        self.assertEqual(response.status_code, 403)

        # User1 edits own post
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('posts:post_edit', kwargs={'pk': post.pk}), {'content': 'Updated Post'})
        self.assertRedirects(response, reverse('posts:post_detail', kwargs={'pk': post.pk}))
        post.refresh_from_db()
        self.assertEqual(post.content, 'Updated Post')

        # User2 tries to delete User1's post -> HTTP 403
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('posts:post_delete', kwargs={'pk': post.pk}))
        self.assertEqual(response.status_code, 403)

        # User1 deletes own post
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('posts:post_delete', kwargs={'pk': post.pk}))
        self.assertRedirects(response, reverse('posts:feed'))
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_like_and_unlike_post(self):
        post = Post.objects.create(author=self.user1, content='Likeable Post')
        self.client.login(username='bob', password='Password123!')

        # Toggle Like
        response = self.client.post(reverse('posts:toggle_like', kwargs={'pk': post.pk}))
        self.assertTrue(Like.objects.filter(user=self.user2, post=post).exists())
        self.assertEqual(post.likes_count, 1)

        # Toggle Unlike
        response = self.client.post(reverse('posts:toggle_like', kwargs={'pk': post.pk}))
        self.assertFalse(Like.objects.filter(user=self.user2, post=post).exists())
        self.assertEqual(post.likes_count, 0)

    def test_prevent_duplicate_likes(self):
        post = Post.objects.create(author=self.user1, content='Post for Likes')
        Like.objects.create(user=self.user2, post=post)
        
        # Attempt duplicate like via model creation -> IntegrityError
        with self.assertRaises(IntegrityError):
            Like.objects.create(user=self.user2, post=post)

    def test_comment_creation_edit_delete_and_authorization(self):
        post = Post.objects.create(author=self.user1, content='Commentable Post')
        self.client.login(username='bob', password='Password123!')

        # Add comment
        response = self.client.post(reverse('posts:comment_create', kwargs={'post_id': post.pk}), {'content': 'Great post!'})
        self.assertEqual(Comment.objects.filter(post=post, author=self.user2).count(), 1)
        comment = Comment.objects.get(post=post, author=self.user2)
        self.assertEqual(comment.content, 'Great post!')

        # User3 tries to edit Bob's comment -> HTTP 403
        self.client.login(username='charlie', password='Password123!')
        response = self.client.post(reverse('posts:comment_edit', kwargs={'pk': comment.pk}), {'content': 'Hacked Comment'})
        self.assertEqual(response.status_code, 403)

        # Bob edits own comment
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('posts:comment_edit', kwargs={'pk': comment.pk}), {'content': 'Updated comment text'})
        self.assertRedirects(response, reverse('posts:post_detail', kwargs={'pk': post.pk}))
        comment.refresh_from_db()
        self.assertEqual(comment.content, 'Updated comment text')

        # Bob deletes own comment
        response = self.client.post(reverse('posts:comment_delete', kwargs={'pk': comment.pk}))
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_feed_visibility(self):
        post_alice = Post.objects.create(author=self.user1, content='Alice Post')
        post_bob = Post.objects.create(author=self.user2, content='Bob Post')
        post_charlie = Post.objects.create(author=self.user3, content='Charlie Post')

        # Alice follows Bob
        Follow.objects.create(follower=self.user1, following=self.user2)

        self.client.login(username='alice', password='Password123!')
        response = self.client.get(reverse('posts:feed'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice Post')
        self.assertContains(response, 'Bob Post')
        self.assertNotContains(response, 'Charlie Post')

    def test_global_search_view(self):
        Post.objects.create(author=self.user1, content='Django Web Development Tips')
        self.client.login(username='alice', password='Password123!')

        # Empty search
        response = self.client.get(reverse('global_search'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_results'], 0)

        # Search query matching post and user
        response = self.client.get(reverse('global_search'), {'q': 'Django'})
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.context['total_results'], 1)

