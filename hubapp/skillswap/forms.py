from django import forms
from .models import UserSkill


class AddSkillForm(forms.Form):
    skill_name = forms.CharField(max_length=100, label="Skill name")
    skill_type = forms.ChoiceField(choices=UserSkill.SKILL_TYPE_CHOICES, label="Type")
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), label="Description", required=False)

    def clean_skill_name(self):
        name = self.cleaned_data["skill_name"].strip()
        if not name:
            raise forms.ValidationError("Enter a skill name.")
        return name


class SendSwapRequestForm(forms.Form):
    offered_skill_id = forms.IntegerField(widget=forms.HiddenInput)
    requested_skill_id = forms.IntegerField(widget=forms.HiddenInput)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("offered_skill_id") == cleaned.get("requested_skill_id"):
            raise forms.ValidationError("Offered and requested skills cannot be the same skill instance.")
        return cleaned
