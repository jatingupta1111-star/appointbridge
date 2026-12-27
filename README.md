# AppointBridge Website (Django)

A luxury, minimalist B2B website for **AppointBridge** — human-led remote receptionist and appointment management services for salons and spas across the United States.

## Design System
- **Charcoal:** `#292724`
- **Champagne:** `#B69A6B`
- **Beige:** `#E8DDCB`
- **Ivory:** `#F6F3ED`
- **White:** `#FFFFFF`
- **Typography:** `Playfair Display` (headings) & `Inter` (body/UI)

## Pages Included
- `/` — Full 12-section homepage
- `/services/` — Detailed breakdown of all 8 core services & booking platforms
- `/industries/` — Beauty & wellness industries served
- `/how-it-works/` — 5-step onboarding process & alignment checklist
- `/about/` — Company mission, human-led ethos & transparent India-to-US operations
- `/pricing/` — Starter, Professional & Premium custom-quoted packages + FAQ
- `/contact/` — Tabbed Consultation Booking & General Enquiry forms (saved to DB + email notification)
- `/privacy-policy/` & `/terms-of-service/` — Legal pages
- `/admin/` — Branded Django Admin for managing `ConsultationRequest` and `ContactMessage` records

## Quick Start (Local Development)

```powershell
cd C:\Users\jatin\.gemini\antigravity\scratch\appointbridge
.\.venv\Scripts\activate
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open:
- Website: `http://127.0.0.1:8000/`
- Admin dashboard: `http://127.0.0.1:8000/admin/`

## Production Notes
Copy `.env.example` to `.env` and configure:
- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`
- PostgreSQL env vars (`DB_ENGINE=django.db.backends.postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`)
- SMTP email settings for live consultation & contact notifications
- `SITE_EMAIL` and `SITE_PHONE` with your live AppointBridge contact details
