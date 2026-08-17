from django.contrib import admin
from .models import Profile, Experience, Education, Skill

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'headline', 'location', 'created_at')
    search_fields = ('user__username', 'headline', 'location')

@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name', 'title', 'start_date', 'end_date', 'is_current')
    search_fields = ('user__username', 'company_name', 'title')

@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('user', 'institution', 'degree', 'field_of_study', 'start_date', 'end_date')
    search_fields = ('user__username', 'institution', 'degree')

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('user', 'name')
    search_fields = ('user__username', 'name')
