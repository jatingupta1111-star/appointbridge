from django.contrib import admin

from .models import AfterHoursCallLog, ConsultationRequest, ContactMessage


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = (
        "business_name",
        "full_name",
        "business_type",
        "preferred_package",
        "status",
        "created_at",
    )
    list_filter = ("status", "business_type", "preferred_package", "created_at")
    search_fields = ("business_name", "full_name", "email", "phone", "booking_system")
    readonly_fields = ("created_at", "updated_at")
    list_editable = ("status",)
    fieldsets = (
        (
            "Client Details",
            {
                "fields": (
                    "full_name",
                    "business_name",
                    "email",
                    "phone",
                    "business_type",
                    "booking_system",
                )
            },
        ),
        (
            "Enquiry Details",
            {"fields": ("preferred_package", "support_requirements")},
        ),
        (
            "Internal Tracking",
            {"fields": ("status", "internal_notes", "created_at", "updated_at")},
        ),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "full_name", "business_name", "email", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("subject", "full_name", "business_name", "email", "message")
    readonly_fields = ("created_at",)
    list_editable = ("status",)


@admin.register(AfterHoursCallLog)
class AfterHoursCallLogAdmin(admin.ModelAdmin):
    list_display = ("caller_name", "business_name", "phone", "summary", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("caller_name", "business_name", "phone", "email", "summary", "transcript")
    readonly_fields = ("created_at",)
    list_editable = ("status",)
