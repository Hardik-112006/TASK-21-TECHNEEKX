# pyrefly: ignore [missing-import]
from django.shortcuts import render, redirect, get_object_or_404
# pyrefly: ignore [missing-import]
from django.contrib.auth.decorators import login_required
# pyrefly: ignore [missing-import]
from django.contrib import messages
# pyrefly: ignore [missing-import]
from django.core.exceptions import PermissionDenied
# pyrefly: ignore [missing-import]
from django.db.models import Q
from .models import Job, JobApplication
from .forms import JobForm, JobApplicationForm
from companies.models import Company

def job_list_view(request):
    search_query = request.GET.get('q', '').strip()
    location_query = request.GET.get('location', '').strip()
    job_type_query = request.GET.get('job_type', '').strip()
    experience_query = request.GET.get('experience', '').strip()
    company_id = request.GET.get('company', '').strip()

    jobs = Job.objects.filter(is_active=True).select_related('company', 'posted_by')

    if search_query:
        jobs = jobs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(company__name__icontains=search_query)
        )

    if location_query:
        jobs = jobs.filter(location__icontains=location_query)

    if job_type_query:
        jobs = jobs.filter(job_type=job_type_query)

    if experience_query:
        jobs = jobs.filter(experience_level=experience_query)

    if company_id and company_id.isdigit():
        jobs = jobs.filter(company_id=int(company_id))

    companies = Company.objects.all()

    context = {
        'jobs': jobs,
        'search_query': search_query,
        'location_query': location_query,
        'job_type_query': job_type_query,
        'experience_query': experience_query,
        'company_id': company_id,
        'companies': companies,
        'job_type_choices': Job.JOB_TYPE_CHOICES,
        'experience_choices': Job.EXPERIENCE_LEVEL_CHOICES,
    }
    return render(request, 'jobs/job_list.html', context)

def job_detail_view(request, pk):
    job = get_object_or_404(Job.objects.select_related('company', 'posted_by'), pk=pk)
    user_application = None
    is_poster = False

    if request.user.is_authenticated:
        user_application = JobApplication.objects.filter(job=job, applicant=request.user).first()
        is_poster = (job.posted_by == request.user or (job.company and job.company.owner == request.user) or request.user.is_staff)

    application_form = JobApplicationForm()

    context = {
        'job': job,
        'user_application': user_application,
        'is_poster': is_poster,
        'application_form': application_form,
        'applications_count': job.applications.count() if is_poster else None,
    }
    return render(request, 'jobs/job_detail.html', context)

@login_required
def job_create_view(request):
    initial_data = {}
    company_id = request.GET.get('company')
    if company_id and str(company_id).isdigit():
        company = Company.objects.filter(pk=int(company_id)).first()
        if company:
            initial_data['company'] = company

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()
            messages.success(request, f"Job vacancy '{job.title}' posted successfully!")
            return redirect('jobs:job_detail', pk=job.pk)
        else:
            messages.error(request, "Error creating job posting. Please check inputs.")
    else:
        form = JobForm(initial=initial_data)

    return render(request, 'jobs/job_form.html', {'form': form, 'title': 'Post a Job Vacancy'})

@login_required
def job_edit_view(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if job.posted_by != request.user and (not job.company or job.company.owner != request.user) and not request.user.is_staff:
        raise PermissionDenied("You are not authorized to edit this job posting.")

    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f"Job '{job.title}' updated successfully!")
            return redirect('jobs:job_detail', pk=job.pk)
        else:
            messages.error(request, "Error updating job posting.")
    else:
        form = JobForm(instance=job)

    return render(request, 'jobs/job_form.html', {'form': form, 'job': job, 'title': f'Edit Job: {job.title}'})

@login_required
def job_close_view(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if job.posted_by != request.user and (not job.company or job.company.owner != request.user) and not request.user.is_staff:
        raise PermissionDenied("You are not authorized to close this job posting.")

    if request.method == 'POST':
        job.is_active = not job.is_active
        job.save()
        status_str = "reopened" if job.is_active else "closed"
        messages.info(request, f"Job posting '{job.title}' has been {status_str}.")
    return redirect('jobs:job_detail', pk=job.pk)

@login_required
def job_apply_view(request, pk):
    job = get_object_or_404(Job, pk=pk)

    if not job.is_active:
        messages.error(request, "This job posting is no longer active.")
        return redirect('jobs:job_detail', pk=job.pk)

    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, "You have already submitted an application for this job.")
        return redirect('jobs:job_detail', pk=job.pk)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.status = 'submitted'
            application.save()
            messages.success(request, f"Your application for '{job.title}' has been submitted successfully!")
            return redirect('jobs:my_applications')
        else:
            messages.error(request, "Error submitting application. Please check requirements.")
    
    return redirect('jobs:job_detail', pk=job.pk)

@login_required
def my_applications_view(request):
    applications = JobApplication.objects.filter(applicant=request.user).select_related('job__company')
    return render(request, 'jobs/my_applications.html', {'applications': applications})

@login_required
def job_applicants_view(request, pk):
    job = get_object_or_404(Job.objects.select_related('company'), pk=pk)
    if job.posted_by != request.user and (not job.company or job.company.owner != request.user) and not request.user.is_staff:
        raise PermissionDenied("You are not authorized to view applicants for this job.")

    applications = job.applications.select_related('applicant__profile')
    return render(request, 'jobs/job_applicants.html', {'job': job, 'applications': applications, 'status_choices': JobApplication.STATUS_CHOICES})

@login_required
def update_application_status_view(request, pk):
    application = get_object_or_404(JobApplication.objects.select_related('job__company'), pk=pk)
    job = application.job

    if job.posted_by != request.user and (not job.company or job.company.owner != request.user) and not request.user.is_staff:
        raise PermissionDenied("You are not authorized to update application statuses for this job.")

    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid_statuses = [choice[0] for choice in JobApplication.STATUS_CHOICES]
        if new_status in valid_statuses:
            application.status = new_status
            application.save()
            messages.success(request, f"Application status updated to '{application.get_status_display()}'.")
        else:
            messages.error(request, "Invalid status choice.")

    return redirect('jobs:job_applicants', pk=job.pk)
