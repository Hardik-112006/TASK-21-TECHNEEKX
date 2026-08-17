from django import forms
from .models import Post, Comment

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('content', 'image')
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control border-0 bg-light rounded-3 p-3',
                'rows': 3,
                'placeholder': 'What do you want to talk about?'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control form-control-sm'})
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('content',)
        widgets = {
            'content': forms.TextInput(attrs={
                'class': 'form-control rounded-pill px-3 py-2',
                'placeholder': 'Add a comment...'
            })
        }
