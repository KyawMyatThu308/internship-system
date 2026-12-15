# accounts/forms.py

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    """Challenge B: registration form with the extra student_id and faculty fields."""

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'student_id', 'faculty')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Bootstrap styling and required fields
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})
        for name in ('first_name', 'last_name', 'email', 'student_id', 'faculty'):
            self.fields[name].required = True

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            # Every self-registered account starts with the Student role
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
        return user
