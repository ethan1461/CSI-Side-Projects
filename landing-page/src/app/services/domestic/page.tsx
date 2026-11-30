"use client";

import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  Reveal,
  Eyebrow,
} from "@/components/shared";

const steps = [
  {
    num: "01",
    title: "You call or book online",
    description: "Tell us the origin, destination, and timeline. We give you routing options within minutes.",
  },
  {
    num: "02",
    title: "We coordinate everything",
    description: "Airline booking, documentation, pick-up scheduling — handled by your dedicated agent.",
  },
  {
    num: "03",
    title: "Track and confirm",
    description: "Real-time updates from departure to arrival. We confirm delivery so you can inform the family.",
  },
];

const gateways = [
  { code: "MIA", city: "Miami", pickup: true, customs: true },
  { code: "IAH", city: "Houston", pickup: true, customs: false },
  { code: "LAX", city: "Los Angeles", pickup: true, customs: true },
  { code: "JFK", city: "New York", pickup: false, customs: true },
  { code: "IAD", city: "Washington, D.C.", pickup: false, customs: false },
  { code: "BOS", city: "Boston", pickup: false, customs: false },
  { code: "DFW", city: "Dallas / Fort Worth", pickup: false, customs: false },
  { code: "SFO", city: "San Francisco", pickup: false, customs: false },
];

const features = [
  {
    title: "Multiple routing options",
    description: "We quote several airlines on every booking so you can choose the best fit for time and cost.",
  },
  {
    title: "No booking fees",
    description: "Zero fees, zero markups, zero surcharges. We earn from the airlines, not from you.",
  },
  {
    title: "Door-to-door available",
    description: "Funeral home pick-up and delivery in select cities. Airport-to-airport everywhere else.",
  },
  {
    title: "Cremated remains",
    description: "Specialized handling and documentation for cremated remains via air or ground.",
  },
];

export default function DomesticPage() {
  return (
    <main className="min-h-screen">
      <Navigation />

      {/* Hero */}
      <section className="bg-[#071A2E] pt-28 pb-20 lg:pt-36 lg:pb-28">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="text-[#E3B341] mb-4">Domestic Shipping</Eyebrow>
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em] leading-[0.95] mb-6">
            Coast to coast.<br />
            Door to door.
          </h1>
          <p className="font-serif italic text-lg text-[#8FD3E8] max-w-lg">
            Airport-to-airport and door-to-door shipping within the United States, with multiple routing options on every booking.
          </p>
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-16">
              <Eyebrow className="mb-4">How It Works</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em]">
                Three steps. One call.
              </h2>
            </div>
          </Reveal>

          <div className="grid md:grid-cols-3 gap-8">
            {steps.map((step, i) => (
              <Reveal key={step.num} delay={i * 0.1}>
                <div className="border-t-2 border-[#0088B3] pt-6">
                  <span className="font-mono text-xs tracking-[0.14em] text-[#0088B3] mb-3 block">
                    {step.num}
                  </span>
                  <h3 className="font-display text-lg font-700 text-[#071A2E] tracking-[-0.02em] mb-3">
                    {step.title}
                  </h3>
                  <p className="text-[#5A646E] text-sm leading-relaxed">
                    {step.description}
                  </p>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* Gateways */}
      <section className="bg-[#F5F2EC] section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-12">
              <Eyebrow className="mb-4">Coverage</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
                8 U.S. gateways
              </h2>
              <p className="text-[#5A646E]">
                Direct handling at the airports that move the most human remains across the country.
              </p>
            </div>
          </Reveal>

          <Reveal delay={0.2}>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {gateways.map((gw) => (
                <div
                  key={gw.code}
                  className="bg-white p-5 border border-transparent hover:border-[#0088B3]/10 transition-colors"
                >
                  <span className="font-mono text-2xl font-500 tracking-[0.08em] text-[#071A2E] block mb-1">
                    {gw.code}
                  </span>
                  <span className="text-sm text-[#5A646E] block mb-3">{gw.city}</span>
                  <div className="flex flex-wrap gap-2">
                    {gw.pickup && (
                      <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#0088B3] bg-[#0088B3]/8 px-2 py-1">
                        Pickup
                      </span>
                    )}
                    {gw.customs && (
                      <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#007BC0] bg-[#007BC0]/8 px-2 py-1">
                        Customs
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      {/* Features */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-16">
              <Eyebrow className="mb-4">What You Get</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em]">
                Built around your workflow.
              </h2>
            </div>
          </Reveal>

          <div className="grid md:grid-cols-2 gap-6">
            {features.map((feature, i) => (
              <Reveal key={feature.title} delay={i * 0.1}>
                <div className="p-8 bg-[#EEF3F6]">
                  <h3 className="font-display text-lg font-700 text-[#071A2E] tracking-[-0.02em] mb-3">
                    {feature.title}
                  </h3>
                  <p className="text-[#5A646E] text-sm leading-relaxed">
                    {feature.description}
                  </p>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-[#071A2E] section-pad">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Reveal>
            <Eyebrow className="text-[#E3B341] mb-4">Get Started</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-white tracking-[-0.03em] mb-4">
              Ship anywhere in the U.S.
            </h2>
            <p className="font-serif italic text-lg text-[#8FD3E8]/80 mb-10">
              One call. Multiple options. No fees.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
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
                866.287.2583
              </a>
            </div>
          </Reveal>
        </div>
      </section>

      <Footer />
      <FloatingCTA />
    </main>
  );
}
