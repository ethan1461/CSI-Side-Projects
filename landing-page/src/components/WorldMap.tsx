"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import {
  ComposableMap,
  Geographies,
  Geography,
  Graticule,
  Sphere,
} from "react-simple-maps";
import { Reveal, Eyebrow } from "@/components/shared";

const GEO_URL =
  "https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-110m.json";

function slugify(name: string): string {
  return name
    .toLowerCase()
    .replace(/['']/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

interface TooltipState {
  x: number;
  y: number;
  name: string;
}

export function WorldMapSection() {
  const router = useRouter();
  const [tooltip, setTooltip] = useState<TooltipState | null>(null);
  const [hoveredKey, setHoveredKey] = useState<string | null>(null);

  const handleLeave = useCallback(() => {
    setTooltip(null);
    setHoveredKey(null);
  }, []);

  const handleClick = useCallback(
    (name: string) => {
      router.push(`/countries/${slugify(name)}`);
    },
    [router]
  );

  return (
    <section className="bg-[#071A2E] section-pad relative overflow-hidden">
      <div
        className="absolute inset-0 opacity-[0.03] pointer-events-none"
        style={{
          backgroundImage:
            "repeating-linear-gradient(0deg, white 0 1px, transparent 1px 48px), repeating-linear-gradient(90deg, white 0 1px, transparent 1px 48px)",
        }}
      />

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl mb-10 lg:mb-14">
            <Eyebrow className="text-[#E3B341] mb-4">Coverage</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-white tracking-[-0.03em] mb-4">
              Global reach. Local expertise.
            </h2>
            <p className="font-serif italic text-lg text-[#8FD3E8]/80">
              We ship to every country on earth — click to see requirements.
            </p>
          </div>
        </Reveal>

        <Reveal delay={0.2}>
          <div className="relative -mx-4 sm:mx-0">
            <ComposableMap
              projection="geoMercator"
              projectionConfig={{
                scale: 130,
                center: [10, 20],
              }}
              width={900}
              height={460}
              style={{ width: "100%", height: "auto" }}
            >
              <Sphere
                id="map-sphere"
                fill="transparent"
                stroke="rgba(143,211,232,0.12)"
                strokeWidth={0.5}
              />
              <Graticule
                stroke="rgba(143,211,232,0.08)"
                strokeWidth={0.4}
              />
              <Geographies geography={GEO_URL}>
                {({ geographies }) =>
                  geographies.map((geo) => {
                    const name = (geo.properties as Record<string, string>)?.name ?? "";
                    const isHovered = hoveredKey === geo.rsmKey;
                    return (
                      <Geography
                        key={geo.rsmKey}
                        geography={geo}
                        fill={isHovered ? "#8FD3E8" : "#0088B3"}
                        stroke="#071A2E"
                        strokeWidth={0.5}
                        cursor="pointer"
                        tabIndex={-1}
                        onMouseEnter={(e) => {
                          setHoveredKey(geo.rsmKey);
                          setTooltip({ x: e.clientX, y: e.clientY, name });
                        }}
                        onMouseMove={(e) => {
                          setTooltip({ x: e.clientX, y: e.clientY, name });
                        }}
                        onMouseLeave={handleLeave}
                        onClick={() => handleClick(name)}
                        style={{
                          outline: "none",
                          transition: "fill 0.2s ease",
                        }}
                      />
                    );
                  })
                }
              </Geographies>
            </ComposableMap>

            {tooltip && (
              <div
                className="fixed z-50 pointer-events-none px-3 py-1.5 bg-[#0A0F14] border border-[#8FD3E8]/30 text-white text-sm font-display font-600 tracking-[-0.01em] whitespace-nowrap"
                style={{
                  left: tooltip.x + 12,
                  top: tooltip.y - 36,
                }}
              >
                {tooltip.name}
              </div>
            )}
          </div>
        </Reveal>

        <Reveal delay={0.3}>
          <div className="mt-8 flex flex-wrap items-center gap-6 text-sm">
            <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#8FD3E8]/60">
              Click any country to see local requirements
            </span>
            <div className="flex items-center gap-3 ml-auto">
              <span className="flex items-center gap-2 text-white/40">
                <span className="w-3 h-3 bg-[#0088B3]" />
                Coverage
              </span>
              <span className="flex items-center gap-2 text-white/40">
                <span className="w-3 h-3 bg-[#8FD3E8]" />
                Hover
              </span>
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
