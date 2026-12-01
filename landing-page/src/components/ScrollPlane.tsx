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

const PLANE_W = 220;
const PLANE_H = 75;

interface Waypoint {
  x: number;
  y: number;
  scale: number;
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

/* ── Entrance (landing) animation ────────────────────────── */
const ENTRANCE_DELAY = 400;
const ENTRANCE_DURATION = 2000;

interface PathPoint { x: number; y: number; scale: number }

const ENTRANCE_PATH: PathPoint[] = [
  { x: 1.25, y: -0.15, scale: 0.4 },
  { x: 0.95, y: 0.08,  scale: 0.7 },
  { x: 0.78, y: 0.25,  scale: 1.0 },
  { x: 0.68, y: 0.40,  scale: 1.3 },
];

function easeOutCubic(t: number): number {
  return 1 - Math.pow(1 - t, 3);
}

/* ── Catmull-Rom spline math ─────────────────────────────── */

function catmullRom(
  p0: number, p1: number, p2: number, p3: number, t: number
): number {
  return 0.5 * (
    2 * p1 +
    (-p0 + p2) * t +
    (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
    (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t
  );
}

function interpolateSpline(waypoints: Waypoint[], progress: number) {
  const n = waypoints.length;
  const idx = Math.min(Math.floor(progress), n - 2);
  const t = progress - idx;
  const i0 = Math.max(0, idx - 1);
  const i1 = idx;
  const i2 = Math.min(n - 1, idx + 1);
  const i3 = Math.min(n - 1, idx + 2);
  return {
    x: catmullRom(waypoints[i0].x, waypoints[i1].x, waypoints[i2].x, waypoints[i3].x, t),
    y: catmullRom(waypoints[i0].y, waypoints[i1].y, waypoints[i2].y, waypoints[i3].y, t),
    scale: catmullRom(waypoints[i0].scale, waypoints[i1].scale, waypoints[i2].scale, waypoints[i3].scale, t),
  };
}

function interpolatePath(path: PathPoint[], progress: number): PathPoint {
  const n = path.length;
  const p = Math.max(0, Math.min(progress, n - 1));
  const idx = Math.min(Math.floor(p), n - 2);
  const t = p - idx;
  const i0 = Math.max(0, idx - 1);
  const i1 = idx;
  const i2 = Math.min(n - 1, idx + 1);
  const i3 = Math.min(n - 1, idx + 2);
  return {
    x: catmullRom(path[i0].x, path[i1].x, path[i2].x, path[i3].x, t),
    y: catmullRom(path[i0].y, path[i1].y, path[i2].y, path[i3].y, t),
    scale: catmullRom(path[i0].scale, path[i1].scale, path[i2].scale, path[i3].scale, t),
  };
}

function splineDx(waypoints: Waypoint[], progress: number): number {
  const epsilon = 0.05;
  const n = waypoints.length - 1;
  const a = Math.max(0, progress - epsilon);
  const b = Math.min(n, progress + epsilon);
  return interpolateSpline(waypoints, b).x - interpolateSpline(waypoints, a).x;
}

function scrollToProgress(
  waypoints: Waypoint[], scrollY: number, viewportH: number
): number {
  const viewCenter = scrollY + viewportH * 0.4;
  for (let i = 0; i < waypoints.length - 1; i++) {
    const y1 = waypoints[i].y;
    const y2 = waypoints[i + 1].y;
    if (viewCenter <= y2 || i === waypoints.length - 2) {
      const t = y2 === y1 ? 0 : Math.max(0, Math.min(1, (viewCenter - y1) / (y2 - y1)));
      return i + t;
    }
  }
  return waypoints.length - 1;
}

type PlaneAngle = "hero" | "left" | "right";

export function ScrollPlane() {
  const planeRef = useRef<HTMLDivElement>(null);
  const heroImgRef = useRef<HTMLImageElement>(null);
  const leftImgRef = useRef<HTMLImageElement>(null);
  const rightImgRef = useRef<HTMLImageElement>(null);
  const routeRef = useRef<HTMLDivElement>(null);
  const [isMobile, setIsMobile] = useState(true);
  const waypointsRef = useRef<Waypoint[]>([]);
  const linesRef = useRef<(SVGLineElement | null)[]>([]);
  const codesRef = useRef<(HTMLDivElement | null)[]>([]);
  const smoothProgressRef = useRef(0);
  const rafRef = useRef<number>(0);

  const startTimeRef = useRef(0);
  const hasLandedRef = useRef(false);

  const measure = useCallback(() => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    setIsMobile(w < 768);
    if (w < 768) return;

    const heroEnd = h;
    const routeOverlay = routeRef.current;
    const routeRect = routeOverlay?.getBoundingClientRect();
    const routeAbsTop = routeRect ? routeRect.top + window.scrollY : heroEnd;
    const routeAbsHeight = routeRect ? routeRect.height : 2800;

    const waypoints: Waypoint[] = [
      { x: 0.68, y: h * 0.40, scale: 1.3 },
      { x: 0.74, y: h * 0.72, scale: 0.8 },
      { x: 0.80, y: heroEnd - 20, scale: 0.5 },
    ];

    GW_POSITIONS.forEach((pos) => {
      waypoints.push({
        x: pos.x,
        y: routeAbsTop + pos.y * routeAbsHeight,
        scale: 0.5,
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

    startTimeRef.current = performance.now();
    if (window.scrollY > 100) hasLandedRef.current = true;

    const LERP = 0.14;
    const HERO_END = 2.5;

    const tick = () => {
      rafRef.current = requestAnimationFrame(tick);

      const now = performance.now();
      const sy = window.scrollY;
      const waypoints = waypointsRef.current;
      if (!waypoints.length || !planeRef.current) return;

      const vw = window.innerWidth;
      const vh = window.innerHeight;

      /* ── Entrance (landing) phase ──────────────────────── */
      if (!hasLandedRef.current) {
        const elapsed = now - startTimeRef.current - ENTRANCE_DELAY;

        if (elapsed < 0) {
          planeRef.current.style.opacity = "0";
          return;
        }

        const rawT = Math.min(1, elapsed / ENTRANCE_DURATION);
        const eased = easeOutCubic(rawT);

        if (sy > 100) {
          hasLandedRef.current = true;
          smoothProgressRef.current = scrollToProgress(waypoints, sy, vh);
        } else {
          const pathProgress = eased * (ENTRANCE_PATH.length - 1);
          const pos = interpolatePath(ENTRANCE_PATH, pathProgress);

          const screenX = pos.x * vw;
          const screenY = pos.y * vh;
          const rotation = 5 * (1 - eased);

          const halfW = (PLANE_W * pos.scale) / 2;
          const halfH = (PLANE_H * pos.scale) / 2;

          planeRef.current.style.transform =
            `translate(${screenX - halfW}px, ${screenY - halfH}px) scale(${pos.scale}) rotate(${rotation}deg)`;
          planeRef.current.style.opacity = String(Math.min(1, eased * 3));

          if (heroImgRef.current) heroImgRef.current.style.opacity = "1";
          if (leftImgRef.current) leftImgRef.current.style.opacity = "0";
          if (rightImgRef.current) rightImgRef.current.style.opacity = "0";

          linesRef.current.forEach((l) => { if (l) l.style.opacity = "0"; });
          codesRef.current.forEach((e) => { if (e) e.style.opacity = "0"; });

          if (rawT >= 1) {
            hasLandedRef.current = true;
            smoothProgressRef.current = 0;
          }
          return;
        }
      }

      /* ── Scroll-driven phase ───────────────────────────── */
      const targetProgress = scrollToProgress(waypoints, sy, vh);
      smoothProgressRef.current +=
        (targetProgress - smoothProgressRef.current) * LERP;

      const sp = Math.max(0, Math.min(smoothProgressRef.current, waypoints.length - 1));
      const cur = interpolateSpline(waypoints, sp);

      const screenY = cur.y - sy;
      const screenX = cur.x * vw;

      const totalScrollable =
        document.documentElement.scrollHeight - vh;
      const scrollFraction = totalScrollable > 0 ? sy / totalScrollable : 0;

      let opacity = 1;
      if (scrollFraction > 0.92) {
        opacity = Math.max(0, 1 - (scrollFraction - 0.92) / 0.08);
      }

      const halfW = (PLANE_W * cur.scale) / 2;
      const halfH = (PLANE_H * cur.scale) / 2;

      const dx = splineDx(waypoints, sp);
      let targetAngle: PlaneAngle;
      if (sp < HERO_END) {
        targetAngle = "hero";
      } else {
        targetAngle = dx > 0 ? "right" : "left";
      }

      const heroFade = sp < HERO_END - 0.5
        ? 1
        : sp < HERO_END + 0.5
          ? 1 - (sp - (HERO_END - 0.5))
          : 0;
      const sideOpacity = 1 - heroFade;

      if (heroImgRef.current) {
        heroImgRef.current.style.opacity = String(heroFade * opacity);
      }
      if (leftImgRef.current) {
        leftImgRef.current.style.opacity =
          targetAngle === "left" || sp < HERO_END
            ? String(sideOpacity * opacity)
            : "0";
      }
      if (rightImgRef.current) {
        rightImgRef.current.style.opacity =
          targetAngle === "right" && sp >= HERO_END
            ? String(sideOpacity * opacity)
            : "0";
      }

      const dy = sp > 0.1
        ? interpolateSpline(waypoints, Math.min(sp + 0.05, waypoints.length - 1)).y - cur.y
        : 0;
      const tilt = sp < HERO_END ? 0 : Math.max(-8, Math.min(8, dy / 50));

      planeRef.current.style.transform =
        `translate(${screenX - halfW}px, ${screenY - halfH}px) scale(${cur.scale}) rotate(${tilt}deg)`;
      planeRef.current.style.opacity = String(opacity);

      const routeStart = 3;
      const routeVisible = sp > routeStart - 0.5;

      linesRef.current.forEach((line) => {
        if (!line) return;
        line.style.opacity = routeVisible ? "1" : "0";
      });
      codesRef.current.forEach((el) => {
        if (!el) return;
        el.style.opacity = routeVisible ? "1" : "0";
      });
    };

    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current);
  }, [isMobile]);

  if (isMobile) return null;

  const imgStyle: React.CSSProperties = {
    position: "absolute",
    top: 0,
    left: 0,
    width: "100%",
    height: "100%",
    objectFit: "contain",
    transition: "opacity 0.4s ease",
  };

  return (
    <>
      {/* Muted route overlay — behind content (z-2) */}
      <div
        ref={routeRef}
        className="absolute left-0 right-0 pointer-events-none"
        style={{ top: "100svh", height: "3200px", zIndex: 2 }}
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
                ref={(el) => { linesRef.current[i] = el; }}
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
              ref={(el) => { codesRef.current[i] = el; }}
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

      {/* Plane — z-5: visible in hero, behind content sections (z-10) */}
      <div
        ref={planeRef}
        className="fixed top-0 left-0 pointer-events-none"
        style={{
          zIndex: 5,
          willChange: "transform",
          width: PLANE_W,
          height: PLANE_H,
          filter: "drop-shadow(0 4px 24px rgba(0,0,0,0.3))",
          opacity: 0,
        }}
      >
        <Image
          ref={heroImgRef}
          src="/images/plane-hero.png"
          alt=""
          width={643}
          height={218}
          priority
          style={{ ...imgStyle, opacity: 1 }}
        />
        <Image
          ref={leftImgRef}
          src="/images/plane-side-left.png"
          alt=""
          width={712}
          height={238}
          priority
          style={{ ...imgStyle, opacity: 0 }}
        />
        <Image
          ref={rightImgRef}
          src="/images/plane-side-right.png"
          alt=""
          width={644}
          height={186}
          priority
          style={{ ...imgStyle, opacity: 0 }}
        />
      </div>
    </>
  );
}
