"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  PlaneIntroAnimation,
  Reveal,
  Eyebrow,
} from "@/components/shared";
import { ScrollPlane } from "@/components/ScrollPlane";

function HeroSection() {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);

  return (
    <section className="relative min-h-[100svh] bg-[#071A2E] overflow-hidden flex items-center">
      {/* Subtle radial glow */}
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background:
            "radial-gradient(ellipse 80% 60% at 70% 40%, rgba(0,136,179,0.15), transparent 70%)",
        }}
      />

      {/* Grid motif */}
      <div className="absolute inset-0 opacity-[0.04] bg-grid pointer-events-none" />

      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-32 lg:py-40 w-full">
        <div className="max-w-3xl">
          <div
            className={`transition-all duration-[800ms] ease-out ${
              mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[22px]"
            }`}
          >
            <span className="inline-block font-mono text-xs uppercase tracking-[0.14em] text-[#E3B341] mb-6">
              Worldwide Repatriation &middot; 26 Years
            </span>
          </div>

          <h1
            className={`font-display text-4xl sm:text-5xl lg:text-7xl font-800 text-white leading-[0.95] mb-6 tracking-[-0.035em] transition-all duration-[900ms] ease-out delay-100 ${
              mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[22px]"
            }`}
          >
            Anywhere.<br />
            Anytime.<br />
            Anyhow.
          </h1>

          <p
            className={`font-serif italic text-lg sm:text-xl text-[#8FD3E8] mb-10 max-w-lg transition-all duration-[900ms] ease-out delay-200 ${
              mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[22px]"
            }`}
          >
            Your first call for human remains transport.
          </p>

          <div
            className={`flex flex-col sm:flex-row gap-4 mb-12 transition-all duration-[900ms] ease-out delay-300 ${
              mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[22px]"
            }`}
          >
            <Link
              href="/book"
              className="inline-flex items-center justify-center gap-2 bg-[#E3B341] text-[#0A0F14] px-7 py-3.5 font-bold text-sm hover:bg-[#d4a534] transition-colors"
            >
              Book a Shipment
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </Link>
            <a
              href="tel:+18662872583"
              className="inline-flex items-center justify-center gap-2 border border-white/30 text-white px-7 py-3.5 font-medium text-sm hover:border-white/60 transition-colors"
            >
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
              </svg>
              866.287.2583
            </a>
          </div>

          <div
            className={`flex flex-wrap gap-x-6 gap-y-2 transition-all duration-[900ms] ease-out delay-[400ms] ${
              mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[22px]"
            }`}
          >
            {["No booking fees", "Live person 24/7", "Not a call center"].map((item) => (
              <span
                key={item}
                className="flex items-center gap-2 text-sm text-white/50"
              >
                <span className="w-1 h-1 bg-[#0088B3] rounded-full" />
                {item}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom edge */}
      <div className="absolute bottom-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-[#0088B3]/30 to-transparent" />
    </section>
  );
}

function StatsSection() {
  const stats = [
    { value: "150,000+", label: "Cases shipped" },
    { value: "26", label: "Years in business" },
    { value: "8", label: "U.S. gateways" },
    { value: "24/7", label: "Live support" },
  ];

  return (
    <section className="bg-white section-pad">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8 lg:gap-12">
          {stats.map((stat, i) => (
            <Reveal key={stat.label} delay={i * 0.1}>
              <div className="text-center lg:text-left">
                <div className="font-display text-4xl sm:text-5xl font-800 text-[#071A2E] tracking-[-0.035em] mb-2">
                  {stat.value}
                </div>
                <div className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E]">
                  {stat.label}
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function ServicesSection() {
  const services = [
    {
      title: "Domestic Shipping",
      description:
        "Airport-to-airport and door-to-door within the United States. Multiple routing options on every booking.",
      link: "/services/domestic",
    },
    {
      title: "International Repatriation",
      description:
        "Consulates, translations, customs, regulations — we handle it all so you don't have to be the expert.",
      link: "/services/international",
    },
    {
      title: "Consular Paperwork",
      description:
        "Translations, apostilles, and legalization. Every document, every border, one call.",
      link: "/services",
    },
    {
      title: "Customs Clearance",
      description:
        "Expert navigation of international regulations and customs procedures at all 8 U.S. gateways.",
      link: "/services",
    },
  ];

  return (
    <section className="bg-[#F5F2EC] section-pad">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl mb-16">
            <Eyebrow className="mb-4">What We Do</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
              We handle the logistics.
            </h2>
            <p className="font-serif italic text-lg text-[#5A646E]">
              You focus on the families.
            </p>
          </div>
        </Reveal>

        <div className="grid md:grid-cols-2 gap-6">
          {services.map((service, i) => (
            <Reveal key={service.title} delay={i * 0.1}>
              <Link
                href={service.link}
                className="group block bg-white p-8 lg:p-10 hover:shadow-lg transition-all duration-300 border border-transparent hover:border-[#0088B3]/10"
              >
                <div className="flex items-start justify-between mb-4">
                  <h3 className="font-display text-xl font-700 text-[#071A2E] tracking-[-0.02em] group-hover:text-[#0088B3] transition-colors">
                    {service.title}
                  </h3>
                  <svg
                    className="w-5 h-5 text-[#0088B3] opacity-0 group-hover:opacity-100 transition-all duration-300 translate-x-0 group-hover:translate-x-1"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                  >
                    <line x1="5" y1="12" x2="19" y2="12" />
                    <polyline points="12 5 19 12 12 19" />
                  </svg>
                </div>
                <p className="text-[#5A646E] text-sm leading-relaxed">
                  {service.description}
                </p>
              </Link>
            </Reveal>
          ))}
        </div>

        <Reveal delay={0.4}>
          <div className="mt-10 text-center">
            <Link
              href="/services"
              className="inline-flex items-center gap-2 text-sm font-semibold text-[#0088B3] hover:text-[#007BC0] transition-colors"
            >
              View all services
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </Link>
          </div>
        </Reveal>
      </div>
    </section>
  );
}

function WhySection() {
  const points = [
    {
      title: "Not a call center",
      description: "A live, trained person answers every call — day or night, weekends and holidays included.",
    },
    {
      title: "$0 booking fees",
      description: "No fees, no markups, no surcharges. We earn our keep from the airlines, not from you.",
    },
    {
      title: "100% female owned",
      description: "Founded in 2000 and still independently owned. We answer to our funeral home partners, not investors.",
    },
    {
      title: "One call does it all",
      description: "Routing, documents, customs, consulates, pick-ups, deliveries. You make one call. We do the rest.",
    },
  ];

  return (
    <section className="bg-[#071A2E] section-pad relative overflow-hidden">
      <div
        className="absolute inset-0 opacity-[0.03] pointer-events-none"
        style={{
          backgroundImage:
            "repeating-linear-gradient(0deg, white 0 1px, transparent 1px 40px), repeating-linear-gradient(90deg, white 0 1px, transparent 1px 40px)",
        }}
      />

      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl mb-16">
            <Eyebrow className="text-[#E3B341] mb-4">Why CSI</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-white tracking-[-0.03em] mb-4">
              Built for funeral directors.
            </h2>
            <p className="font-serif italic text-lg text-[#8FD3E8]/80">
              We exist so you never have to become a shipping expert.
            </p>
          </div>
        </Reveal>

        <div className="grid md:grid-cols-2 gap-6">
          {points.map((point, i) => (
            <Reveal key={point.title} delay={i * 0.1}>
              <div className="p-8 border border-white/8 hover:border-white/15 transition-colors">
                <h3 className="font-display text-lg font-700 text-white tracking-[-0.02em] mb-3">
                  {point.title}
                </h3>
                <p className="text-sm text-white/50 leading-relaxed">
                  {point.description}
                </p>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function GatewaysSection() {
  const gateways = ["JFK", "IAD", "MIA", "BOS", "DFW", "IAH", "LAX", "SFO"];

  return (
    <section className="bg-white section-pad">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl mb-12">
            <Eyebrow className="mb-4">Coverage</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
              8 U.S. gateways. Global reach.
            </h2>
            <p className="text-[#5A646E]">
              Direct handling at the airports that move the most human remains in and out of the country.
            </p>
          </div>
        </Reveal>

        <Reveal delay={0.2}>
          <div className="flex flex-wrap gap-3">
            {gateways.map((code) => (
              <div
                key={code}
                className="font-mono text-sm tracking-[0.08em] text-[#071A2E] border border-[#EEF3F6] px-5 py-3 hover:border-[#0088B3]/30 hover:text-[#0088B3] transition-colors"
              >
                {code}
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </section>
  );
}

function CTASection() {
  return (
    <section className="bg-[#EEF3F6] section-pad">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <Reveal>
          <Eyebrow className="mb-4">Get Started</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
            Ready to ship?
          </h2>
          <p className="font-serif italic text-lg text-[#5A646E] mb-10">
            One call or one click. We take it from there.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/book"
              className="inline-flex items-center justify-center gap-2 bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors"
            >
              Book a Shipment
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </Link>
            <a
              href="tel:+18662872583"
              className="inline-flex items-center justify-center gap-2 bg-white text-[#071A2E] px-7 py-3.5 font-semibold text-sm border border-[#071A2E]/10 hover:border-[#071A2E]/20 transition-colors"
            >
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
              </svg>
              866.287.2583
            </a>
          </div>

          <p className="mt-8 text-xs text-[#5A646E] flex items-center justify-center gap-2">
            <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
            Live team available right now
          </p>
        </Reveal>
      </div>
    </section>
  );
}

export default function Home() {
  const [showIntro, setShowIntro] = useState(true);
  const [introComplete, setIntroComplete] = useState(false);

  useEffect(() => {
    const hasSeenIntro = sessionStorage.getItem("csi-intro-seen");
    if (hasSeenIntro) {
      setShowIntro(false);
      setIntroComplete(true);
    }
  }, []);

  const handleIntroComplete = () => {
    setIntroComplete(true);
    sessionStorage.setItem("csi-intro-seen", "true");
    setTimeout(() => setShowIntro(false), 300);
  };

  return (
    <main className="min-h-screen relative">
      {showIntro && !introComplete && (
        <PlaneIntroAnimation onComplete={handleIntroComplete} />
      )}
      <Navigation />
      <ScrollPlane />
      <HeroSection />
      {/* Content sits above the scroll-plane (z-10 > z-5) so the plane
          never covers text — it flies behind these sections. */}
      <div className="relative" style={{ zIndex: 10 }}>
        <StatsSection />
        <ServicesSection />
        <WhySection />
        <GatewaysSection />
        <CTASection />
        <Footer />
      </div>
      <FloatingCTA />
    </main>
  );
}
