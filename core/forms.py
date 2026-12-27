from django import forms

from .models import ConsultationRequest, ContactMessage


class ConsultationForm(forms.ModelForm):
    class Meta:
        model = ConsultationRequest
        fields = [
            "full_name",
            "business_name",
            "email",
            "phone",
            "business_type",
            "booking_system",
            "preferred_package",
            "support_requirements",
        ]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"placeholder": "Sarah Jenkins", "class": "form-input"}
            ),
            "business_name": forms.TextInput(
                attrs={"placeholder": "Lumière Hair & Spa", "class": "form-input"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "sarah@lumieresalon.com", "class": "form-input"}
            ),
            "phone": forms.TextInput(
                attrs={"placeholder": "+1 (555) 234-5678", "class": "form-input"}
            ),
            "business_type": forms.Select(attrs={"class": "form-select"}),
            "booking_system": forms.TextInput(
                attrs={
                    "placeholder": "e.g., Vagaro, Square, GlossGenius, Fresha",
                    "class": "form-input",
                }
            ),
            "preferred_package": forms.Select(attrs={"class": "form-select"}),
            "support_requirements": forms.Textarea(
                attrs={
                    "placeholder": "Tell us about your call volume, operating hours, and what support would help your team most...",
                    "rows": 4,
                    "class": "form-textarea",
                }
            ),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "business_name", "email", "phone", "subject", "message"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"placeholder": "Your full name", "class": "form-input"}
            ),
            "business_name": forms.TextInput(
                attrs={"placeholder": "Your salon or spa name", "class": "form-input"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "you@yoursalon.com", "class": "form-input"}
            ),
            "phone": forms.TextInput(
                attrs={"placeholder": "+1 (555) 000-0000", "class": "form-input"}
            ),
            "subject": forms.TextInput(
                attrs={"placeholder": "How can we help?", "class": "form-input"}
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Share your question or tell us a little about your business...",
                    "rows": 5,
                    "class": "form-textarea",
                }
            ),
        }
