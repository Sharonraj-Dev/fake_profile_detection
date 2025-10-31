from django import forms
from .models import ProfileAnalysis

class ProfileAnalysisForm(forms.ModelForm):
    PLATFORM_CHOICES = [
        ('generic', 'Generic Social Media'),
        ('twitter', 'Twitter'),
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
    ]
    
    platform = forms.ChoiceField(choices=PLATFORM_CHOICES, initial='generic')
    
    class Meta:
        model = ProfileAnalysis
        fields = ['profile_url', 'username']
        widgets = {
            'profile_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/profile',
                'required': False
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username',
                'required': True
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        profile_url = cleaned_data.get('profile_url')
        username = cleaned_data.get('username')
        
        if not profile_url and not username:
            raise forms.ValidationError(
                "Please provide either a profile URL or username."
            )
        
        return cleaned_data