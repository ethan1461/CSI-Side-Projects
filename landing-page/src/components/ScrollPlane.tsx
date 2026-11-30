"use client";

import { useEffect, useRef, useState, useCallback } from "react";

const GATEWAYS = [
  { code: "JFK" },
  { code: "BOS" },
  { code: "IAD" },
  { code: "MIA" },
  { code: "IAH" },
  { code: "DFW" },
  { code: "LAX" },
  { code: "SFO" },
];

function PlaneIcon() {
  return (
    <svg
      width="140"
      height="140"
      viewBox="0 0 140 140"
      fill="none"
      style={{ filter: "drop-shadow(0 2px 20px rgba(0,0,0,0.35))" }}
    >
      {/* Top-down commercial aircraft — nose points right (+x) */}
      <g transform="translate(70 70) rotate(-20) translate(-70 -70)">
        {/* Fuselage */}
        <path
          d="M 20 70 Q 20 62, 40 60 L 110 64 Q 125 67, 125 70 Q 125 73, 110 76 L 40 80 Q 20 78, 20 70Z"
          fill="#D0DAE2"
        />
        {/* Fuselage highlight (top half shine) */}
        <path
          d="M 25 70 Q 25 64, 42 62 L 108 65.5 Q 122 68, 122 70 L 42 72 Q 25 71, 25 70Z"
          fill="#E2EAF0"
          opacity="0.7"
        />
        {/* Nose cone */}
        <path
          d="M 110 64 Q 132 67, 135 70 Q 132 73, 110 76 L 110 64Z"
          fill="#B8C8D4"
        />
        {/* Cockpit windows */}
        <path
          d="M 118 68 Q 124 69, 126 70 Q 124 71, 118 72Z"
          fill="#3A6E8A"
          opacity="0.6"
        />

        {/* Main wings */}
        <path
          d="M 55 68 L 38 32 Q 39 30, 42 30 L 52 31 L 72 66"
          fill="#B0C0CC"
        />
        <path
          d="M 55 72 L 38 108 Q 39 110, 42 110 L 52 109 L 72 74"
          fill="#A0B4C2"
        />
        {/* Wing surface detail */}
        <line x1="45" y1="38" x2="65" y2="67" stroke="#98B0BE" strokeWidth="0.5" />
        <line x1="45" y1="102" x2="65" y2="73" stroke="#90A8B8" strokeWidth="0.5" />

        {/* Engine nacelles */}
        <ellipse cx="52" cy="48" rx="6" ry="3" fill="#8A9EAE" />
        <ellipse cx="52" cy="48" rx="4" ry="2" fill="#A0B4C2" />
        <ellipse cx="52" cy="92" rx="6" ry="3" fill="#8A9EAE" />
        <ellipse cx="52" cy="92" rx="4" ry="2" fill="#A0B4C2" />

        {/* Vertical stabilizer (tail fin) — CSI Wing Teal */}
        <path
          d="M 22 68 L 12 42 Q 13 39, 16 39 L 22 40 L 28 66"
          fill="#0088B3"
        />
        {/* CSI swoosh mark on tail */}
        <path
          d="M 14 48 Q 18 44, 22 46 Q 25 48, 22 52 Q 18 54, 14 48Z"
          fill="#8FD3E8"
          opacity="0.85"
        />

        {/* Horizontal stabilizers */}
        <path
          d="M 24 68 L 14 54 Q 15 52, 18 53 L 30 66"
          fill="#96ACB8"
        />
        <path
          d="M 24 72 L 14 86 Q 15 88, 18 87 L 30 74"
          fill="#8EA4B2"
        />

        {/* Cabin windows */}
        {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => (
          <circle
            key={i}
            cx={40 + i * 6.5}
            cy={70 - 3.5 + (i < 6 ? -i * 0.3 : -(11 - i) * 0.3)}
            r="0.7"
            fill="#5A8AA0"
            opacity="0.5"
          />
        ))}
        {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => (
          <circle
            key={`b${i}`}
            cx={40 + i * 6.5}
            cy={70 + 3.5 - (i < 6 ? -i * 0.3 : -(11 - i) * 0.3)}
            r="0.7"
            fill="#5A8AA0"
            opacity="0.4"
          />
        ))}
      </g>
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
  const codesRef = useRef<(HTMLDivElement | null)[]>([]);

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
      { x: 0.58, y: h * 0.28, scale: 2.4, rotation: -20 },
      { x: 0.65, y: heroEnd - 80, scale: 1.4, rotation: -12 },
    ];

    GW_POSITIONS.forEach((pos, i) => {
      const prevPos = i > 0 ? GW_POSITIONS[i - 1] : { x: 0.65, y: -0.02 };
      const dx = pos.x - prevPos.x;
      const dy = pos.y - prevPos.y;
      const angle = Math.atan2(dy * routeAbsHeight, dx * w) * (180 / Math.PI);

      waypoints.push({
        x: pos.x,
        y: routeAbsTop + pos.y * routeAbsHeight,
        scale: 0.65,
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
        plane.style.transform = `translate(${screenX - 70 * scale}px, ${screenY - 70 * scale}px) scale(${scale}) rotate(${rotation}deg)`;
        plane.style.opacity = String(opacity);

        const routeStart = 2;
        const routeVisible = wpProgress > routeStart - 0.5;

        // Lines and codes stay muted — just fade in/out
        linesRef.current.forEach((line) => {
          if (!line) return;
          line.style.opacity = routeVisible ? "1" : "0";
        });

        codesRef.current.forEach((el) => {
          if (!el) return;
          el.style.opacity = routeVisible ? "1" : "0";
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
      {/* Muted route overlay */}
      <div
        ref={routeRef}
        className="absolute left-0 right-0 pointer-events-none"
        style={{
          top: "100svh",
          height: "3200px",
          zIndex: 2,
        }}
      >
        {/* Thin muted connection lines */}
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
                stroke="rgba(143,211,232,0.08)"
                strokeWidth="1"
                style={{ transition: "opacity 0.8s" }}
              />
            );
          })}
        </svg>

        {/* Muted airport codes — no dots, just ghost text */}
        {GATEWAYS.map((gw, i) => {
          const pos = GW_POSITIONS[i];
          return (
            <div
              key={gw.code}
              ref={(el) => {
                codesRef.current[i] = el;
              }}
              className="absolute font-mono font-medium"
              style={{
                left: `${pos.x * 100}%`,
                top: `${pos.y * 100}%`,
                transform: "translate(-50%, -50%)",
                fontSize: "0.7rem",
                letterSpacing: "0.12em",
                color: "rgba(143,211,232,0.12)",
                opacity: 0,
                transition: "opacity 0.8s",
              }}
            >
              {gw.code}
            </div>
          );
        })}
      </div>

      {/* Plane (fixed overlay) */}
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
