"use client";

import { useEffect, useRef, useState, useCallback } from "react";

const GATEWAYS = [
  { code: "JFK", label: "New York" },
  { code: "BOS", label: "Boston" },
  { code: "IAD", label: "Washington" },
  { code: "MIA", label: "Miami" },
  { code: "IAH", label: "Houston" },
  { code: "DFW", label: "Dallas" },
  { code: "LAX", label: "Los Angeles" },
  { code: "SFO", label: "San Francisco" },
];

function PlaneIcon() {
  return (
    <svg
      width="80"
      height="80"
      viewBox="0 0 80 80"
      fill="none"
      style={{ filter: "drop-shadow(0 4px 16px rgba(0,0,0,0.5))" }}
    >
      <ellipse cx="40" cy="40" rx="32" ry="6" fill="#C8D6E0" transform="rotate(-15 40 40)" />
      <ellipse cx="38" cy="38.5" rx="28" ry="3" fill="#DDE6ED" transform="rotate(-15 40 40)" />
      <ellipse cx="68" cy="32.5" rx="6" ry="3.5" fill="#B0C0CC" transform="rotate(-15 68 32.5)" />
      <path d="M 32 36 L 20 18 L 24 17 L 46 34" fill="#A0B4C4" />
      <path d="M 32 44 L 20 62 L 24 63 L 46 46" fill="#8EA8BA" />
      <line x1="26" y1="20" x2="42" y2="35" stroke="#8EA8BA" strokeWidth="0.5" />
      <line x1="26" y1="60" x2="42" y2="45" stroke="#7A96AA" strokeWidth="0.5" />
      <path d="M 14 38 L 8 24 L 12 23 L 18 36" fill="#0088B3" />
      <path d="M 10 28 Q 12 26, 15 27 Q 17 28, 14 30 Q 11 31, 10 28Z" fill="#8FD3E8" opacity="0.8" />
      <path d="M 12 40 L 6 34 L 8 33 L 16 38" fill="#90A8B8" />
      <path d="M 12 40 L 6 46 L 8 47 L 16 42" fill="#85A0B2" />
      <ellipse cx="30" cy="31" rx="4" ry="2" fill="#8A9EAE" transform="rotate(-15 30 31)" />
      <ellipse cx="30" cy="49" rx="4" ry="2" fill="#8A9EAE" transform="rotate(-15 30 49)" />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
        <circle
          key={i}
          cx={28 + i * 5}
          cy={40 - i * 1.3}
          r="0.8"
          fill="#6090B0"
          opacity="0.6"
        />
      ))}
      <path d="M 64 33 L 66 32 L 68 32.5 L 66 33.5Z" fill="#4080A0" opacity="0.7" />
    </svg>
  );
}

interface Waypoint {
  x: number;
  y: number;
  scale: number;
  rotation: number;
}

const GW_POSITIONS = [
  { x: 0.82, y: 0.05 },
  { x: 0.88, y: 0.14 },
  { x: 0.74, y: 0.22 },
  { x: 0.68, y: 0.35 },
  { x: 0.48, y: 0.48 },
  { x: 0.40, y: 0.60 },
  { x: 0.20, y: 0.74 },
  { x: 0.14, y: 0.86 },
];

export function ScrollPlane() {
  const planeRef = useRef<HTMLDivElement>(null);
  const routeRef = useRef<HTMLDivElement>(null);
  const [isMobile, setIsMobile] = useState(true);
  const waypointsRef = useRef<Waypoint[]>([]);
  const linesRef = useRef<(SVGLineElement | null)[]>([]);
  const dotsRef = useRef<(HTMLDivElement | null)[]>([]);

  const measure = useCallback(() => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    setIsMobile(w < 768);
    if (w < 768) return;

    const heroEnd = h;
    const routeOverlay = routeRef.current;
    const routeRect = routeOverlay?.getBoundingClientRect();
    const routeAbsTop = routeRect
      ? routeRect.top + window.scrollY
      : heroEnd;
    const routeAbsHeight = routeRect ? routeRect.height : 2800;

    const waypoints: Waypoint[] = [
      { x: 0.62, y: h * 0.32, scale: 2.8, rotation: -15 },
      { x: 0.68, y: heroEnd - 80, scale: 1.6, rotation: -10 },
    ];

    GW_POSITIONS.forEach((pos, i) => {
      const prevPos = i > 0 ? GW_POSITIONS[i - 1] : { x: 0.68, y: -0.02 };
      const dx = pos.x - prevPos.x;
      const dy = pos.y - prevPos.y;
      const angle = Math.atan2(dy * routeAbsHeight, dx * w) * (180 / Math.PI);

      waypoints.push({
        x: pos.x,
        y: routeAbsTop + pos.y * routeAbsHeight,
        scale: 0.75,
        rotation: Math.max(-60, Math.min(60, angle)),
      });
    });

    waypointsRef.current = waypoints;
  }, []);

  useEffect(() => {
    measure();
    const timer = setTimeout(measure, 500);
    window.addEventListener("resize", measure);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("resize", measure);
    };
  }, [measure]);

  useEffect(() => {
    if (isMobile) return;

    let ticking = false;

    const onScroll = () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(() => {
        ticking = false;
        const sy = window.scrollY;
        const waypoints = waypointsRef.current;
        if (!waypoints.length || !planeRef.current) return;

        const totalScrollable =
          document.documentElement.scrollHeight - window.innerHeight;
        const scrollProgress = Math.min(1, sy / totalScrollable);
        const wpProgress = scrollProgress * (waypoints.length - 1);
        const wpIdx = Math.min(
          Math.floor(wpProgress),
          waypoints.length - 2
        );
        const wpFrac = wpProgress - wpIdx;
        const eased = wpFrac * wpFrac * (3 - 2 * wpFrac);

        const from = waypoints[wpIdx];
        const to = waypoints[wpIdx + 1];
        const x = from.x + (to.x - from.x) * eased;
        const y = from.y + (to.y - from.y) * eased;
        const scale = from.scale + (to.scale - from.scale) * eased;
        const rotation =
          from.rotation + (to.rotation - from.rotation) * eased;

        const screenY = y - sy;
        const screenX = x * window.innerWidth;

        let opacity = 1;
        if (scrollProgress > 0.9) {
          opacity = Math.max(0, 1 - (scrollProgress - 0.9) / 0.1);
        }

        const plane = planeRef.current;
        plane.style.transform = `translate(${screenX - 40 * scale}px, ${screenY - 40 * scale}px) scale(${scale}) rotate(${rotation}deg)`;
        plane.style.opacity = String(opacity);

        const routeStart = 2;
        const currentRouteWp = Math.max(
          0,
          Math.floor(wpProgress) - routeStart + 1
        );
        const routeVisible = wpProgress > routeStart - 0.5;

        dotsRef.current.forEach((dot, i) => {
          if (!dot) return;
          const isActive = i < currentRouteWp;
          const isCurrent = i === currentRouteWp - 1;
          dot.style.opacity = routeVisible ? "1" : "0";

          const gwDot = dot.querySelector<HTMLElement>(".gw-dot");
          const gwCode = dot.querySelector<HTMLElement>(".gw-code");
          const gwLabel = dot.querySelector<HTMLElement>(".gw-label");

          if (gwDot) {
            gwDot.style.background = isActive
              ? "#E3B341"
              : "rgba(0,136,179,0.3)";
            gwDot.style.boxShadow = isCurrent
              ? "0 0 20px rgba(227,179,65,0.6)"
              : "none";
            gwDot.style.width = isCurrent ? "14px" : "10px";
            gwDot.style.height = isCurrent ? "14px" : "10px";
          }
          if (gwCode) {
            gwCode.style.color = isActive ? "#E3B341" : "rgba(0,136,179,0.5)";
          }
          if (gwLabel) {
            gwLabel.style.opacity = isActive ? "1" : "0";
          }
        });

        linesRef.current.forEach((line, i) => {
          if (!line) return;
          const isActive = i < currentRouteWp - 1;
          line.style.opacity = routeVisible
            ? isActive
              ? "0.7"
              : "0.12"
            : "0";
          line.style.stroke = isActive
            ? "#0088B3"
            : "rgba(0,136,179,0.2)";
          line.style.strokeWidth = isActive ? "2" : "1";
        });
      });
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener("scroll", onScroll);
  }, [isMobile]);

  if (isMobile) return null;

  return (
    <>
      <div
        ref={routeRef}
        className="absolute left-0 right-0 pointer-events-none"
        style={{
          top: "100svh",
          height: "3200px",
          zIndex: 15,
        }}
      >
        <svg
          className="absolute inset-0 w-full h-full"
          style={{ overflow: "visible" }}
        >
          {GW_POSITIONS.slice(0, -1).map((from, i) => {
            const to = GW_POSITIONS[i + 1];
            return (
              <line
                key={i}
                ref={(el) => {
                  linesRef.current[i] = el;
                }}
                x1={`${from.x * 100}%`}
                y1={`${from.y * 100}%`}
                x2={`${to.x * 100}%`}
                y2={`${to.y * 100}%`}
                stroke="rgba(0,136,179,0.12)"
                strokeWidth="1"
                strokeDasharray="6 6"
                style={{
                  transition: "opacity 0.5s, stroke 0.5s, stroke-width 0.3s",
                }}
              />
            );
          })}
        </svg>

        {GATEWAYS.map((gw, i) => {
          const pos = GW_POSITIONS[i];
          return (
            <div
              key={gw.code}
              ref={(el) => {
                dotsRef.current[i] = el;
              }}
              className="absolute flex flex-col items-center"
              style={{
                left: `${pos.x * 100}%`,
                top: `${pos.y * 100}%`,
                transform: "translate(-50%, -50%)",
                opacity: 0,
                transition: "opacity 0.6s",
              }}
            >
              <div
                className="gw-dot rounded-full"
                style={{
                  width: "10px",
                  height: "10px",
                  background: "rgba(0,136,179,0.3)",
                  transition:
                    "background 0.5s, box-shadow 0.5s, width 0.3s, height 0.3s",
                }}
              />
              <span
                className="gw-code font-mono mt-1.5 font-bold"
                style={{
                  fontSize: "0.8rem",
                  letterSpacing: "0.1em",
                  color: "rgba(0,136,179,0.5)",
                  transition: "color 0.5s",
                  textShadow:
                    "0 0 8px rgba(7,26,46,0.9), 0 0 16px rgba(7,26,46,0.6)",
                }}
              >
                {gw.code}
              </span>
              <span
                className="gw-label"
                style={{
                  fontSize: "0.65rem",
                  color: "rgba(143,211,232,0.6)",
                  opacity: 0,
                  transition: "opacity 0.5s",
                  marginTop: "1px",
                  textShadow: "0 0 8px rgba(7,26,46,0.9)",
                }}
              >
                {gw.label}
              </span>
            </div>
          );
        })}
      </div>

      <div
        ref={planeRef}
        className="fixed top-0 left-0 pointer-events-none"
        style={{ zIndex: 35, willChange: "transform, opacity" }}
      >
        <PlaneIcon />
      </div>
    </>
  );
}
