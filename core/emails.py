"""Automated email delivery for AppointCove contact & consultation forms.

Uses the Resend HTTP API when RESEND_API_KEY is configured (recommended for
production — high deliverability and works even when SMTP ports are blocked).
Falls back cleanly to Django's configured EMAIL_BACKEND (console in local dev,
or SMTP if configured).
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)

RESEND_API_URL = "https://api.resend.com/emails"


def _format_from_address() -> str:
    raw = (getattr(settings, "DEFAULT_FROM_EMAIL", "") or "hello@appointcove.com").strip()
    if "<" in raw and ">" in raw:
        return raw
    site_name = getattr(settings, "SITE_NAME", "AppointCove")
    return f"{site_name} <{raw}>"


def _send_via_resend(*, to_email: str, subject: str, text_body: str, html_body: str | None = None, reply_to: str | None = None) -> bool:
    api_key = (getattr(settings, "RESEND_API_KEY", "") or "").strip()
    if not api_key:
        return False

    payload = {
        "from": _format_from_address(),
        "to": [to_email],
        "subject": subject,
        "text": text_body,
    }
    if html_body:
        payload["html"] = html_body
    if reply_to:
        payload["reply_to"] = reply_to

    req = urllib.request.Request(
        RESEND_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "AppointCove/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if 200 <= resp.status < 300:
                logger.info("Resend email sent to %s (status %s)", to_email, resp.status)
                return True
            logger.error("Resend returned unexpected status %s for %s", resp.status, to_email)
            return False
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        logger.error("Resend HTTP error %s sending to %s: %s", exc.code, to_email, body)
        return False
    except Exception:
        logger.exception("Resend request failed sending to %s", to_email)
        return False


def _send_email(*, to_email: str, subject: str, text_body: str, html_body: str | None = None, reply_to: str | None = None) -> bool:
    """Send an email via Resend if RESEND_API_KEY is set, otherwise via Django EMAIL_BACKEND."""
    if not to_email:
        return False

    if (getattr(settings, "RESEND_API_KEY", "") or "").strip():
        return _send_via_resend(
            to_email=to_email,
            subject=subject,
            text_body=text_body,
            html_body=html_body,
            reply_to=reply_to,
        )

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=_format_from_address(),
            to=[to_email],
            reply_to=[reply_to] if reply_to else None,
        )
        if html_body:
            msg.attach_alternative(html_body, "text/html")
        msg.send(fail_silently=False)
        logger.info("Django backend email sent to %s", to_email)
        return True
    except Exception:
        logger.exception("Django backend email failed sending to %s", to_email)
        return False


def _first_name(full_name: str) -> str:
    cleaned = (full_name or "").strip()
    if not cleaned:
        return "there"
    return cleaned.split()[0]


def send_consultation_emails(instance) -> None:
    """Send internal notification + automated client welcome email for a consultation request."""
    site_email = getattr(settings, "SITE_EMAIL", "hello@appointcove.com")
    notification_email = getattr(settings, "NOTIFICATION_EMAIL", site_email)

    # 1. Internal notification to AppointCove team
    admin_subject = f"[AppointCove] New Consultation Request — {instance.business_name}"
    admin_body = (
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
    _send_email(
        to_email=notification_email,
        subject=admin_subject,
        text_body=admin_body,
        reply_to=instance.email,
    )

    # 2. Automated Welcome & Thank-You email to client
    context = {
        "first_name": _first_name(instance.full_name),
        "full_name": instance.full_name,
        "business_name": instance.business_name,
        "business_type": instance.get_business_type_display(),
        "preferred_package": instance.get_preferred_package_display(),
        "booking_system": instance.booking_system or "To be discussed",
        "site_email": site_email,
        "site_url": getattr(settings, "SITE_URL", "https://appointcove.com"),
    }
    client_subject = "Thank You for Requesting a Consultation — AppointCove"
    client_text = render_to_string("emails/consultation_welcome.txt", context)
    client_html = render_to_string("emails/consultation_welcome.html", context)

    _send_email(
        to_email=instance.email,
        subject=client_subject,
        text_body=client_text,
        html_body=client_html,
        reply_to=site_email,
    )


def send_contact_emails(instance) -> None:
    """Send internal notification + automated client welcome email for a general enquiry."""
    site_email = getattr(settings, "SITE_EMAIL", "hello@appointcove.com")
    notification_email = getattr(settings, "NOTIFICATION_EMAIL", site_email)

    # 1. Internal notification to AppointCove team
    admin_subject = f"[AppointCove] New Contact Message — {instance.subject}"
    admin_body = (
        f"New contact message received.\n\n"
        f"Name: {instance.full_name}\n"
        f"Business: {instance.business_name or 'Not specified'}\n"
        f"Email: {instance.email}\n"
        f"Phone: {instance.phone or 'Not specified'}\n\n"
        f"Message:\n{instance.message}\n"
    )
    _send_email(
        to_email=notification_email,
        subject=admin_subject,
        text_body=admin_body,
        reply_to=instance.email,
    )

    # 2. Automated Welcome & Thank-You email to client
    context = {
        "first_name": _first_name(instance.full_name),
        "full_name": instance.full_name,
        "business_name": instance.business_name,
        "enquiry_subject": instance.subject,
        "site_email": site_email,
        "site_url": getattr(settings, "SITE_URL", "https://appointcove.com"),
    }
    client_subject = "Welcome to AppointCove — We've Received Your Message"
    client_text = render_to_string("emails/contact_welcome.txt", context)
    client_html = render_to_string("emails/contact_welcome.html", context)

    _send_email(
        to_email=instance.email,
        subject=client_subject,
        text_body=client_text,
        html_body=client_html,
        reply_to=site_email,
    )
