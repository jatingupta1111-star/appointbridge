"""Smart AI Receptionist response engine for AppointBridge after-hours voice support."""
import json
import os
import urllib.error
import urllib.request

SYSTEM_PROMPT = (
    "You are Clara, the warm, poised after-hours AI voice receptionist for AppointBridge, "
    "a remote receptionist and appointment management agency serving salons and spas across "
    "the United States (remotely operated from India). Keep replies concise (1 to 3 short spoken "
    "sentences, no markdown, no bullet symbols) because your reply will be read aloud by voice. "
    "Services include: Inbound Call Answering, Appointment Booking, Outbound Calling, Missed Call "
    "& Voicemail Management, Customer Enquiry Management, Rescheduling & Cancellation Support, "
    "After-Hours Customer Support (human schedules or optional AI voice receptionist), and "
    "Appointment Confirmation & Follow-Ups. Packages: Starter (Essential Reception), Professional "
    "(Complete Appointment Support, recommended), and Premium (Extended Reception Support), all "
    "with custom pricing. Supported booking workflows include Vagaro, Square Appointments, "
    "GlossGenius, Zenoti, Meevo, and Fresha (not official partners). Never promise guaranteed "
    "bookings, guaranteed revenue, or 100% call answering. If the caller wants a consultation "
    "or callback, politely ask for their name, salon name, and phone number or email so the "
    "human team can follow up next morning."
)


def _call_gemini(message: str, history: list) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    contents = []
    for turn in history[-8:]:
        role = "model" if turn.get("role") == "assistant" else "user"
        text = str(turn.get("text", "")).strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 180},
    }

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={api_key}"
    )
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates") or []
            if candidates:
                parts = candidates[0].get("content", {}).get("parts") or []
                if parts and parts[0].get("text"):
                    return parts[0]["text"].strip()
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError):
        return None
    return None


def _rule_based_reply(message: str) -> str:
    text = message.lower().strip()

    if any(k in text for k in ["price", "pricing", "cost", "how much", "package", "plan", "quote"]):
        return (
            "We offer three flexible plans—Starter for essential inbound reception, "
            "Professional for complete appointment support including confirmations and optional "
            "after-hours AI, and Premium for extended coverage. All pricing is custom based on "
            "your call volume and schedule. Would you like to leave your salon name and phone "
            "number so our team can send a tailored quote?"
        )
    if any(k in text for k in ["book", "appointment", "consult", "schedule", "call back", "callback", "demo"]):
        return (
            "I would be happy to arrange a free consultation with our team. "
            "Could you please share your name, your salon or spa name, and the best phone number "
            "or email to reach you tomorrow morning?"
        )
    if any(k in text for k in ["after hour", "after-hour", "ai", "voice", "night", "weekend", "24/7", "24 7"]):
        return (
            "During business hours, your calls are answered by real, trained human receptionists. "
            "For evenings and weekends, we offer optional AI voice receptionist support—just like "
            "talking with me now—to capture enquiries and send structured summaries for our human "
            "team to confirm first thing next morning."
        )
    if any(k in text for k in ["vagaro", "square", "glossgenius", "zenoti", "meevo", "fresha", "software", "system"]):
        return (
            "We work directly within your authorised booking workflow, including platforms like "
            "Vagaro, Square Appointments, GlossGenius, Zenoti, Meevo, and Fresha. We are not "
            "official partners of those platforms, so we simply follow the access and booking rules "
            "you approve during onboarding."
        )
    if any(k in text for k in ["where", "located", "location", "india", "office", "us ", "united states"]):
        return (
            "AppointBridge is remotely operated from India and serves salons, spas, and wellness "
            "studios across the United States on agreed US business schedules."
        )
    if any(k in text for k in ["phone number", "keep my number", "forward", "change number"]):
        return (
            "No need to change your phone number. You keep your existing salon number and simply "
            "forward calls to AppointBridge during agreed hours, overflow periods, or after closing."
        )
    if any(k in text for k in ["service", "what do you do", "offer", "help"]):
        return (
            "We provide inbound call answering, appointment booking, outbound confirmations and "
            "follow-ups, missed-call and voicemail callbacks, customer enquiry handling, "
            "rescheduling and cancellation support, and after-hours coverage."
        )
    if any(k in text for k in ["salon", "spa", "nail", "lash", "brow", "massage", "clinic", "med spa", "industry"]):
        return (
            "We specialise in hair salons, day spas, nail studios, beauty clinics, lash and brow "
            "studios, and massage studios. For wellness centres and med spas, we review privacy "
            "and contractual requirements before handling any patient-related information."
        )
    if any(k in text for k in ["email", "contact", "reach", "support"]):
        return (
            "You can reach our team directly at appointbridge.support@gmail.com, or click the "
            "Save Call Summary button below to leave your details and we will follow up promptly."
        )
    if any(k in text for k in ["hello", "hi", "hey", "good evening", "good morning", "good afternoon"]):
        return (
            "Hello, thank you for calling AppointBridge after-hours support! I am Clara, your AI "
            "voice receptionist. How can I help your salon or spa today—services, pricing, booking "
            "software, or scheduling a free consultation?"
        )
    if any(k in text for k in ["thank", "bye", "goodbye", "that's all", "thats all"]):
        return (
            "Thank you for speaking with AppointBridge! Please click Save Call Summary if you "
            "would like our team to follow up tomorrow morning. Have a wonderful rest of your day."
        )

    return (
        "Thank you for sharing that. I have noted your question for our reception team. "
        "We support US salons and spas with human-led daytime reception and optional AI "
        "after-hours coverage. Would you like to know about our services, packages, or leave "
        "your details for a free consultation?"
    )


def generate_receptionist_reply(message: str, history: list) -> str:
    gemini_reply = _call_gemini(message, history)
    if gemini_reply:
        return gemini_reply
    return _rule_based_reply(message)
