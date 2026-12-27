from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .content import (
    BOOKING_PLATFORMS,
    FAQS,
    HERO_HIGHLIGHTS,
    INDUSTRIES,
    PACKAGES,
    PROBLEMS,
    PROCESS_STEPS,
    SERVICES,
    WHY_CHOOSE,
)
from .forms import ConsultationForm, ContactForm


def _notify_consultation(instance):
    subject = f"[AppointBridge] New Consultation Request — {instance.business_name}"
    body = (
        f"New consultation request received.\n\n"
        f"Name: {instance.full_name}\n"
        f"Business: {instance.business_name}\n"
        f"Email: {instance.email}\n"
        f"Phone: {instance.phone}\n"
        f"Business Type: {instance.get_business_type_display()}\n"
        f"Booking System: {instance.booking_system or 'Not specified'}\n"
        f"Package Interest: {instance.get_preferred_package_display()}\n\n"
        f"Support Requirements:\n{instance.support_requirements}\n"
    )
    send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.NOTIFICATION_EMAIL],
        fail_silently=True,
    )


def _notify_contact(instance):
    subject = f"[AppointBridge] New Contact Message — {instance.subject}"
    body = (
        f"New contact message received.\n\n"
        f"Name: {instance.full_name}\n"
        f"Business: {instance.business_name or 'Not specified'}\n"
        f"Email: {instance.email}\n"
        f"Phone: {instance.phone or 'Not specified'}\n\n"
        f"Message:\n{instance.message}\n"
    )
    send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.NOTIFICATION_EMAIL],
        fail_silently=True,
    )


def home(request):
    context = {
        "active_nav": "home",
        "hero_highlights": HERO_HIGHLIGHTS,
        "problems": PROBLEMS,
        "services": SERVICES,
        "industries": INDUSTRIES,
        "process_steps": PROCESS_STEPS,
        "why_choose": WHY_CHOOSE,
        "booking_platforms": BOOKING_PLATFORMS,
        "packages": PACKAGES,
        "faqs": FAQS,
    }
    return render(request, "home.html", context)


def services_page(request):
    context = {
        "active_nav": "services",
        "services": SERVICES,
        "booking_platforms": BOOKING_PLATFORMS,
        "why_choose": WHY_CHOOSE,
    }
    return render(request, "services.html", context)


def industries_page(request):
    context = {
        "active_nav": "industries",
        "industries": INDUSTRIES,
        "problems": PROBLEMS,
    }
    return render(request, "industries.html", context)


def how_it_works_page(request):
    context = {
        "active_nav": "how_it_works",
        "process_steps": PROCESS_STEPS,
        "booking_platforms": BOOKING_PLATFORMS,
    }
    return render(request, "how_it_works.html", context)


def about_page(request):
    context = {
        "active_nav": "about",
        "why_choose": WHY_CHOOSE,
    }
    return render(request, "about.html", context)


def pricing_page(request):
    context = {
        "active_nav": "pricing",
        "packages": PACKAGES,
        "faqs": FAQS,
    }
    return render(request, "pricing.html", context)


def contact_page(request):
    selected_package = request.GET.get("package", "unsure")
    valid_packages = {"starter", "professional", "premium", "unsure"}
    if selected_package not in valid_packages:
        selected_package = "unsure"

    consultation_form = ConsultationForm(initial={"preferred_package": selected_package})
    contact_form = ContactForm()
    active_tab = request.GET.get("tab", "consultation")

    if request.method == "POST":
        form_type = request.POST.get("form_type", "consultation")
        if form_type == "contact":
            active_tab = "message"
            contact_form = ContactForm(request.POST)
            if contact_form.is_valid():
                instance = contact_form.save()
                _notify_contact(instance)
                messages.success(
                    request,
                    "Thank you for reaching out. Your message has been received and we will respond shortly.",
                )
                return redirect("contact")
        else:
            active_tab = "consultation"
            consultation_form = ConsultationForm(request.POST)
            if consultation_form.is_valid():
                instance = consultation_form.save()
                _notify_consultation(instance)
                messages.success(
                    request,
                    "Thank you for booking a consultation. We have received your enquiry and will follow up to confirm your preferred time.",
                )
                return redirect("contact")

    context = {
        "active_nav": "contact",
        "consultation_form": consultation_form,
        "contact_form": contact_form,
        "active_tab": active_tab,
        "faqs": FAQS[:4],
    }
    return render(request, "contact.html", context)


def privacy_page(request):
    return render(request, "privacy.html", {"active_nav": ""})


def terms_page(request):
    return render(request, "terms.html", {"active_nav": ""})
