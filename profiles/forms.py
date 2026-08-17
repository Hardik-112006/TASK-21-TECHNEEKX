from django import forms
from .models import Profile, Experience, Education, Skill

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('headline', 'bio', 'location', 'website', 'phone', 'profile_picture')
        widgets = {
            'headline': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Senior Full Stack Developer at Acme Corp'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell professionals about your background and achievements...'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., San Francisco, CA'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://yourwebsite.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1 (555) 000-0000'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ('company_name', 'title', 'description', 'start_date', 'end_date', 'is_current')
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company Name'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job Title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Responsibilities & key accomplishments...'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'is_current': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        is_current = cleaned_data.get('is_current')
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if is_current:
            cleaned_data['end_date'] = None
        elif not end_date:
            self.add_error('end_date', 'Please provide an end date or select "Currently Working Here".')

        if start_date and end_date and start_date > end_date:
            self.add_error('end_date', 'End date cannot be earlier than start date.')

        return cleaned_data

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ('institution', 'degree', 'field_of_study', 'start_date', 'end_date')
        widgets = {
            'institution': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'University / College Name'}),
            'degree': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Degree (e.g. Bachelor of Science)'}),
            'field_of_study': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Field of Study (e.g. Computer Science)'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and start_date > end_date:
            self.add_error('end_date', 'End date cannot be earlier than start date.')

        return cleaned_data

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Python, Django, PostgreSQL'}),
        }
