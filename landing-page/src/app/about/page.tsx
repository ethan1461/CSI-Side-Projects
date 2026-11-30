"use client";

import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  Reveal,
  Eyebrow,
} from "@/components/shared";

function HeroSection() {
  return (
    <section className="bg-[#071A2E] pt-28 pb-20 lg:pt-36 lg:pb-28">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <Eyebrow className="text-[#E3B341] mb-4">About CSI</Eyebrow>
        </Reveal>
        <Reveal delay={0.1}>
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em] leading-[0.95] mb-6">
            Built for the funeral<br />care industry.
          </h1>
        </Reveal>
        <Reveal delay={0.2}>
          <p className="font-serif italic text-lg sm:text-xl text-[#8FD3E8] max-w-xl">
            Since 2000, one job: move human remains safely, on time, with dignity.
          </p>
        </Reveal>
      </div>
    </section>
  );
}

function StorySection() {
  return (
    <section className="bg-white section-pad">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-2 gap-12 lg:gap-20 items-start">
          <div>
            <Reveal>
              <Eyebrow className="mb-4">Our Story</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-6">
                26 years. One focus.
              </h2>
            </Reveal>
            <Reveal delay={0.1}>
              <div className="space-y-4 text-[#5A646E] leading-relaxed">
                <p>
                  Cargo Sales International was founded in 2000 in Doral, Florida, with a
                  clear purpose: give funeral directors a single, reliable partner for
                  human remains air transport.
                </p>
                <p>
                  What started as a small team serving South Florida has grown into the
                  largest independent shipper in the industry — 150,000+ cases across
                  8 U.S. gateways, reaching every continent.
                </p>
                <p>
                  We are not a call center. Every call is answered by a trained logistics
                  specialist who knows the routing, the paperwork, and the regulations.
                  Day or night, weekends and holidays included.
                </p>
              </div>
            </Reveal>
          </div>

          <div>
            <Reveal delay={0.2}>
              <div className="bg-[#F5F2EC] p-8 lg:p-10">
                <h3 className="font-display text-xl font-700 text-[#071A2E] tracking-[-0.02em] mb-6">
                  What sets us apart
                </h3>
                <ul className="space-y-5">
                  {[
                    {
                      title: "100% female owned",
                      text: "Founded and owned independently since day one. We answer to our funeral home partners, not investors.",
                    },
                    {
                      title: "No booking fees",
                      text: "No fees, no markups, no surcharges. We earn from the airlines, not from you.",
                    },
                    {
                      title: "One call does it all",
                      text: "Routing, documents, customs, consulates, pick-ups, deliveries. You make one call. We do the rest.",
                    },
                    {
                      title: "Live person, always",
                      text: "24/7/365, a real human answers. No phone trees. No hold music.",
                    },
                  ].map((item) => (
                    <li key={item.title}>
                      <span className="font-display font-700 text-[#071A2E] text-sm tracking-[-0.01em] block mb-1">
                        {item.title}
                      </span>
                      <span className="text-sm text-[#5A646E] leading-relaxed block">
                        {item.text}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            </Reveal>
          </div>
        </div>
      </div>
    </section>
  );
}

function StatsSection() {
  const stats = [
    { value: "150,000+", label: "Cases shipped" },
    { value: "26", label: "Years in business" },
    { value: "8", label: "U.S. gateways" },
    { value: "12,000+", label: "Shipments per year" },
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
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-10 lg:gap-12">
          {stats.map((stat, i) => (
            <Reveal key={stat.label} delay={i * 0.1}>
              <div className="text-center">
                <div className="font-display text-4xl sm:text-5xl font-800 text-white tracking-[-0.035em] mb-2">
                  {stat.value}
                </div>
                <div className="font-mono text-xs uppercase tracking-[0.14em] text-[#8FD3E8]/60">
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

function ValuesSection() {
  const values = [
    {
      title: "Precision",
      text: "Every booking gets multiple routing options. Every document is checked before it ships.",
    },
    {
      title: "Accountability",
      text: "One specialist owns your shipment from first call to final delivery. No handoffs, no runarounds.",
    },
    {
      title: "Speed",
      text: "We respond in minutes, not hours. When a family is waiting, speed is a form of respect.",
    },
    {
      title: "Transparency",
      text: "No hidden fees. No surprise charges. You know the cost before the shipment moves.",
    },
  ];

  return (
    <section className="bg-[#EEF3F6] section-pad">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl mb-16">
            <Eyebrow className="mb-4">How We Work</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em]">
              Our standards
            </h2>
          </div>
        </Reveal>

        <div className="grid md:grid-cols-2 gap-6">
          {values.map((item, i) => (
            <Reveal key={item.title} delay={i * 0.1}>
              <div className="bg-white p-8 border border-transparent hover:border-[#0088B3]/10 transition-colors">
                <h3 className="font-display text-lg font-700 text-[#071A2E] tracking-[-0.02em] mb-3">
                  {item.title}
                </h3>
                <p className="text-sm text-[#5A646E] leading-relaxed">
                  {item.text}
                </p>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function CTASection() {
  return (
    <section className="bg-white section-pad">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <Reveal>
          <Eyebrow className="mb-4">Get Started</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
            Work with us.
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
            <Link
              href="/contact"
              className="inline-flex items-center justify-center gap-2 bg-white text-[#071A2E] px-7 py-3.5 font-semibold text-sm border border-[#071A2E]/10 hover:border-[#071A2E]/20 transition-colors"
            >
              Contact Us
            </Link>
          </div>
        </Reveal>
      </div>
    </section>
  );
}

export default function AboutPage() {
  return (
    <main className="min-h-screen">
      <Navigation />
      <HeroSection />
      <StorySection />
      <StatsSection />
      <ValuesSection />
      <CTASection />
      <Footer />
      <FloatingCTA />
    </main>
  );
}
