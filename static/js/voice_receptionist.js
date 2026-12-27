/* AppointBridge — After-Hours AI Voice Receptionist ("Clara")
   Uses native Web Speech API (SpeechRecognition + SpeechSynthesis)
   with full text fallback and Django backend persistence. */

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
    "Hello, thank you for calling AppointBridge after-hours support! I am Clara, your AI voice receptionist. You can tap the microphone to speak with me, or type below. How can I help your salon or spa today?";

  const history = [];
  let isOpen = false;
  let isListening = false;
  let voiceEnabled = true;
  let greeted = false;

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

  const pickVoice = () => {
    if (!("speechSynthesis" in window)) return null;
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
      if (found) return found;
    }
    return voices.find((v) => v.lang.startsWith("en-US")) || voices.find((v) => v.lang.startsWith("en")) || null;
  };

  const speak = (text) => {
    if (!voiceEnabled || !("speechSynthesis" in window)) {
      setStatus("Ready — tap mic or type", "idle");
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const voice = pickVoice();
    if (voice) utter.voice = voice;
    utter.rate = 0.98;
    utter.pitch = 1.02;
    utter.onstart = () => setStatus("Clara is speaking...", "speaking");
    utter.onend = () => setStatus("Ready — tap mic or type", "idle");
    utter.onerror = () => setStatus("Ready — tap mic or type", "idle");
    window.speechSynthesis.speak(utter);
  };

  const sendMessage = async (text) => {
    const clean = text.trim();
    if (!clean) return;
    appendMessage("user", clean);
    setStatus("Clara is thinking...", "thinking");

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
      const reply = data.reply || "I noted your message for our team. Please leave your details below so we can follow up.";
      appendMessage("assistant", reply);
      speak(reply);
    } catch {
      const fallback =
        "I'm having trouble reaching our server right now. Please leave your details using Save Call Summary below, or email appointbridge.support@gmail.com.";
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
      .map((m) => `${m.role === "assistant" ? "Clara (AI)" : "Caller"}: ${m.text}`)
      .join("\n");

    const payload = {
      caller_name: saveForm.caller_name.value.trim(),
      business_name: saveForm.business_name.value.trim(),
      phone: saveForm.phone.value.trim(),
      email: saveForm.email.value.trim(),
      summary: "After-hours AI voice receptionist enquiry",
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
      saveStatus.textContent = "Saved! Our team will follow up tomorrow morning.";
      saveForm.reset();
    } catch {
      saveStatus.textContent = "Could not save right now. Please email appointbridge.support@gmail.com.";
    }
  });
});
