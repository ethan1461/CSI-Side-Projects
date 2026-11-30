"use client";

import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  Reveal,
  Eyebrow,
} from "@/components/shared";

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
      "Consulates, translations, customs, regulations — we handle it all so you never have to become the expert.",
    link: "/services/international",
  },
  {
    title: "Consular Paperwork",
    description:
      "Translations, apostilles, and legalization for consular clearance. Every document, every border, one call.",
    link: "/services",
  },
  {
    title: "Customs Clearance",
    description:
      "Expert navigation of international regulations and customs procedures at all 8 U.S. gateways.",
    link: "/services",
  },
  {
    title: "Local Pick-ups & Deliveries",
    description:
      "Funeral home pick-up available in Miami, Houston, and Los Angeles. Door-to-door coordination nationwide.",
    link: "/services",
  },
  {
    title: "Cremated Remains",
    description:
      "Specialized handling and documentation for cremated remains shipments, domestic and international.",
    link: "/services",
  },
  {
    title: "Document Translation",
    description:
      "Certified translations for death certificates, consular forms, and customs declarations in any language.",
    link: "/services",
  },
];

export default function ServicesPage() {
  return (
    <main className="min-h-screen">
      <Navigation />

      {/* Hero */}
      <section className="bg-[#071A2E] pt-28 pb-20 lg:pt-36 lg:pb-28">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="text-[#E3B341] mb-4">Our Services</Eyebrow>
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em] leading-[0.95] mb-6">
            Everything between<br />
            the first call and<br />
            the final delivery.
          </h1>
          <p className="font-serif italic text-lg text-[#8FD3E8] max-w-lg">
            One point of contact. Every step handled.
          </p>
        </div>
      </section>

      {/* Services Grid */}
      <section className="bg-[#F5F2EC] section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {services.map((service, i) => (
              <Reveal key={service.title} delay={i * 0.08}>
                <Link
                  href={service.link}
                  className="group block bg-white p-8 h-full hover:shadow-lg transition-all duration-300 border border-transparent hover:border-[#0088B3]/10"
                >
                  <div className="flex items-start justify-between mb-4">
                    <h3 className="font-display text-lg font-700 text-[#071A2E] tracking-[-0.02em] group-hover:text-[#0088B3] transition-colors">
                      {service.title}
                    </h3>
                    <svg
                      className="w-5 h-5 text-[#0088B3] opacity-0 group-hover:opacity-100 transition-all duration-300 shrink-0 ml-4"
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
        </div>
      </section>

      {/* CTA */}
      <section className="bg-[#EEF3F6] section-pad">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Reveal>
            <Eyebrow className="mb-4">Get Started</Eyebrow>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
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
          </Reveal>
        </div>
      </section>

      <Footer />
      <FloatingCTA />
    </main>
  );
}
