/* AppointBridge — Instant After-Hours AI Assistant
   Zero-latency local answers for core FAQs + server fallback
   for open-ended questions / Gemini LLM, with Web Speech API. */

document.addEventListener("DOMContentLoaded", () => {
  const widget = document.getElementById("voice-ai-widget");
  if (!widget) return;

  const fab = document.getElementById("voice-ai-fab");
  const closeBtn = document.getElementById("voice-ai-close");
  const micBtn = document.getElementById("voice-ai-mic");
  const muteBtn = document.getElementById("voice-ai-mute");
  const saveToggleBtn = document.getElementById("voice-ai-save-toggle");
  const savePanel = document.getElementById("voice-ai-save-panel");
  const saveForm = document.getElementById("voice-ai-save-form");
  const saveStatus = document.getElementById("voice-ai-save-status");
  const textForm = document.getElementById("voice-ai-text-form");
  const textInput = document.getElementById("voice-ai-input");
  const transcriptEl = document.getElementById("voice-ai-transcript");
  const statusEl = document.getElementById("voice-ai-status");

  const greeting =
    "Hello, thank you for calling AppointBridge after-hours support! I am your AI assistant. Tap the microphone to speak or type below. How can I help your salon or spa today?";

  const history = [];
  let isOpen = false;
  let isListening = false;
  let voiceEnabled = true;
  let greeted = false;
  let cachedVoice = null;

  const getCsrfToken = () => {
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    if (match) return decodeURIComponent(match[1]);
    const input = document.querySelector("input[name='csrfmiddlewaretoken']");
    return input ? input.value : "";
  };

  const setStatus = (label, mode = "idle") => {
    statusEl.textContent = label;
    widget.dataset.state = mode;
  };

  const appendMessage = (role, text) => {
    history.push({ role, text });
    const bubble = document.createElement("div");
    bubble.className = `va-msg va-msg-${role}`;
    bubble.textContent = text;
    transcriptEl.appendChild(bubble);
    transcriptEl.scrollTop = transcriptEl.scrollHeight;
  };

  // Pre-cache preferred voice so speech starts immediately
  const loadVoice = () => {
    if (!("speechSynthesis" in window)) return;
    const voices = window.speechSynthesis.getVoices() || [];
    const preferred = [
      "Google US English",
      "Samantha",
      "Microsoft Aria",
      "Microsoft Jenny",
      "Karen",
    ];
    for (const name of preferred) {
      const found = voices.find((v) => v.name.includes(name) && v.lang.startsWith("en"));
      if (found) {
        cachedVoice = found;
        return;
      }
    }
    cachedVoice =
      voices.find((v) => v.lang.startsWith("en-US")) ||
      voices.find((v) => v.lang.startsWith("en")) ||
      null;
  };

  if ("speechSynthesis" in window) {
    loadVoice();
    window.speechSynthesis.onvoiceschanged = loadVoice;
  }

  const speak = (text) => {
    if (!voiceEnabled || !("speechSynthesis" in window)) {
      setStatus("Ready — tap mic or type", "idle");
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    if (cachedVoice) utter.voice = cachedVoice;
    utter.rate = 1.04;
    utter.pitch = 1.0;
    utter.onstart = () => setStatus("AI Assistant is speaking...", "speaking");
    utter.onend = () => setStatus("Ready — tap mic or type", "idle");
    utter.onerror = () => setStatus("Ready — tap mic or type", "idle");
    window.speechSynthesis.speak(utter);
  };

  // Instant zero-latency answers for common AppointBridge enquiries
  const getInstantReply = (message) => {
    const t = message.toLowerCase().trim();
    if (/(price|pricing|cost|how much|package|plan|quote)/.test(t)) {
      return "We offer three flexible plans—Starter for essential inbound reception, Professional for complete appointment support including confirmations and optional after-hours AI, and Premium for extended coverage. All pricing is custom based on your call volume and schedule. Would you like to leave your salon name and phone number for a tailored quote?";
    }
    if (/(book|appointment|consult|schedule|call back|callback|demo)/.test(t)) {
      return "I would be happy to arrange a free consultation with our team. Could you share your name, your salon or spa name, and the best phone number or email to reach you tomorrow morning?";
    }
    if (/(after hour|after-hour|ai|voice|night|weekend|24\/7|24 7)/.test(t)) {
      return "During business hours, your calls are answered by real, trained human receptionists. For evenings and weekends, we offer optional AI voice support to capture enquiries and send structured summaries for our human team to confirm first thing next morning.";
    }
    if (/(vagaro|square|glossgenius|zenoti|meevo|fresha|software|system)/.test(t)) {
      return "We work directly within your authorised booking workflow, including Vagaro, Square Appointments, GlossGenius, Zenoti, Meevo, and Fresha. We are not official partners of those platforms—we simply follow the access and booking rules you approve during onboarding.";
    }
    if (/(where|located|location|india|office|united states)/.test(t)) {
      return "AppointBridge is remotely operated from India and serves salons, spas, and wellness studios across the United States on agreed US business schedules.";
    }
    if (/(phone number|keep my number|forward|change number)/.test(t)) {
      return "No need to change your phone number. You keep your existing salon number and simply forward calls to AppointBridge during agreed hours, overflow periods, or after closing.";
    }
    if (/(service|what do you do|offer|help)/.test(t)) {
      return "We provide inbound call answering, appointment booking, outbound confirmations and follow-ups, missed-call and voicemail callbacks, customer enquiry handling, rescheduling and cancellation support, and after-hours coverage.";
    }
    if (/(salon|spa|nail|lash|brow|massage|clinic|med spa|industry)/.test(t)) {
      return "We specialise in hair salons, day spas, nail studios, beauty clinics, lash and brow studios, and massage studios. For wellness centres and med spas, we review privacy and contractual requirements before handling any patient-related information.";
    }
    if (/(email|contact|reach|support)/.test(t)) {
      return "You can reach our team directly at appointbridge.support@gmail.com, or click Save Call Summary below to leave your details for prompt follow-up.";
    }
    if (/^(hi|hello|hey|good evening|good morning|good afternoon)\b/.test(t)) {
      return "Hello, thank you for calling AppointBridge after-hours support! How can I help your salon or spa today—services, pricing, booking software, or scheduling a free consultation?";
    }
    if (/(thank|bye|goodbye|that's all|thats all)/.test(t)) {
      return "Thank you for speaking with AppointBridge! Click Save Call Summary if you would like our team to follow up tomorrow morning. Have a wonderful rest of your day.";
    }
    return null;
  };

  const sendMessage = async (text) => {
    const clean = text.trim();
    if (!clean) return;
    appendMessage("user", clean);

    // 1. Instant response (0ms wait) for all common AppointBridge topics
    const instant = getInstantReply(clean);
    if (instant) {
      appendMessage("assistant", instant);
      speak(instant);
      return;
    }

    // 2. Server fallback for open-ended questions (or Gemini API when configured)
    setStatus("Responding...", "thinking");
    try {
      const resp = await fetch("/api/voice-receptionist/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
        },
        body: JSON.stringify({
          message: clean,
          history: history.slice(0, -1),
        }),
      });
      const data = await resp.json();
      const reply =
        data.reply ||
        "Thank you for sharing that. I have noted your question—click Save Call Summary below or email appointbridge.support@gmail.com for a prompt reply.";
      appendMessage("assistant", reply);
      speak(reply);
    } catch {
      const fallback =
        "Thank you for sharing that. I have noted your question for our team. You can leave your details using Save Call Summary below or email appointbridge.support@gmail.com.";
      appendMessage("assistant", fallback);
      speak(fallback);
    }
  };

  // SpeechRecognition setup
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recognition = null;

  if (SpeechRec) {
    recognition = new SpeechRec();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isListening = true;
      micBtn.classList.add("listening");
      setStatus("Listening... speak now", "listening");
    };

    recognition.onresult = (event) => {
      const spoken = event.results?.[0]?.[0]?.transcript || "";
      if (spoken.trim()) {
        sendMessage(spoken);
      }
    };

    recognition.onerror = (event) => {
      isListening = false;
      micBtn.classList.remove("listening");
      if (event.error === "not-allowed") {
        setStatus("Mic blocked — type below instead", "idle");
      } else {
        setStatus("Couldn't hear — tap mic or type", "idle");
      }
    };

    recognition.onend = () => {
      isListening = false;
      micBtn.classList.remove("listening");
      if (widget.dataset.state === "listening") {
        setStatus("Ready — tap mic or type", "idle");
      }
    };
  } else if (micBtn) {
    micBtn.disabled = true;
    micBtn.title = "Voice input not supported in this browser — use text below.";
  }

  const openWidget = () => {
    isOpen = true;
    widget.classList.add("open");
    widget.setAttribute("aria-hidden", "false");
    fab.setAttribute("aria-expanded", "true");
    if (!greeted) {
      greeted = true;
      appendMessage("assistant", greeting);
      speak(greeting);
    }
  };

  const closeWidget = () => {
    isOpen = false;
    widget.classList.remove("open");
    widget.setAttribute("aria-hidden", "true");
    fab.setAttribute("aria-expanded", "false");
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    if (recognition && isListening) recognition.stop();
  };

  fab.addEventListener("click", () => (isOpen ? closeWidget() : openWidget()));
  closeBtn.addEventListener("click", closeWidget);

  document.querySelectorAll("[data-open-voice-ai]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      openWidget();
    });
  });

  micBtn.addEventListener("click", () => {
    if (!recognition) return;
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    if (isListening) {
      recognition.stop();
    } else {
      try {
        recognition.start();
      } catch {
        setStatus("Mic busy — try again", "idle");
      }
    }
  });

  muteBtn.addEventListener("click", () => {
    voiceEnabled = !voiceEnabled;
    muteBtn.textContent = voiceEnabled ? "Voice On" : "Voice Off";
    muteBtn.classList.toggle("muted", !voiceEnabled);
    if (!voiceEnabled && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      setStatus("Voice muted — text mode", "idle");
    }
  });

  textForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = textInput.value.trim();
    if (!val) return;
    textInput.value = "";
    sendMessage(val);
  });

  saveToggleBtn.addEventListener("click", () => {
    const shown = savePanel.classList.toggle("open");
    saveToggleBtn.textContent = shown ? "Hide Call Form" : "Save Call Summary";
  });

  saveForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    saveStatus.textContent = "Saving summary...";
    const transcriptText = history
      .map((m) => `${m.role === "assistant" ? "AI Assistant" : "Caller"}: ${m.text}`)
      .join("\n");

    const payload = {
      caller_name: saveForm.caller_name.value.trim(),
      business_name: saveForm.business_name.value.trim(),
      phone: saveForm.phone.value.trim(),
      email: saveForm.email.value.trim(),
      summary: "After-hours AI voice enquiry",
      transcript: transcriptText,
    };

    try {
      const resp = await fetch("/api/voice-receptionist/log/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
        },
        body: JSON.stringify(payload),
      });
      if (!resp.ok) throw new Error("Failed");
      const confirmationMsg =
        "Thank you for contacting AppointBridge. We have received your details and our team will contact you soon.";
      saveStatus.textContent = confirmationMsg;
      appendMessage("assistant", confirmationMsg);
      speak(confirmationMsg);
      saveForm.reset();
    } catch {
      saveStatus.textContent =
        "Could not save right now. Please email appointbridge.support@gmail.com.";
    }
  });
});
