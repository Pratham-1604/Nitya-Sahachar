import { useState } from "react";
import { api } from "../api.js";
import VoiceInput from "./VoiceInput.jsx";

const RELATIONS = ["son", "daughter", "grandson", "granddaughter", "daughter-in-law", "son-in-law", "niece", "nephew",
  "relative", "neighbour", "friend", "care volunteer"];

const EMPTY = {
  full_name: "", relation: "", language: "hi",
  name_local: "", age: "", city: "", phone: "", medicine_name: "", condition: "", dose_per_day: "", tablets_left: "", neighbour_name: "",
};

// Step 2 of registration: who will Sahachar call? Speak about them, or type; check the form; save.
// Only name, relation and language are needed to start. The rest can wait until it's needed.
export default function AddElder({ onAdded, onCancel }) {
  const [form, setForm] = useState(EMPTY);
  const [more, setMore] = useState(false);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  function fillFrom(fields) {
    const next = { ...form };
    for (const [key, value] of Object.entries(fields)) {
      if (key in next && value !== null && value !== undefined) next[key] = String(value);
    }
    setForm(next);
    // Show the optional details if the description mentioned any of them.
    if (["age", "city", "phone", "medicine_name", "neighbour_name"].some((k) => fields[k])) setMore(true);
  }

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    // Send only what was filled in; numbers as numbers.
    const body = {};
    for (const [key, value] of Object.entries(form)) {
      if (value === "") continue;
      body[key] = ["age", "dose_per_day", "tablets_left"].includes(key) ? Number(value) : value;
    }
    try {
      const { id } = await api.addElder(body);
      onAdded(id);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <main className="add-elder">
      <form className="signup-card" onSubmit={submit}>
        <h1>Who will Sahachar call?</h1>
        <p className="login-lede">
          Tell us about them in your own words. Only their name, how you're related and their language are needed to start;
          we'll ask for the rest when it's needed.
        </p>

        <VoiceInput
          prompt="Speak about them"
          example="My mother Kaushalya Patil, 72, lives in Jalna, speaks Hindi, takes Telma 40 for BP once a day"
          onFields={fillFrom}
        />

        <fieldset>
          <legend>To start</legend>
          <div className="fields">
            <Field label="Their full name" value={form.full_name} onChange={set("full_name")} required />
            <label>
              You are their
              <select value={form.relation} onChange={set("relation")} required>
                <option value="" disabled>Choose…</option>
                {RELATIONS.map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </label>
            <label>
              Sahachar speaks
              <select value={form.language} onChange={set("language")}>
                <option value="hi">Hindi</option>
                <option value="mr">Marathi</option>
              </select>
            </label>
          </div>
        </fieldset>

        {more ? (
          <fieldset>
            <legend>More details (optional, add any time)</legend>
            <div className="fields">
              <Field label="Name in Hindi or Marathi" value={form.name_local} onChange={set("name_local")} placeholder="e.g. कौशल्या" />
              <Field label="Age" type="number" min={50} max={110} value={form.age} onChange={set("age")} />
              <Field label="Town or city" value={form.city} onChange={set("city")} />
              <Field label="Phone number" type="tel" value={form.phone} onChange={set("phone")} placeholder="+91" />
              <Field label="Daily medicine" value={form.medicine_name} onChange={set("medicine_name")} placeholder="e.g. Telma 40" />
              <Field label="It is for" value={form.condition} onChange={set("condition")} placeholder="e.g. BP" />
              <Field label="Tablets a day" type="number" min={1} max={4} value={form.dose_per_day} onChange={set("dose_per_day")} />
              <Field label="Tablets left at home" type="number" min={0} max={300} value={form.tablets_left} onChange={set("tablets_left")} />
              <Field label="A neighbour Sahachar can alert" value={form.neighbour_name} onChange={set("neighbour_name")} />
            </div>
          </fieldset>
        ) : (
          <button type="button" className="link more-link" onClick={() => setMore(true)}>
            Add more details now (optional)
          </button>
        )}

        {error && <p className="form-error">{error}</p>}
        <div className="signup-actions">
          <button className="button button-primary" disabled={busy}>
            {busy ? "Saving…" : "Start the morning calls"}
          </button>
          {onCancel && (
            <button type="button" className="link" onClick={onCancel}>
              Cancel
            </button>
          )}
        </div>
      </form>
    </main>
  );
}

function Field({ label, ...input }) {
  return (
    <label>
      {label}
      <input {...input} />
    </label>
  );
}
