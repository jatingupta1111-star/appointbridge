"""Structured content matching the AppointBridge website specification."""

HERO_HIGHLIGHTS = [
    "Professional Call Handling",
    "Appointment Management",
    "Human-Led Customer Support",
]

PROBLEMS = [
    "Staff are busy attending to customers in the chair or treatment room.",
    "Incoming calls go unanswered during peak hours.",
    "Appointment requests arrive outside normal business hours.",
    "Customers need help rescheduling or cancelling without delay.",
    "Follow-ups, callbacks and confirmations take valuable time.",
]

SERVICES = [
    {
        "number": "01",
        "title": "Inbound Call Answering",
        "short": "Answer incoming customer calls using your salon's approved greeting and procedures. Handle enquiries and direct customers appropriately.",
        "details": "Every caller is greeted warmly by a real person trained on your salon's voice, service menu, and escalation guidelines.",
        "icon": "phone-in",
    },
    {
        "number": "02",
        "title": "Appointment Booking",
        "short": "Check availability, schedule appointments and confirm bookings using your authorised booking system.",
        "details": "We follow your exact booking rules, stylist or therapist preferences, durations, and buffer times.",
        "icon": "calendar",
    },
    {
        "number": "03",
        "title": "Outbound Calling",
        "short": "Contact customers for appointment confirmations, callbacks, follow-ups and other owner-approved communication.",
        "details": "Thoughtful, respectful outreach conducted strictly according to your approved scripts and schedule.",
        "icon": "phone-out",
    },
    {
        "number": "04",
        "title": "Missed Call & Voicemail Management",
        "short": "Follow up on missed calls, collect customer details and arrange callbacks.",
        "details": "Turn unanswered voicemails into organised, actionable follow-ups so potential clients feel valued.",
        "icon": "voicemail",
    },
    {
        "number": "05",
        "title": "Customer Enquiry Management",
        "short": "Answer questions about services, pricing, business hours, location and policies using information provided by the business.",
        "details": "Consistent, accurate responses drawn directly from your salon's approved knowledge sheet.",
        "icon": "message",
    },
    {
        "number": "06",
        "title": "Rescheduling & Cancellation Support",
        "short": "Help customers modify or cancel appointments according to your client's policies.",
        "details": "Polite handling of changes, waitlists, and policy reminders to help keep your calendar organised.",
        "icon": "refresh",
    },
    {
        "number": "07",
        "title": "After-Hours Customer Support",
        "short": "Keep lines covered outside normal salon hours using an agreed human schedule or an optional AI voice receptionist.",
        "details": "After-hours callers can leave booking requests, get service information and receive a prompt next-morning follow-up from our human team.",
        "icon": "moon",
    },
    {
        "number": "08",
        "title": "Appointment Confirmation & Follow-Ups",
        "short": "Contact customers to confirm upcoming appointments, follow up on enquiries and help reduce avoidable no-shows.",
        "details": "Keep upcoming schedules steady and show guests that your studio pays attention to every detail.",
        "icon": "check-circle",
    },
]

INDUSTRIES = [
    {
        "name": "Hair Salons",
        "description": "Keep stylists focused on colour, cuts and consultations while we handle bookings and enquiries.",
        "icon": "scissors",
    },
    {
        "name": "Day Spas",
        "description": "Preserve a serene guest atmosphere by moving busy phone coordination away from the front desk.",
        "icon": "sparkles",
    },
    {
        "name": "Nail Studios",
        "description": "Manage group bookings, service durations and quick reschedules without interrupting technicians.",
        "icon": "gem",
    },
    {
        "name": "Beauty Clinics",
        "description": "Professional, discreet appointment coordination for non-clinical enquiries and booking schedules.",
        "icon": "heart",
    },
    {
        "name": "Lash & Brow Studios",
        "description": "Handle fill schedules, patch-test reminders and new-client questions while artists stay hands-on.",
        "icon": "eye",
    },
    {
        "name": "Massage Studios",
        "description": "Protect the calm of every treatment room by answering calls and confirming sessions remotely.",
        "icon": "feather",
    },
]

PROCESS_STEPS = [
    {
        "number": "01",
        "title": "Free Consultation",
        "description": "We understand your business, customer volume, support needs and current appointment process.",
    },
    {
        "number": "02",
        "title": "Personalised Setup",
        "description": "We learn your services, pricing, booking policies, customer communication style and escalation procedures.",
    },
    {
        "number": "03",
        "title": "System Integration",
        "description": "We arrange authorised access to your booking platform and configure your call-handling workflow.",
    },
    {
        "number": "04",
        "title": "Support Goes Live",
        "description": "Our receptionist handles calls and appointment requests according to the agreed schedule.",
    },
    {
        "number": "05",
        "title": "Reporting & Improvement",
        "description": "You receive agreed reports on calls, enquiries, appointments and follow-ups.",
    },
]

WHY_CHOOSE = [
    {
        "title": "Human-Led First, AI After Hours",
        "description": "Real, courteous receptionists handle your daytime calls—with an optional AI voice receptionist to capture enquiries overnight.",
    },
    {
        "title": "Dedicated Salon & Spa Focus",
        "description": "Our workflows are shaped around beauty and wellness businesses, not generic call-centre queues.",
    },
    {
        "title": "Professional Communication",
        "description": "Warm, articulate phone etiquette aligned with your studio's approved greeting and brand tone.",
    },
    {
        "title": "Flexible Support Arrangements",
        "description": "Tailored coverage windows designed around your operating hours, peak days and staffing rhythm.",
    },
    {
        "title": "Appointment-Focused Workflows",
        "description": "Structured call handling centred on accurate bookings, smooth rescheduling and timely follow-ups.",
    },
    {
        "title": "Clear Reporting & Accountability",
        "description": "Transparent summaries of calls handled, enquiries logged, bookings made and pending callbacks.",
    },
]

BOOKING_PLATFORMS = [
    "Vagaro",
    "Square Appointments",
    "GlossGenius",
    "Zenoti",
    "Meevo",
    "Fresha",
]

PACKAGES = [
    {
        "slug": "starter",
        "tier": "Starter",
        "name": "Essential Reception",
        "audience": "Ideal for smaller salons.",
        "recommended": False,
        "cta_label": "Enquire for pricing",
        "features": [
            "Inbound call answering",
            "Customer enquiries",
            "Appointment booking",
            "Missed-call callbacks",
            "Basic activity reporting",
        ],
    },
    {
        "slug": "professional",
        "tier": "Professional",
        "name": "Complete Appointment Support",
        "audience": "For growing salons and spas.",
        "recommended": True,
        "cta_label": "Enquire for pricing",
        "features": [
            "Everything in Starter",
            "Outbound follow-ups",
            "Appointment confirmations",
            "Rescheduling and cancellations",
            "Optional AI voice receptionist after hours",
            "Regular reporting",
        ],
    },
    {
        "slug": "premium",
        "tier": "Premium",
        "name": "Extended Reception Support",
        "audience": "For businesses needing broader coverage.",
        "recommended": False,
        "cta_label": "Custom quotation",
        "features": [
            "Everything in Professional",
            "Human + AI voice receptionist after-hours coverage",
            "Extended inbound and outbound coverage",
            "Custom call-handling & AI greeting workflows",
            "Priority escalation & morning call summaries",
            "Custom reporting",
        ],
    },
]

FAQS = [
    {
        "question": "What services does AppointBridge provide?",
        "answer": "AppointBridge provides human-led remote receptionist and appointment management services for salons and spas. This includes inbound call answering, appointment booking, outbound calling, missed-call and voicemail follow-ups, customer enquiry handling, rescheduling and cancellation support, after-hours coverage on agreed schedules, and appointment confirmations.",
    },
    {
        "question": "Do you answer incoming and outgoing calls?",
        "answer": "Yes. Depending on your selected plan, we handle incoming customer calls using your approved greeting and procedures, as well as owner-approved outbound calls for appointment confirmations, callbacks and follow-ups.",
    },
    {
        "question": "Can you book appointments directly in our booking software?",
        "answer": "Yes. Once you provide authorised access and your booking rules, we can check availability, schedule new appointments, reschedule existing bookings and record customer details directly within your existing appointment platform.",
    },
    {
        "question": "Can you handle calls after business hours?",
        "answer": "Yes. We offer after-hours coverage through either an agreed human support schedule or an optional AI voice receptionist. After-hours AI calls capture customer details, answer basic questions about hours and services, and send structured summaries so our human team can confirm bookings the next morning.",
    },
    {
        "question": "Will our customers speak to a real person or AI?",
        "answer": "During your core business hours, calls are answered by real, human receptionists trained on your salon's procedures. The AI voice receptionist is completely optional and used specifically for after-hours or overflow coverage, transparently configured with your salon's approved greeting and escalation rules.",
    },
    {
        "question": "Do we need to change our existing phone number?",
        "answer": "No. You keep your existing salon or spa phone number. Calls can be forwarded to AppointBridge during agreed hours, overflow periods or after closing—depending on your preference and phone provider setup.",
    },
    {
        "question": "How does your onboarding process work?",
        "answer": "We start with a free consultation to understand your call volume and needs. Next, we collect your service menu, pricing, policies and communication guidelines. Then we set up authorised booking access, confirm call-handling workflows and go live on your agreed schedule.",
    },
    {
        "question": "Can you follow our salon's customer service policies?",
        "answer": "Yes. We act as an extension of your team and follow the specific greetings, cancellation policies, deposit rules, FAQs and escalation instructions you approve during onboarding.",
    },
    {
        "question": "Do you offer customised packages?",
        "answer": "Yes. While we outline three core tiers—Starter, Professional and Premium—every salon operates differently. We provide custom quotations based on your coverage hours, call volume and workflow needs.",
    },
    {
        "question": "Where is AppointBridge's team located?",
        "answer": "AppointBridge is remotely operated from India and serves salons, spas and beauty businesses across the United States. We work transparently with your team on US business schedules.",
    },
    {
        "question": "How can we get started?",
        "answer": "Simply book a free consultation through our website or send us a message on the Contact page. We'll review your current appointment workflow, discuss support options and prepare a clear proposal tailored to your business.",
    },
]
