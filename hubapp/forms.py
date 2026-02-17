from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Hobby, HobbyItem, Post, Profile

HOBBY_SUGGESTIONS = [
    "Reading",
    "Movies",
    "TV Shows",
    "Music",
    "Gaming",
    "Fitness",
    "Cooking",
    "Travel",
    "Art / Drawing",
    "Photography",
    "Coding",
    "Writing",
]


class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    hobbies = forms.MultipleChoiceField(
        choices=[(h, h) for h in HOBBY_SUGGESTIONS],
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2", "hobbies"]


class HobbyForm(forms.ModelForm):
    class Meta:
        model = Hobby
        fields = ["name", "description"]


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "content"]


class HobbyItemForm(forms.ModelForm):
    class Meta:
        model = HobbyItem
        fields = ["title", "notes", "status"]


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=False, label="First Name")
    last_name = forms.CharField(max_length=150, required=False, label="Last Name")
    email = forms.EmailField(required=False)

    class Meta:
        model = Profile
        fields = ["bio", "profile_pic"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us about yourself..."}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.first_name = self.cleaned_data.get("first_name", "")
            self.user.last_name = self.cleaned_data.get("last_name", "")
            self.user.email = self.cleaned_data.get("email", "")
            if commit:
                self.user.save()
        if commit:
            profile.save()
        return profile
