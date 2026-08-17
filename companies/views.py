from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Count
from .models import Company
from .forms import CompanyForm

def company_list_view(request):
    search_query = request.GET.get('q', '').strip()
    companies = Company.objects.annotate(active_jobs_count=Count('jobs', filter=Q(jobs__is_active=True)))

    if search_query:
        companies = companies.filter(
            Q(name__icontains=search_query) |
            Q(industry__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    context = {
        'companies': companies,
        'search_query': search_query,
    }
    return render(request, 'companies/company_list.html', context)

def company_detail_view(request, pk):
    company = get_object_or_404(Company, pk=pk)
    active_jobs = company.jobs.filter(is_active=True)
    is_owner = request.user.is_authenticated and (company.owner == request.user or request.user.is_staff)

    context = {
        'company': company,
        'active_jobs': active_jobs,
        'is_owner': is_owner,
    }
    return render(request, 'companies/company_detail.html', context)

@login_required
def company_create_view(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save(commit=False)
            company.owner = request.user
            company.save()
            messages.success(request, f"Company '{company.name}' profile created successfully!")
            return redirect('companies:company_detail', pk=company.pk)
        else:
            messages.error(request, "Error creating company profile. Please check inputs.")
    else:
        form = CompanyForm()

    return render(request, 'companies/company_form.html', {'form': form, 'title': 'Register Company Profile'})

@login_required
def company_edit_view(request, pk):
    company = get_object_or_404(Company, pk=pk)
    if company.owner != request.user and not request.user.is_staff:
        raise PermissionDenied("You are not authorized to edit this company profile.")

    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, f"Company '{company.name}' updated successfully!")
            return redirect('companies:company_detail', pk=company.pk)
        else:
            messages.error(request, "Error updating company profile.")
    else:
        form = CompanyForm(instance=company)

    return render(request, 'companies/company_form.html', {'form': form, 'company': company, 'title': f'Edit {company.name}'})
