import { useRef, useState } from "react";
import { api } from "../api.js";

// "Speak or type": press the mic, describe the person in your own words (Hindi, Marathi or English),
// press it again to stop. What was heard is shown, and the fields found in it are passed to `onFields`.
export default function VoiceInput({ onFields, prompt, example }) {
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [heard, setHeard] = useState("");
  const [typed, setTyped] = useState("");
  const [error, setError] = useState(null);
  const recorder = useRef(null);

  async function startRecording() {
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
      const chunks = [];
      const rec = new MediaRecorder(stream);
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        send({ audio: new Blob(chunks, { type: rec.mimeType || "audio/webm" }) });
      };
      rec.start();
      recorder.current = rec;
      setRecording(true);
    } catch {
      setError("The microphone isn't available here. You can type instead.");
    }
  }

  function stopRecording() {
    recorder.current?.stop();
    setRecording(false);
  }

  async function send(input) {
    setBusy(true);
    try {
      const result = await api.describe(input);
      setHeard(result.transcript);
      onFields(result.fields);
      if (input.audio && !result.transcript) {
        // Nothing heard. Usually another app has the microphone: on Android, a screen recorder that records the mic
        // leaves the browser only silence.
        setError("Didn't hear anything. If another app (like a screen recorder) is using the microphone, turn its mic off and try again, or type it below.");
      } else if (result.source === "none" && result.transcript) {
        setError("Got what you said, but couldn't fill the form automatically. Please fill it in below.");
      }
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  }

  return (
    <div className="voice">
      <p className="voice-prompt">{prompt}</p>
      <div className="voice-row">
        <button
          type="button"
          className={recording ? "mic is-recording" : "mic"}
          onClick={recording ? stopRecording : startRecording}
          disabled={busy}
          aria-label={recording ? "Stop recording" : "Start speaking"}
        >
          <MicIcon />
        </button>
        <div className="voice-status">
          {recording ? (
            <strong>Listening… press again when you're done</strong>
          ) : busy ? (
            <strong>Understanding…</strong>
          ) : (
            <span>Press to speak, in Hindi, Marathi or English</span>
          )}
          <small>For example: “{example}”</small>
        </div>
      </div>

      <div className="voice-type">
        <input
          value={typed}
          onChange={(e) => setTyped(e.target.value)}
          placeholder="Or type it in one sentence"
          aria-label="Describe in one sentence"
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              if (typed.trim()) send({ text: typed.trim() });
            }
          }}
        />
        <button type="button" className="button" disabled={busy || !typed.trim()} onClick={() => send({ text: typed.trim() })}>
          Fill the form
        </button>
      </div>

      {heard && (
        <p className="voice-heard">
          Heard: <q>{heard}</q>
        </p>
      )}
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}

function MicIcon() {
  return (
    <svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">
      <path fill="currentColor" d="M12 15a3 3 0 0 0 3-3V6a3 3 0 1 0-6 0v6a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-2.08A7 7 0 0 0 19 12h-2Z" />
    </svg>
  );
}
