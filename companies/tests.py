from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Company

User = get_user_model()

class CompaniesTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', email='alice@example.com', password='Password123!')
        self.user2 = User.objects.create_user(username='bob', email='bob@example.com', password='Password123!')
        self.company = Company.objects.create(
            owner=self.user1,
            name='TechCorp Inc',
            industry='Software',
            location='San Francisco, CA',
            description='Leading tech company'
        )

    def test_company_list_view(self):
        response = self.client.get(reverse('companies:company_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TechCorp Inc')

    def test_company_detail_view(self):
        response = self.client.get(reverse('companies:company_detail', kwargs={'pk': self.company.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TechCorp Inc')
        self.assertContains(response, 'Leading tech company')

    def test_company_create(self):
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('companies:company_create'), {
            'name': 'Innovate LLC',
            'industry': 'AI & ML',
            'location': 'New York, NY',
            'description': 'AI innovations'
        })
        self.assertTrue(Company.objects.filter(name='Innovate LLC').exists())
        company = Company.objects.get(name='Innovate LLC')
        self.assertEqual(company.owner, self.user1)

    def test_company_edit_authorization(self):
        # Bob tries to edit Alice's company -> HTTP 403
        self.client.login(username='bob', password='Password123!')
        response = self.client.post(reverse('companies:company_edit', kwargs={'pk': self.company.pk}), {
            'name': 'Hacked Company',
            'description': 'Hacked description'
        })
        self.assertEqual(response.status_code, 403)

        # Alice edits her own company
        self.client.login(username='alice', password='Password123!')
        response = self.client.post(reverse('companies:company_edit', kwargs={'pk': self.company.pk}), {
            'name': 'TechCorp Global',
            'industry': 'Enterprise Software',
            'location': 'San Francisco, CA',
            'description': 'Updated vision'
        })
        self.assertRedirects(response, reverse('companies:company_detail', kwargs={'pk': self.company.pk}))
        self.company.refresh_from_db()
        self.assertEqual(self.company.name, 'TechCorp Global')
