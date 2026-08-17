from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db.utils import IntegrityError
from companies.models import Company
from .models import Job, JobApplication

User = get_user_model()

class JobsTestCase(TestCase):
    def setUp(self):
        self.poster = User.objects.create_user(username='poster', email='poster@example.com', password='Password123!')
        self.applicant = User.objects.create_user(username='applicant', email='applicant@example.com', password='Password123!')
        self.other_user = User.objects.create_user(username='other', email='other@example.com', password='Password123!')

        self.company = Company.objects.create(
            owner=self.poster,
            name='Acme Solutions',
            industry='Software',
            location='Austin, TX'
        )

        self.job = Job.objects.create(
            company=self.company,
            posted_by=self.poster,
            title='Backend Engineer',
            description='Django backend developer position',
            location='Austin, TX',
            job_type='Full-time',
            experience_level='Mid',
            salary='$120k - $140k'
        )

    def test_job_list_and_search(self):
        response = self.client.get(reverse('jobs:job_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Backend Engineer')

        # Filter by keyword search
        response = self.client.get(f"{reverse('jobs:job_list')}?q=Backend")
        self.assertContains(response, 'Backend Engineer')

        response = self.client.get(f"{reverse('jobs:job_list')}?q=NonExistent")
        self.assertNotContains(response, 'Backend Engineer')

    def test_job_multi_field_filtering(self):
        # Filter location and job type
        response = self.client.get(f"{reverse('jobs:job_list')}?location=Austin&job_type=Full-time&experience=Mid")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Backend Engineer')

        response = self.client.get(f"{reverse('jobs:job_list')}?location=London")
        self.assertNotContains(response, 'Backend Engineer')

    def test_job_creation(self):
        self.client.login(username='poster', password='Password123!')
        response = self.client.post(reverse('jobs:job_create'), {
            'title': 'Frontend Engineer',
            'company': self.company.pk,
            'location': 'Remote',
            'job_type': 'Full-time',
            'experience_level': 'Senior',
            'description': 'React & JS expert',
            'is_active': True
        })
        self.assertTrue(Job.objects.filter(title='Frontend Engineer').exists())

    def test_job_edit_and_close(self):
        # Other user cannot edit poster's job -> HTTP 403
        self.client.login(username='other', password='Password123!')
        response = self.client.post(reverse('jobs:job_edit', kwargs={'pk': self.job.pk}), {'title': 'Hacked Job'})
        self.assertEqual(response.status_code, 403)

        # Poster edits job
        self.client.login(username='poster', password='Password123!')
        response = self.client.post(reverse('jobs:job_edit', kwargs={'pk': self.job.pk}), {
            'title': 'Lead Backend Engineer',
            'company': self.company.pk,
            'location': 'Austin, TX',
            'job_type': 'Full-time',
            'experience_level': 'Senior',
            'description': 'Updated description',
            'is_active': True
        })
        self.assertRedirects(response, reverse('jobs:job_detail', kwargs={'pk': self.job.pk}))
        self.job.refresh_from_db()
        self.assertEqual(self.job.title, 'Lead Backend Engineer')

        # Poster closes job
        response = self.client.post(reverse('jobs:job_close', kwargs={'pk': self.job.pk}))
        self.job.refresh_from_db()
        self.assertFalse(self.job.is_active)

    def test_job_application_and_duplicate_prevention(self):
        self.client.login(username='applicant', password='Password123!')

        # Apply to job
        response = self.client.post(reverse('jobs:job_apply', kwargs={'pk': self.job.pk}), {
            'cover_letter': 'I am an ideal candidate for this role!'
        })
        self.assertRedirects(response, reverse('jobs:my_applications'))
        self.assertTrue(JobApplication.objects.filter(job=self.job, applicant=self.applicant).exists())

        # Attempt duplicate application via view -> warning redirect
        response = self.client.post(reverse('jobs:job_apply', kwargs={'pk': self.job.pk}), {
            'cover_letter': 'Duplicate attempt'
        })
        self.assertRedirects(response, reverse('jobs:job_detail', kwargs={'pk': self.job.pk}))
        self.assertEqual(JobApplication.objects.filter(job=self.job, applicant=self.applicant).count(), 1)

        # Attempt duplicate model creation -> IntegrityError
        with self.assertRaises(IntegrityError):
            JobApplication.objects.create(job=self.job, applicant=self.applicant, cover_letter='Direct duplicate')

    def test_job_applicant_authorization_and_status_update(self):
        application = JobApplication.objects.create(
            job=self.job,
            applicant=self.applicant,
            cover_letter='Application cover letter',
            status='submitted'
        )

        # Non-poster tries to view applicants -> HTTP 403
        self.client.login(username='other', password='Password123!')
        response = self.client.get(reverse('jobs:job_applicants', kwargs={'pk': self.job.pk}))
        self.assertEqual(response.status_code, 403)

        # Non-poster tries to update status -> HTTP 403
        response = self.client.post(reverse('jobs:update_application_status', kwargs={'pk': application.pk}), {'status': 'accepted'})
        self.assertEqual(response.status_code, 403)

        # Poster views applicants
        self.client.login(username='poster', password='Password123!')
        response = self.client.get(reverse('jobs:job_applicants', kwargs={'pk': self.job.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Application cover letter')

        # Poster updates status to shortlisted
        response = self.client.post(reverse('jobs:update_application_status', kwargs={'pk': application.pk}), {'status': 'shortlisted'})
        self.assertRedirects(response, reverse('jobs:job_applicants', kwargs={'pk': self.job.pk}))
        application.refresh_from_db()
        self.assertEqual(application.status, 'shortlisted')
