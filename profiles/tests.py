from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from datetime import date
from .models import Profile, Experience, Education, Skill

User = get_user_model()

class ProfileTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', email='alice@example.com', password='Password123!')
        self.user2 = User.objects.create_user(username='bob', email='bob@example.com', password='Password123!')
        
    def test_profile_auto_created(self):
        self.assertTrue(Profile.objects.filter(user=self.user1).exists())
        self.assertEqual(self.user1.profile.user, self.user1)

    def test_profile_detail_view(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.get(reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'alice')

    def test_profile_edit_view(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('profiles:profile_edit'), {
            'headline': 'Software Engineer',
            'bio': 'Passionate about coding.',
            'location': 'New York',
            'website': 'https://alice.dev',
            'phone': '1234567890'
        })
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.user1.profile.refresh_from_db()
        self.assertEqual(self.user1.profile.headline, 'Software Engineer')

    def test_experience_crud_and_authorization(self):
        self.client.login(username='alice', password='Password123!')
        
        # Add experience
        response = self.client.post(reverse('profiles:experience_add'), {
            'title': 'Developer',
            'company_name': 'Tech Corp',
            'start_date': date(2022, 1, 1),
            'is_current': True,
            'description': 'Building apps.'
        })
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertEqual(Experience.objects.filter(user=self.user1).count(), 1)
        exp = Experience.objects.get(user=self.user1)
        self.assertEqual(exp.title, 'Developer')

        # User2 tries to edit User1's experience -> HTTP 403 Forbidden
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('profiles:experience_edit', kwargs={'pk': exp.pk}), {
            'title': 'Hacker',
            'company_name': 'Evil Corp',
            'start_date': date(2022, 1, 1),
            'is_current': True
        })
        self.assertEqual(response.status_code, 403)

        # User1 deletes own experience
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('profiles:experience_delete', kwargs={'pk': exp.pk}))
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertEqual(Experience.objects.filter(user=self.user1).count(), 0)

    def test_education_crud_and_authorization(self):
        self.client.login(username='alice', password='Password123!')
        
        # Add education
        response = self.client.post(reverse('profiles:education_add'), {
            'institution': 'MIT',
            'degree': 'B.S.',
            'field_of_study': 'Computer Science',
            'start_date': date(2018, 9, 1),
            'end_date': date(2022, 5, 1)
        })
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertEqual(Education.objects.filter(user=self.user1).count(), 1)
        edu = Education.objects.get(user=self.user1)

        # User2 tries to delete User1's education -> HTTP 403
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('profiles:education_delete', kwargs={'pk': edu.pk}))
        self.assertEqual(response.status_code, 403)

    def test_skill_add_and_delete(self):
        self.client.login(username='alice', password='Password123!')
        
        # Add skill
        response = self.client.post(reverse('profiles:skill_add'), {'name': 'Python'})
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertTrue(Skill.objects.filter(user=self.user1, name='Python').exists())
        skill = Skill.objects.get(user=self.user1, name='Python')

        # Delete skill
        response = self.client.post(reverse('profiles:skill_delete', kwargs={'pk': skill.pk}))
        self.assertRedirects(response, reverse('profiles:profile_detail', kwargs={'username': 'alice'}))
        self.assertFalse(Skill.objects.filter(user=self.user1, name='Python').exists())
