import json
import os
import threading
import urllib.request

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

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
from .models import AfterHoursCallLog
from .voice_ai import generate_receptionist_reply


def _send_via_brevo(subject, body, recipient_list):
    """Send via Brevo HTTPS API (port 443) so Render Free never blocks outbound email."""
    api_key = os.getenv("BREVO_API_KEY", "").strip()
    if not api_key:
        return False

    payload = {
        "sender": {
            "name": settings.SITE_NAME,
            "email": settings.DEFAULT_FROM_EMAIL,
        },
        "to": [{"email": addr} for addr in recipient_list if addr],
        "subject": subject,
        "textContent": body,
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return 200 <= resp.status < 300
    except Exception:
        return False


def _send_email_async(subject, body, recipient_list):
    """Send email in a background thread so slow/blocked SMTP never causes a 500 timeout."""
    def _worker():
        try:
            if _send_via_brevo(subject, body, recipient_list):
                return
            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipient_list,
                fail_silently=True,
            )
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def _send_client_confirmation(recipient_email, recipient_name, business_name="", enquiry_type="enquiry"):
    """Send a brief, professional automated thank-you email to the salon/spa owner."""
    if not recipient_email:
        return

    greeting_name = recipient_name.strip() if recipient_name and recipient_name.strip() else "there"
    business_phrase = f" for {business_name.strip()}" if business_name and business_name.strip() else ""

    subject = f"Thank You for Contacting {settings.SITE_NAME}"
    body = (
        f"Dear {greeting_name},\n\n"
        f"Thank you for reaching out to {settings.SITE_NAME}{business_phrase}. "
        f"We have received your {enquiry_type} and appreciate your interest in our reception "
        f"and appointment support services.\n\n"
        f"A member of our team is reviewing your details and will contact you shortly to discuss "
        f"how we can best support your business.\n\n"
        f"If you have any urgent questions in the meantime, simply reply to this email or reach us "
        f"at {settings.SITE_EMAIL}.\n\n"
        f"Warm regards,\n"
        f"The {settings.SITE_NAME} Team\n"
        f"{settings.SITE_TAGLINE}\n"
        f"{settings.SITE_EMAIL}\n"
    )
    _send_email_async(subject, body, [recipient_email])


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
    _send_email_async(subject, body, [settings.NOTIFICATION_EMAIL])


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
    _send_email_async(subject, body, [settings.NOTIFICATION_EMAIL])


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
                _send_client_confirmation(
                    recipient_email=instance.email,
                    recipient_name=instance.full_name,
                    business_name=instance.business_name,
                    enquiry_type="enquiry",
                )
                messages.success(
                    request,
                    "Thank you for contacting AppointBridge. We have sent a confirmation email and our team will contact you soon.",
                )
                return redirect("contact")
        else:
            active_tab = "consultation"
            consultation_form = ConsultationForm(request.POST)
            if consultation_form.is_valid():
                instance = consultation_form.save()
                _notify_consultation(instance)
                _send_client_confirmation(
                    recipient_email=instance.email,
                    recipient_name=instance.full_name,
                    business_name=instance.business_name,
                    enquiry_type="consultation request",
                )
                messages.success(
                    request,
                    "Thank you for booking a consultation with AppointBridge. We have sent a confirmation email and our team will contact you soon.",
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


@require_POST
def voice_receptionist_reply(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    message = str(payload.get("message", "")).strip()
    history = payload.get("history") or []
    if not message:
        return JsonResponse({"error": "Message is required."}, status=400)

    reply = generate_receptionist_reply(message, history if isinstance(history, list) else [])
    return JsonResponse({"reply": reply})


@require_POST
def voice_receptionist_log(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    caller_name = str(payload.get("caller_name", "")).strip()[:120]
    business_name = str(payload.get("business_name", "")).strip()[:160]
    phone = str(payload.get("phone", "")).strip()[:40]
    email = str(payload.get("email", "")).strip()[:254]
    summary = str(payload.get("summary", "After-hours AI voice enquiry")).strip()[:240]
    transcript = str(payload.get("transcript", "")).strip()

    if not transcript and not (caller_name or phone or email):
        return JsonResponse({"error": "Call details or transcript required."}, status=400)

    log = AfterHoursCallLog.objects.create(
        caller_name=caller_name,
        business_name=business_name,
        phone=phone,
        email=email,
        summary=summary,
        transcript=transcript,
    )

    _send_email_async(
        subject=f"[AppointBridge] AI After-Hours Call — {business_name or caller_name or 'New Caller'}",
        body=(
            f"New after-hours AI voice receptionist call saved.\n\n"
            f"Caller: {caller_name or 'Not provided'}\n"
            f"Business: {business_name or 'Not provided'}\n"
            f"Phone: {phone or 'Not provided'}\n"
            f"Email: {email or 'Not provided'}\n"
            f"Summary: {summary}\n\n"
            f"Transcript:\n{transcript}\n"
        ),
        recipient_list=[settings.NOTIFICATION_EMAIL],
    )

    if email:
        _send_client_confirmation(
            recipient_email=email,
            recipient_name=caller_name,
            business_name=business_name,
            enquiry_type="after-hours enquiry",
        )

    return JsonResponse({"ok": True, "id": log.id})
