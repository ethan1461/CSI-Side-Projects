"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";

const PLANE_W = 220;
const PLANE_H = 75;

const ENTRANCE_DELAY = 400;
const ENTRANCE_DURATION = 2200;

const LANDED_X = 0.68;
const LANDED_Y = 0.40;
const LANDED_SCALE = 1.6;

interface PathPoint { x: number; y: number; scale: number }

const ENTRANCE_PATH: PathPoint[] = [
  { x: -0.10, y: -0.10, scale: 0.3 },
  { x: 0.18, y: 0.12,  scale: 0.65 },
  { x: 0.42, y: 0.30,  scale: 1.1 },
  { x: LANDED_X, y: LANDED_Y, scale: LANDED_SCALE },
];

function easeOutCubic(t: number): number {
  return 1 - Math.pow(1 - t, 3);
}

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

export function ScrollPlane() {
  const planeRef = useRef<HTMLDivElement>(null);
  const [isMobile, setIsMobile] = useState(true);
  const startTimeRef = useRef(0);
  const hasLandedRef = useRef(false);
  const rafRef = useRef<number>(0);

  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 768);
    check();
    window.addEventListener("resize", check);
    return () => window.removeEventListener("resize", check);
  }, []);

  useEffect(() => {
    if (isMobile) return;

    startTimeRef.current = performance.now();
    if (window.scrollY > 100) hasLandedRef.current = true;

    const tick = () => {
      rafRef.current = requestAnimationFrame(tick);
      if (!planeRef.current) return;

      const now = performance.now();
      const sy = window.scrollY;
      const vw = window.innerWidth;
      const vh = window.innerHeight;

      /* ── Entrance (swooping in from top-left) ──────────── */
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

          if (rawT >= 1) hasLandedRef.current = true;
          return;
        }
      }

      /* ── Landed — scroll with page, fade out past hero ─── */
      const pageY = LANDED_Y * vh;
      const screenX = LANDED_X * vw;
      const screenY = pageY - sy;
      const halfW = (PLANE_W * LANDED_SCALE) / 2;
      const halfH = (PLANE_H * LANDED_SCALE) / 2;

      let opacity = 1;
      if (sy > 100) {
        opacity = Math.max(0, 1 - (sy - 100) / 400);
      }

      planeRef.current.style.transform =
        `translate(${screenX - halfW}px, ${screenY - halfH}px) scale(${LANDED_SCALE})`;
      planeRef.current.style.opacity = String(opacity);
    };

    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current);
  }, [isMobile]);

  if (isMobile) return null;

  return (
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
        src="/images/plane-hero.png"
        alt=""
        width={643}
        height={218}
        priority
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          objectFit: "contain",
        }}
      />
    </div>
  );
}
