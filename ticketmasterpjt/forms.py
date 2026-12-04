from django import forms

from .models import SavedEvent


class SavedEventForm(forms.ModelForm):
    class Meta:
        model = SavedEvent
        exclude = ['saved_at']


class SavedEventNotesForm(forms.ModelForm):
    class Meta:
        model = SavedEvent
        fields = ['notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'e.g., Buy tickets by Friday, going with Sam',
            }),
        }
