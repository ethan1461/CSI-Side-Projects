"use client";

import { useState, useEffect } from "react";

export function PlaneIntroAnimation({ onComplete }: { onComplete: () => void }) {
  const [phase, setPhase] = useState<"reveal" | "fade" | "done">("reveal");

  useEffect(() => {
    const fadeTimer = setTimeout(() => setPhase("fade"), 1800);
    const doneTimer = setTimeout(() => {
      setPhase("done");
      onComplete();
    }, 2400);

    return () => {
      clearTimeout(fadeTimer);
      clearTimeout(doneTimer);
    };
  }, [onComplete]);

  if (phase === "done") return null;

  return (
    <div
      className={`fixed inset-0 z-[100] bg-[#071A2E] flex items-center justify-center transition-opacity duration-500 ${
        phase === "fade" ? "opacity-0" : "opacity-100"
      }`}
    >
      <div className="flex flex-col items-center gap-6">
        <img
          src="/logos/csi-horizontal-white.svg"
          alt="Cargo Sales International"
          className="h-10 sm:h-12 w-auto animate-reveal"
        />
        <div className="h-px w-24 bg-[#0088B3] animate-line delay-3" />
      </div>
    </div>
  );
}
