from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from applications.models import Application
from content.models import Category, Post

User = get_user_model()


def limit_apps(form, user):
    """Content managers may only work inside their own application."""
    if user and getattr(user, 'role', '') == 'content_manager' and user.application_id and 'application' in form.fields:
        form.fields['application'].queryset = Application.objects.filter(pk=user.application_id)


class BaseForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        limit_apps(self, user)


class ApplicationForm(BaseForm):
    class Meta:
        model = Application
        fields = ['name', 'platform', 'description', 'is_active']


class CategoryForm(BaseForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'application']


class PostForm(BaseForm):
    class Meta:
        model = Post
        fields = ['title', 'post_type', 'category', 'application', 'body', 'image', 'is_published']

    def clean(self):
        d = super().clean()
        cat, app = d.get('category'), d.get('application')
        if cat and app and cat.application_id != app.pk:
            self.add_error('category', 'This category belongs to a different application.')
        return d


class UserForm(BaseForm):
    password = forms.CharField(required=False, widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'status', 'application']

    def clean_password(self):
        pw = self.cleaned_data.get('password')
        if pw:
            validate_password(pw, self.instance)
        return pw

    def clean(self):
        d = super().clean()
        if not self.instance.pk and not d.get('password'):
            self.add_error('password', 'Password is required for new users.')
        return d

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get('password'):
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class NotificationForm(forms.Form):
    application = forms.ModelChoiceField(Application.objects.all())
    target = forms.ChoiceField(choices=[('all', 'All users'), ('single', 'Single user')])
    recipient = forms.CharField(required=False)
    title = forms.CharField(max_length=100)
    message = forms.CharField()

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        limit_apps(self, user)

    def clean(self):
        d = super().clean()
        if d.get('target') == 'single' and not d.get('recipient'):
            self.add_error('recipient', 'Enter the user email or username.')
        return d
