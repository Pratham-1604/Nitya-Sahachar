import { useEffect, useState } from "react";

// Small animated pieces used across the dashboard. Each one shows something real (a number, a journey),
// and all motion stops when the visitor's system asks for reduced motion (see styles.css).

const reduceMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

// A number that counts up from 0 when it first appears.
export function CountUp({ value, suffix = "", decimals = 0, duration = 900 }) {
  const [shown, setShown] = useState(reduceMotion() ? value : 0);
  useEffect(() => {
    if (value === null || value === undefined || reduceMotion()) return setShown(value);
    let frame;
    const start = performance.now();
    const tick = (now) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      setShown(value * eased);
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [value, duration]);
  if (value === null || value === undefined) return "–";
  return `${Number(shown).toFixed(decimals)}${suffix}`;
}

// The brand mark: three call waves pulsing out from a dot, like a phone ringing.
export function CallWaves({ size = 40 }) {
  return (
    <svg className="callwaves" viewBox="0 0 40 40" width={size} height={size} aria-hidden="true">
      <circle cx="10" cy="20" r="4.5" className="cw-dot" />
      <path className="cw cw1" d="M17 13a10 10 0 0 1 0 14" />
      <path className="cw cw2" d="M22 9a16 16 0 0 1 0 22" />
      <path className="cw cw3" d="M27 5a22 22 0 0 1 0 30" />
    </svg>
  );
}

const MILESTONES = [1, 7, 14, 30, 60, 90];

// The elder's journey with Sahachar, as a bar with milestones that fills up to today.
export function JourneyBar({ day }) {
  const pct = Math.min(100, (Math.min(day, 90) / 90) * 100);
  return (
    <div className="journey" role="img" aria-label={`Day ${day} of the first 90 days`}>
      <div className="journey-track">
        <div className="journey-fill" style={{ "--to": `${pct}%` }} />
        {MILESTONES.map((m) => (
          <span key={m} className={day >= m ? "journey-stop is-done" : "journey-stop"} style={{ left: `${(m / 90) * 100}%` }}>
            <i />
            <small>{m === 1 ? "Day 1" : m}</small>
          </span>
        ))}
        <span className="journey-now" style={{ "--to": `${pct}%` }}>
          Day {day}
        </span>
      </div>
    </div>
  );
}

// A ring that fills to show how far into the first 90 days someone is.
export function JourneyRing({ day, size = 54 }) {
  const r = 22;
  const c = 2 * Math.PI * r;
  const done = Math.min(day, 90) / 90;
  return (
    <svg className="ring" viewBox="0 0 54 54" width={size} height={size} role="img" aria-label={`Day ${day} of 90`}>
      <circle cx="27" cy="27" r={r} className="ring-track" />
      <circle cx="27" cy="27" r={r} className="ring-fill" style={{ "--c": c, "--to": c * (1 - done) }} strokeDasharray={c} />
      <text x="27" y="31" textAnchor="middle" className="ring-text">{day}</text>
    </svg>
  );
}

// Staggered entrance: wrap sections and pass their order, so they rise in one sequence.
export function Reveal({ i = 0, as: Tag = "div", className = "", children, ...rest }) {
  return (
    <Tag className={`reveal ${className}`} style={{ "--i": i }} {...rest}>
      {children}
    </Tag>
  );
}
