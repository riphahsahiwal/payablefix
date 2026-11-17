"use client";

import { useRef, useState, type KeyboardEvent, type ReactNode } from "react";

/** Accessible tab set (WAI-ARIA tabs pattern): role=tablist/tab with
 *  aria-controls and a role=tabpanel, arrow-key navigation with
 *  automatic activation, Home/End. Shared by the evidence panel and
 *  the master-data page so both tab sets behave the same way for
 *  keyboard users. */
export function Tabs({
  tabs,
  label,
  children,
}: {
  tabs: { id: string; label: string }[];
  label: string;
  children: (activeId: string) => ReactNode;
}) {
  const [selected, setSelected] = useState(tabs[0]?.id ?? "");
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([]);
  // The tab list can change (evidence arrives with the exception);
  // fall back to the first tab rather than a stale selection.
  const active = tabs.some((t) => t.id === selected) ? selected : (tabs[0]?.id ?? "");

  function activate(index: number) {
    const tab = tabs[index];
    if (!tab) return;
    setSelected(tab.id);
    tabRefs.current[index]?.focus();
  }

  function onKeyDown(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    const last = tabs.length - 1;
    if (event.key === "ArrowRight") {
      event.preventDefault();
      activate(index === last ? 0 : index + 1);
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      activate(index === 0 ? last : index - 1);
    } else if (event.key === "Home") {
      event.preventDefault();
      activate(0);
    } else if (event.key === "End") {
      event.preventDefault();
      activate(last);
    }
  }

  return (
    <div>
      <div className="tabs" role="tablist" aria-label={label}>
        {tabs.map((tab, i) => (
          <button
            key={tab.id}
            ref={(el) => {
              tabRefs.current[i] = el;
            }}
            type="button"
            role="tab"
            id={`tab-${tab.id}`}
            aria-selected={active === tab.id}
            aria-controls={`panel-${tab.id}`}
            tabIndex={active === tab.id ? 0 : -1}
            onClick={() => setSelected(tab.id)}
            onKeyDown={(e) => onKeyDown(e, i)}
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div role="tabpanel" id={`panel-${active}`} aria-labelledby={`tab-${active}`}>
        {children(active)}
      </div>
    </div>
  );
}
