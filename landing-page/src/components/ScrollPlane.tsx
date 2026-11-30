"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import Image from "next/image";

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

const PLANE_W = 200;
const PLANE_H = 85;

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
      { x: 0.55, y: h * 0.25, scale: 2.2, rotation: -25 },
      { x: 0.62, y: heroEnd - 80, scale: 1.2, rotation: -15 },
    ];

    GW_POSITIONS.forEach((pos, i) => {
      const prevPos = i > 0 ? GW_POSITIONS[i - 1] : { x: 0.62, y: -0.02 };
      const dx = pos.x - prevPos.x;
      const dy = pos.y - prevPos.y;
      const angle = Math.atan2(dy * routeAbsHeight, dx * w) * (180 / Math.PI);

      waypoints.push({
        x: pos.x,
        y: routeAbsTop + pos.y * routeAbsHeight,
        scale: 0.5,
        rotation: Math.max(-70, Math.min(70, angle)),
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

        const halfW = (PLANE_W * scale) / 2;
        const halfH = (PLANE_H * scale) / 2;

        const plane = planeRef.current;
        plane.style.transform = `translate(${screenX - halfW}px, ${screenY - halfH}px) scale(${scale}) rotate(${rotation}deg)`;
        plane.style.opacity = String(opacity);

        const routeStart = 2;
        const routeVisible = wpProgress > routeStart - 0.5;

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

      {/* Plane (fixed overlay) — real image */}
      <div
        ref={planeRef}
        className="fixed top-0 left-0 pointer-events-none"
        style={{
          zIndex: 35,
          willChange: "transform, opacity",
          width: PLANE_W,
          height: PLANE_H,
          filter: "drop-shadow(0 4px 24px rgba(0,0,0,0.3))",
        }}
      >
        <Image
          src="/images/plane-topdown.png"
          alt=""
          width={PLANE_W}
          height={PLANE_H}
          priority
          style={{ width: "100%", height: "100%", objectFit: "contain" }}
        />
      </div>
    </>
  );
}
