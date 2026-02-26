import React from "react";

// horizontal bars scaled to the slowest step, same idea as mas/timeline.py but
// in the browser.
export default function Trace({ steps }) {
  if (!steps || steps.length === 0) return null;
  const slowest = Math.max(...steps.map((s) => s.ms), 1);
  const totalMs = steps.reduce((a, s) => a + s.ms, 0);
  return (
    <div className="trace">
      <h3>trace</h3>
      {steps.map((s, i) => (
        <div className="trace-row" key={i}>
          <span className="trace-name">{s.agent}</span>
          <span className="trace-bar-wrap">
            <span
              className="trace-bar"
              style={{ width: `${(s.ms / slowest) * 100}%` }}
            />
          </span>
          <span className="trace-meta">
            {s.ms.toFixed(0)}ms · {s.tokens_out}tok
          </span>
        </div>
      ))}
      <div className="trace-total">total {totalMs.toFixed(0)}ms</div>
    </div>
  );
}
