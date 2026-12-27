from django.db import models


class ConsultationRequest(models.Model):
    BUSINESS_TYPES = [
        ("hair_salon", "Hair Salon"),
        ("day_spa", "Day Spa"),
        ("nail_studio", "Nail Studio"),
        ("beauty_clinic", "Beauty Clinic"),
        ("lash_brow", "Lash & Brow Studio"),
        ("massage_studio", "Massage Studio"),
        ("wellness_medspa", "Wellness Centre / Med Spa"),
        ("other", "Other Beauty & Wellness Business"),
    ]

    PACKAGE_CHOICES = [
        ("starter", "Essential Reception (Starter)"),
        ("professional", "Complete Appointment Support (Professional)"),
        ("premium", "Extended Reception Support (Premium)"),
        ("unsure", "Not sure yet — help me choose"),
    ]

    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("scheduled", "Consultation Scheduled"),
        ("proposal", "Proposal Sent"),
        ("closed", "Closed"),
    ]

    full_name = models.CharField("Full name", max_length=120)
    business_name = models.CharField("Business name", max_length=160)
    email = models.EmailField("Work email")
    phone = models.CharField("Phone number", max_length=40)
    business_type = models.CharField(
        "Business type", max_length=40, choices=BUSINESS_TYPES, default="hair_salon"
    )
    booking_system = models.CharField(
        "Current booking software (optional)", max_length=100, blank=True
    )
    preferred_package = models.CharField(
        "Package of interest", max_length=30, choices=PACKAGE_CHOICES, default="unsure"
    )
    support_requirements = models.TextField("Support requirements")
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="new"
    )
    internal_notes = models.TextField("Internal notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Consultation Request"
        verbose_name_plural = "Consultation Requests"

    def __str__(self):
        return f"{self.business_name} — {self.full_name} ({self.get_status_display()})"


class ContactMessage(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("replied", "Replied"),
        ("archived", "Archived"),
    ]

    full_name = models.CharField("Full name", max_length=120)
    business_name = models.CharField("Business name (optional)", max_length=160, blank=True)
    email = models.EmailField("Email address")
    phone = models.CharField("Phone number (optional)", max_length=40, blank=True)
    subject = models.CharField("Subject", max_length=160)
    message = models.TextField("Message")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"{self.subject} — {self.full_name}"


class AfterHoursCallLog(models.Model):
    STATUS_CHOICES = [
        ("new", "New — Morning Follow-Up"),
        ("followed_up", "Followed Up"),
        ("booked", "Appointment Booked"),
        ("closed", "Closed"),
    ]

    caller_name = models.CharField("Caller name", max_length=120, blank=True)
    business_name = models.CharField("Salon / spa name", max_length=160, blank=True)
    phone = models.CharField("Phone number", max_length=40, blank=True)
    email = models.EmailField("Email address", blank=True)
    summary = models.CharField("Call summary", max_length=240, blank=True)
    transcript = models.TextField("Conversation transcript")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "AI After-Hours Call Log"
        verbose_name_plural = "AI After-Hours Call Logs"

    def __str__(self):
        label = self.caller_name or self.business_name or "Website Caller"
        return f"AI Call: {label} ({self.get_status_display()})"
