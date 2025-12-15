from django import forms
from .models import UploadedImage


class ImageUploadForm(forms.ModelForm):

    class Meta:
        model = UploadedImage
        fields = ['image']
        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            })
        }
        labels = {
            'image': 'Виберіть зображення з оцінками'
        }