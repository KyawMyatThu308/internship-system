# internships/forms.py

from django import forms

from .models import InternshipRequest


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position', 'start_date', 'end_date')
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Acme Technology Co., Ltd.'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Backend Developer Intern'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get('start_date'), cleaned.get('end_date')
        if start and end and start >= end:
            self.add_error('end_date', 'End date must be later than the start date.')
        return cleaned
