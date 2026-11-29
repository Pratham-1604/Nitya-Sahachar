import { useState } from "react";

// Two small hand-made SVG charts. Each shows ONE measure across the weeks, so no legend is needed:
// the title names it. Hovering a week shows its value.
const W = 320;
const H = 150;
const PAD = { top: 14, right: 10, bottom: 24, left: 34 };
const plotW = W - PAD.left - PAD.right;
const plotH = H - PAD.top - PAD.bottom;

function useHover() {
  const [i, setI] = useState(null);
  return [i, setI];
}

// Shared frame: gridlines, y labels, week labels, and an invisible hover band per week.
function Frame({ weeks, max, ticks, format, hover, setHover, children, label }) {
  const step = plotW / weeks.length;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={label} onMouseLeave={() => setHover(null)}>
      {ticks.map((t) => {
        const y = PAD.top + plotH - (t / max) * plotH;
        return (
          <g key={t} className="grid">
            <line x1={PAD.left} x2={W - PAD.right} y1={y} y2={y} />
            <text x={PAD.left - 6} y={y + 4} textAnchor="end">
              {format(t)}
            </text>
          </g>
        );
      })}
      {weeks.map((w, i) =>
        i % 4 === 0 || i === weeks.length - 1 ? (
          <text key={w.week} className="axis" x={PAD.left + step * (i + 0.5)} y={H - 6} textAnchor="middle">
            Wk {w.week}
          </text>
        ) : null,
      )}
      {children(step)}
      {weeks.map((w, i) => (
        <rect
          key={`hit-${w.week}`}
          x={PAD.left + step * i}
          y={PAD.top}
          width={step}
          height={plotH}
          fill="transparent"
          onMouseEnter={() => setHover(i)}
          onFocus={() => setHover(i)}
          tabIndex={0}
        />
      ))}
      {hover !== null && (
        <line className="crosshair" x1={PAD.left + step * (hover + 0.5)} x2={PAD.left + step * (hover + 0.5)} y1={PAD.top} y2={PAD.top + plotH} />
      )}
    </svg>
  );
}

function Readout({ weeks, hover, value, fallback }) {
  const w = hover !== null ? weeks[hover] : weeks[weeks.length - 1];
  return (
    <p className="chart-readout">
      {w ? (
        <>
          <strong>{value(w) ?? "no data"}</strong> in week {w.week}
          {hover === null && fallback ? ` ${fallback}` : ""}
        </>
      ) : (
        "No calls yet"
      )}
    </p>
  );
}

export function LineChart({ title, weeks, field, max, ticks, format }) {
  const [hover, setHover] = useHover();
  const points = weeks.map((w, i) => ({ i, v: w[field] })).filter((p) => p.v !== null && p.v !== undefined);
  return (
    <figure className="chart">
      <figcaption>{title}</figcaption>
      <Frame weeks={weeks} max={max} ticks={ticks} format={format} hover={hover} setHover={setHover} label={`${title}, week by week`}>
        {(step) => {
          const x = (i) => PAD.left + step * (i + 0.5);
          const y = (v) => PAD.top + plotH - (v / max) * plotH;
          const d = points.map((p, k) => `${k ? "L" : "M"}${x(p.i)},${y(p.v)}`).join(" ");
          const last = points[points.length - 1];
          const active = hover !== null ? points.find((p) => p.i === hover) : last;
          return (
            <>
              <path className="line" d={d} pathLength="1" />
              {active && <circle key={hover ?? "last"} className="dot" cx={x(active.i)} cy={y(active.v)} r={4.5} />}
            </>
          );
        }}
      </Frame>
      <Readout weeks={weeks} hover={hover} value={(w) => (w[field] === null ? null : format(w[field]))} fallback="(latest)" />
    </figure>
  );
}

export function BarChart({ title, weeks, field, format }) {
  const [hover, setHover] = useHover();
  const max = Math.max(4, ...weeks.map((w) => w[field] || 0));
  const ticks = [0, Math.ceil(max / 2), max];
  return (
    <figure className="chart">
      <figcaption>{title}</figcaption>
      <Frame weeks={weeks} max={max} ticks={ticks} format={(t) => t} hover={hover} setHover={setHover} label={`${title}, week by week`}>
        {(step) =>
          weeks.map((w, i) => {
            const v = w[field] || 0;
            const h = (v / max) * plotH;
            const bw = Math.max(4, step - 4);
            return v > 0 ? (
              <rect
                key={w.week}
                className={hover === i ? "bar is-hover" : "bar"}
                style={{ animationDelay: `${0.4 + i * 0.05}s` }}
                x={PAD.left + step * i + (step - bw) / 2}
                y={PAD.top + plotH - h}
                width={bw}
                height={h}
                rx={3}
              />
            ) : null;
          })
        }
      </Frame>
      <Readout weeks={weeks} hover={hover} value={(w) => format(w[field] || 0)} fallback="(latest)" />
    </figure>
  );
}
