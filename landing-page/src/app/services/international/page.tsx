"use client";

import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  Reveal,
  Eyebrow,
} from "@/components/shared";

const handles = [
  "Consular requirements",
  "Death certificate translation",
  "Apostille and legalization",
  "Customs clearance",
  "Airline coordination",
  "Embalming certificates",
  "Zinc-lined casket compliance",
  "Foreign government paperwork",
];

const regions = [
  { name: "Latin America & Caribbean", examples: "Mexico, Guatemala, Dominican Republic, Colombia, Haiti, Jamaica, Ecuador, Brazil" },
  { name: "Europe", examples: "Poland, UK, Germany, Spain, Italy, France" },
  { name: "Middle East", examples: "Israel, Lebanon, Jordan, Saudi Arabia" },
  { name: "Asia & Pacific", examples: "Philippines, China, India, Vietnam" },
  { name: "Africa", examples: "Nigeria, Ghana, Ethiopia, Kenya" },
];

const steps = [
  {
    num: "01",
    title: "You make one call",
    description: "Tell us the destination country and we map out every requirement: consulate, documents, preparation, routing.",
  },
  {
    num: "02",
    title: "We handle the paperwork",
    description: "Translations, apostilles, consular visits, customs forms — all coordinated by your dedicated agent.",
  },
  {
    num: "03",
    title: "We move the shipment",
    description: "Airline booking, export clearance, import clearance at destination, and coordination with the receiving funeral home or agent.",
  },
  {
    num: "04",
    title: "You update the family",
    description: "We confirm delivery and send you the documentation. You pass the news to the family with confidence.",
  },
];

export default function InternationalPage() {
  return (
    <main className="min-h-screen">
      <Navigation />

      {/* Hero */}
      <section className="bg-[#071A2E] pt-28 pb-20 lg:pt-36 lg:pb-28 relative overflow-hidden">
        <div
          className="absolute inset-0 pointer-events-none"
          style={{
            background:
              "radial-gradient(ellipse 60% 50% at 80% 50%, rgba(0,136,179,0.12), transparent 70%)",
          }}
        />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="text-[#E3B341] mb-4">International Repatriation</Eyebrow>
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em] leading-[0.95] mb-6">
            You don&rsquo;t need to<br />
            be an expert.<br />
            <span className="text-[#8FD3E8]">We are.</span>
          </h1>
          <p className="font-serif italic text-lg text-[#8FD3E8]/80 max-w-lg">
            Consulates, translations, customs, regulations — we handle it all so you can focus on the families.
          </p>
        </div>
      </section>

      {/* Callout */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="border-l-2 border-[#0088B3] pl-8 py-2 max-w-2xl">
              <p className="text-[#071A2E] text-lg leading-relaxed mb-3">
                International repatriation is our bread and butter. Funeral directors are not expected to know the consular requirements for 190+ countries — that is our job.
              </p>
              <p className="text-[#5A646E] text-sm leading-relaxed">
                Every country has different rules. Some require apostilled documents. Some require zinc-lined caskets. Some require consular visits in person. We know every one, and we handle every one, so you never have to.
              </p>
            </div>
          </Reveal>
        </div>
      </section>

      {/* What We Handle */}
      <section className="bg-[#F5F2EC] section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-12">
              <Eyebrow className="mb-4">What We Handle</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
                One call. Every document. Every border.
              </h2>
            </div>
          </Reveal>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {handles.map((item, i) => (
              <Reveal key={item} delay={i * 0.06}>
                <div className="bg-white p-5 flex items-start gap-3">
                  <span className="w-1.5 h-1.5 bg-[#0088B3] rounded-full mt-2 shrink-0" />
                  <span className="text-sm text-[#071A2E]">{item}</span>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-16">
              <Eyebrow className="mb-4">How It Works</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em]">
                Four steps. Zero guesswork.
              </h2>
            </div>
          </Reveal>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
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

      {/* Regions */}
      <section className="bg-[#EEF3F6] section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-12">
              <Eyebrow className="mb-4">Regions Served</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
                Global reach. Local knowledge.
              </h2>
              <p className="text-[#5A646E]">
                We ship to and from virtually every country, with established agent networks and documented procedures for each.
              </p>
            </div>
          </Reveal>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {regions.map((region, i) => (
              <Reveal key={region.name} delay={i * 0.08}>
                <div className="bg-white p-6">
                  <h3 className="font-display text-base font-700 text-[#071A2E] tracking-[-0.02em] mb-2">
                    {region.name}
                  </h3>
                  <p className="text-[#5A646E] text-sm">{region.examples}</p>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* Customs Clearance */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="max-w-2xl mb-12">
              <Eyebrow className="mb-4">Inbound Customs</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
                Customs clearance at three major gateways
              </h2>
              <p className="text-[#5A646E]">
                We clear inbound international shipments through U.S. customs at MIA, LAX, and JFK — the three busiest ports for human remains.
              </p>
            </div>
          </Reveal>

          <Reveal delay={0.2}>
            <div className="flex flex-wrap gap-3">
              {["MIA — Miami", "LAX — Los Angeles", "JFK — New York"].map((gw) => (
                <div
                  key={gw}
                  className="font-mono text-sm tracking-[0.08em] text-[#071A2E] border border-[#0088B3]/20 bg-[#0088B3]/5 px-6 py-3"
                >
                  {gw}
                </div>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-[#071A2E] section-pad">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Reveal>
            <Eyebrow className="text-[#E3B341] mb-4">Get Started</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-white tracking-[-0.03em] mb-4">
              Ship anywhere in the world.
            </h2>
            <p className="font-serif italic text-lg text-[#8FD3E8]/80 mb-10">
              We handle the complexity. You focus on the families.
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
