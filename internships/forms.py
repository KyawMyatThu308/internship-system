# internships/forms.py

from django import forms

from .models import InternshipRequest


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position')
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Acme Technology Co., Ltd.'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Backend Developer Intern'}),
        }
