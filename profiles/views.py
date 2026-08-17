from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q
from django.core.exceptions import PermissionDenied

from .models import Profile, Experience, Education, Skill
from .forms import ProfileUpdateForm, ExperienceForm, EducationForm, SkillForm
from network.models import Follow, Connection

User = get_user_model()

@login_required
def my_profile_view(request):
    return redirect('profiles:profile_detail', username=request.user.username)

@login_required
def profile_detail_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=profile_user)

    is_self = (request.user == profile_user)
    
    # Counts
    followers_count = profile_user.follower_relations.count()
    following_count = profile_user.following_relations.count()
    connections_count = Connection.objects.filter(
        (Q(sender=profile_user) | Q(receiver=profile_user)),
        status='accepted'
    ).count()

    # Relationship states
    is_following = False
    connection_status = 'none'
    connection_obj = None

    if not is_self:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
        
        # Check connection
        connection_obj = Connection.objects.filter(
            (Q(sender=request.user, receiver=profile_user) | Q(sender=profile_user, receiver=request.user))
        ).first()

        if connection_obj:
            if connection_obj.status == 'accepted':
                connection_status = 'accepted'
            elif connection_obj.status == 'pending':
                if connection_obj.sender == request.user:
                    connection_status = 'pending_sent'
                else:
                    connection_status = 'pending_received'
            elif connection_obj.status == 'rejected':
                connection_status = 'rejected'

    experiences = profile_user.experiences.all()
    educations = profile_user.educations.all()
    skills = profile_user.skills.all()
    skill_form = SkillForm()

    context = {
        'profile_user': profile_user,
        'profile': profile,
        'is_self': is_self,
        'followers_count': followers_count,
        'following_count': following_count,
        'connections_count': connections_count,
        'is_following': is_following,
        'connection_status': connection_status,
        'connection_obj': connection_obj,
        'experiences': experiences,
        'educations': educations,
        'skills': skills,
        'skill_form': skill_form,
    }
    return render(request, 'profiles/profile_detail.html', context)

@login_required
def profile_edit_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profiles:profile_detail', username=request.user.username)
        else:
            messages.error(request, "Please check the form for errors.")
    else:
        form = ProfileUpdateForm(instance=profile)

    return render(request, 'profiles/profile_edit.html', {'form': form})

# --- EXPERIENCE CRUD ---

@login_required
def experience_create_view(request):
    if request.method == 'POST':
        form = ExperienceForm(request.POST)
        if form.is_valid():
            exp = form.save(commit=False)
            exp.user = request.user
            exp.save()
            messages.success(request, "Experience added successfully!")
            return redirect('profiles:profile_detail', username=request.user.username)
    else:
        form = ExperienceForm()
    return render(request, 'profiles/experience_form.html', {'form': form, 'title': 'Add Experience'})

@login_required
def experience_edit_view(request, pk):
    exp = get_object_or_404(Experience, pk=pk)
    if exp.user != request.user:
        raise PermissionDenied("You are not authorized to edit this experience.")

    if request.method == 'POST':
        form = ExperienceForm(request.POST, instance=exp)
        if form.is_valid():
            form.save()
            messages.success(request, "Experience updated successfully!")
            return redirect('profiles:profile_detail', username=request.user.username)
    else:
        form = ExperienceForm(instance=exp)
    return render(request, 'profiles/experience_form.html', {'form': form, 'title': 'Edit Experience'})

@login_required
def experience_delete_view(request, pk):
    exp = get_object_or_404(Experience, pk=pk)
    if exp.user != request.user:
        raise PermissionDenied("You are not authorized to delete this experience.")
    
    if request.method == 'POST':
        exp.delete()
        messages.success(request, "Experience deleted successfully.")
    return redirect('profiles:profile_detail', username=request.user.username)

# --- EDUCATION CRUD ---

@login_required
def education_create_view(request):
    if request.method == 'POST':
        form = EducationForm(request.POST)
        if form.is_valid():
            edu = form.save(commit=False)
            edu.user = request.user
            edu.save()
            messages.success(request, "Education added successfully!")
            return redirect('profiles:profile_detail', username=request.user.username)
    else:
        form = EducationForm()
    return render(request, 'profiles/education_form.html', {'form': form, 'title': 'Add Education'})

@login_required
def education_edit_view(request, pk):
    edu = get_object_or_404(Education, pk=pk)
    if edu.user != request.user:
        raise PermissionDenied("You are not authorized to edit this education.")

    if request.method == 'POST':
        form = EducationForm(request.POST, instance=edu)
        if form.is_valid():
            form.save()
            messages.success(request, "Education updated successfully!")
            return redirect('profiles:profile_detail', username=request.user.username)
    else:
        form = EducationForm(instance=edu)
    return render(request, 'profiles/education_form.html', {'form': form, 'title': 'Edit Education'})

@login_required
def education_delete_view(request, pk):
    edu = get_object_or_404(Education, pk=pk)
    if edu.user != request.user:
        raise PermissionDenied("You are not authorized to delete this education.")
    
    if request.method == 'POST':
        edu.delete()
        messages.success(request, "Education deleted successfully.")
    return redirect('profiles:profile_detail', username=request.user.username)

# --- SKILL CRUD ---

@login_required
def skill_add_view(request):
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            skill_name = form.cleaned_data['name'].strip()
            if not Skill.objects.filter(user=request.user, name__iexact=skill_name).exists():
                Skill.objects.create(user=request.user, name=skill_name)
                messages.success(request, f"Skill '{skill_name}' added!")
            else:
                messages.info(request, f"Skill '{skill_name}' is already listed.")
    return redirect('profiles:profile_detail', username=request.user.username)

@login_required
def skill_delete_view(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    if skill.user != request.user:
        raise PermissionDenied("You are not authorized to delete this skill.")
    
    if request.method == 'POST':
        skill.delete()
        messages.success(request, "Skill removed.")
    return redirect('profiles:profile_detail', username=request.user.username)
