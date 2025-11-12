from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['author', 'stars', 'text', 'artist', 'album_title', 'genre', 'year', 'photo']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
        }
