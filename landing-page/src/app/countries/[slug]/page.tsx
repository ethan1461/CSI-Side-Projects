import Link from "next/link";
import { notFound } from "next/navigation";

interface CountryData {
  name: string;
  region: string;
  flag: string;
  transitTime: string;
  consulate: string;
  overview: string;
  requirements: string[];
  documents: string[];
  process: { step: string; detail: string }[];
  notes: string;
}

const COUNTRIES: Record<string, CountryData> = {
  colombia: {
    name: "Colombia",
    region: "South America",
    flag: "🇨🇴",
    transitTime: "2–4 business days",
    consulate: "Colombian Consulate (Miami, Houston, New York, Los Angeles, Atlanta)",
    overview:
      "Colombia is one of CSI's highest-volume Latin American corridors. We work directly with Colombian consulates across the U.S. to expedite documentation and have established relationships with receiving funeral homes in Bogotá, Medellín, Cali, Barranquilla, and all major cities. Our team includes native Spanish speakers who handle consular communication and family coordination.",
    requirements: [
      "Consular mortuary certificate (certificado de defunción consular)",
      "Embalming with cavity treatment required",
      "Hermetically sealed zinc or metal-lined casket for international transport",
      "Casket must be placed inside a wooden outer shipping container (air tray)",
      "No personal belongings permitted inside the casket",
      "Colombian consulate must authorize the repatriation before shipment",
    ],
    documents: [
      "Certified death certificate (original + 2 copies)",
      "Embalming certificate from licensed funeral director",
      "Consular authorization letter from Colombian consulate",
      "Transit permit from local health department",
      "Passport or consular ID of the deceased",
      "Airline cargo manifest and airway bill (provided by CSI)",
    ],
    process: [
      { step: "Initial coordination", detail: "You call CSI. We confirm destination city, gather decedent information, and begin routing." },
      { step: "Consular paperwork", detail: "We contact the nearest Colombian consulate, schedule the appointment, and handle all required translations and certifications." },
      { step: "Preparation guidance", detail: "We confirm embalming and casketing requirements with your prep room to ensure compliance with Colombian import regulations." },
      { step: "Booking & routing", detail: "We book the most direct routing available — typically through Miami (MIA) or Houston (IAH) — and confirm all flight details with you." },
      { step: "Customs clearance", detail: "Our team pre-clears all documentation with the airline and U.S. customs before the shipment reaches the airport." },
      { step: "Pick-up & transport", detail: "We arrange pick-up from your funeral home and delivery to the departure airport." },
      { step: "Flight monitoring", detail: "We track the shipment in real time and provide you with updates at every stage — departure, transit, arrival." },
      { step: "Destination delivery", detail: "Our partner funeral home in Colombia receives the shipment, clears local customs, and delivers to the family's chosen location." },
    ],
    notes:
      "Colombian regulations require that all human remains arriving in-country be received by a licensed funeral establishment. CSI maintains partnerships with established funerarias in every major Colombian city to ensure seamless handoff. Transit times may vary based on consulate processing — we typically see 1–2 business days for consular authorization when all documents are in order.",
  },
  mexico: {
    name: "Mexico",
    region: "North America",
    flag: "🇲🇽",
    transitTime: "1–3 business days",
    consulate: "Mexican Consulate (available in most major U.S. cities)",
    overview:
      "Mexico is CSI's highest-volume international destination. With over 50 Mexican consulates across the United States, we know exactly which office serves your area and have established workflows with each one. Our bilingual team handles everything from the initial consular notification to final delivery at the family's chosen destino.",
    requirements: [
      "Consular mortuary certificate (acta de defunción consular)",
      "Embalming with full arterial and cavity treatment required",
      "Hermetically sealed metal-lined casket",
      "Wooden air tray (outer shipping container)",
      "No personal effects inside the casket",
      "Mexican consulate authorization required before transport",
    ],
    documents: [
      "Certified death certificate (original + 2 copies)",
      "Embalming certificate",
      "Mexican consular authorization",
      "Transit permit",
      "Matrícula consular, passport, or other ID of the deceased",
      "Airway bill and cargo manifest (provided by CSI)",
    ],
    process: [
      { step: "Initial coordination", detail: "One call to CSI. We confirm the destination, gather information, and begin the process immediately." },
      { step: "Consular coordination", detail: "We work directly with the appropriate Mexican consulate to obtain authorization, handling all appointments and paperwork." },
      { step: "Preparation requirements", detail: "We confirm embalming and casketing specs with your team to meet Mexican import standards." },
      { step: "Routing & booking", detail: "Direct flights from most U.S. gateways to Mexico City, Guadalajara, Monterrey, and other major hubs." },
      { step: "Airport handling", detail: "Pre-cleared documentation ensures no delays at departure or arrival." },
      { step: "Real-time tracking", detail: "Proactive updates from pick-up through final delivery." },
      { step: "Local delivery", detail: "Our Mexican partner network delivers to the family's funeral home or chosen location." },
    ],
    notes:
      "Mexico's Programa de Repatriación de Restos may provide financial assistance to qualifying families. CSI can help guide families through this process. Same-day consular appointments are often possible in high-volume consulate cities.",
  },
  "united-kingdom": {
    name: "United Kingdom",
    region: "Europe",
    flag: "🇬🇧",
    transitTime: "3–5 business days",
    consulate: "British Consulate General (various U.S. locations)",
    overview:
      "Shipping to the UK is one of CSI's most streamlined international corridors. The UK has clear, well-established import regulations for human remains, and direct flights from multiple U.S. gateways make transit times predictable. No consular authorization is required for UK-bound shipments, which simplifies the process significantly compared to many other destinations.",
    requirements: [
      "Embalming required for all shipments entering the UK",
      "Zinc-lined or hermetically sealed casket",
      "Outer wooden shipping container (air tray)",
      "Freedom from infection certificate",
      "No consular authorization required (UK does not require it)",
    ],
    documents: [
      "Certified death certificate",
      "Embalming certificate",
      "Freedom from infection certificate (issued by embalmer)",
      "Out of England form or equivalent transit documentation",
      "Passport or identification of the deceased",
      "Airway bill (provided by CSI)",
    ],
    process: [
      { step: "Initial coordination", detail: "You call CSI with the destination details. We confirm the receiving funeral director in the UK and begin routing." },
      { step: "Documentation", detail: "No consular step needed — we prepare the freedom from infection certificate and transit paperwork directly." },
      { step: "Preparation specs", detail: "We confirm embalming and zinc-lining requirements with your prep room." },
      { step: "Direct routing", detail: "Nonstop flights available from JFK, MIA, ORD, LAX, and other gateways to London Heathrow and other UK airports." },
      { step: "Customs & handling", detail: "Pre-cleared with the airline. UK customs clearance handled by our receiving partner." },
      { step: "UK delivery", detail: "Our partner funeral director receives the shipment and coordinates final delivery anywhere in England, Scotland, Wales, or Northern Ireland." },
    ],
    notes:
      "The UK is one of the simpler international shipments due to no consular requirement. Transit times are highly predictable with daily direct flights from most major U.S. cities. Scotland has separate registration requirements that our UK partners handle automatically.",
  },
};

function Eyebrow({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <span className={`inline-block font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] ${className}`}>
      {children}
    </span>
  );
}

export default async function CountryPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const country = COUNTRIES[slug];

  if (!country) {
    notFound();
  }

  return (
    <main className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-[#071A2E] border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link href="/" className="font-display text-lg font-800 text-white tracking-[-0.02em]">
            CSI
          </Link>
          <div className="flex items-center gap-6">
            <Link href="/" className="text-sm text-white/60 hover:text-white transition-colors">
              Home
            </Link>
            <Link href="/services" className="text-sm text-white/60 hover:text-white transition-colors">
              Services
            </Link>
            <a
              href="tel:+18662872583"
              className="text-sm text-[#E3B341] font-semibold hover:text-[#d4a534] transition-colors"
            >
              866.287.2583
            </a>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="bg-[#071A2E] relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-[0.04] pointer-events-none"
          style={{
            backgroundImage:
              "repeating-linear-gradient(0deg, white 0 1px, transparent 1px 40px), repeating-linear-gradient(90deg, white 0 1px, transparent 1px 40px)",
          }}
        />
        <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
          <div className="flex items-center gap-3 mb-4">
            <Link
              href="/"
              className="font-mono text-xs uppercase tracking-[0.14em] text-white/40 hover:text-white/60 transition-colors"
            >
              Home
            </Link>
            <span className="text-white/20">/</span>
            <span className="font-mono text-xs uppercase tracking-[0.14em] text-white/40">
              Countries
            </span>
            <span className="text-white/20">/</span>
            <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#8FD3E8]">
              {country.name}
            </span>
          </div>

          <div className="flex items-start gap-6 mb-6">
            <span className="text-6xl lg:text-7xl">{country.flag}</span>
            <div>
              <Eyebrow className="text-[#E3B341] mb-2">{country.region}</Eyebrow>
              <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em]">
                Shipping to {country.name}
              </h1>
            </div>
          </div>

          <p className="font-serif italic text-lg sm:text-xl text-[#8FD3E8] max-w-2xl">
            {country.overview}
          </p>

          <div className="flex flex-wrap gap-6 mt-10">
            <div className="bg-white/5 border border-white/10 px-6 py-4">
              <div className="font-mono text-xs uppercase tracking-[0.14em] text-white/40 mb-1">
                Typical Transit
              </div>
              <div className="font-display text-xl font-700 text-white">
                {country.transitTime}
              </div>
            </div>
            <div className="bg-white/5 border border-white/10 px-6 py-4">
              <div className="font-mono text-xs uppercase tracking-[0.14em] text-white/40 mb-1">
                Booking Fee
              </div>
              <div className="font-display text-xl font-700 text-[#E3B341]">
                $0
              </div>
            </div>
            <div className="bg-white/5 border border-white/10 px-6 py-4">
              <div className="font-mono text-xs uppercase tracking-[0.14em] text-white/40 mb-1">
                Support
              </div>
              <div className="font-display text-xl font-700 text-white">
                24/7 Live
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Requirements */}
      <section className="bg-[#F5F2EC] py-16 lg:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12">
            <div>
              <Eyebrow className="mb-4">Preparation Requirements</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-6">
                What your prep room needs to know
              </h2>
              <ul className="space-y-4">
                {country.requirements.map((req, i) => (
                  <li key={i} className="flex items-start gap-3">
                    <span className="mt-1.5 w-2 h-2 bg-[#0088B3] rounded-full flex-shrink-0" />
                    <span className="text-base text-[#5A646E] leading-relaxed">{req}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <Eyebrow className="mb-4">Required Documents</Eyebrow>
              <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-6">
                Paperwork checklist
              </h2>
              <ul className="space-y-4">
                {country.documents.map((doc, i) => (
                  <li key={i} className="flex items-start gap-3">
                    <span className="mt-0.5 flex-shrink-0 w-5 h-5 border border-[#0088B3]/30 rounded flex items-center justify-center">
                      <span className="text-xs text-[#0088B3] font-mono">{i + 1}</span>
                    </span>
                    <span className="text-base text-[#5A646E] leading-relaxed">{doc}</span>
                  </li>
                ))}
              </ul>
              <p className="mt-6 text-sm text-[#5A646E]/70 italic">
                Not sure about a document? Call us — we handle the paperwork so you don&apos;t have to.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Consulate Info */}
      <section className="bg-white py-16 lg:py-20 border-b border-[#071A2E]/5">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="mb-4">Consular Information</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
            We work with the consulate for you
          </h2>
          <p className="text-base text-[#5A646E] leading-relaxed max-w-3xl mb-8">
            Consular requirements are one of the most confusing parts of international repatriation. Each consulate has its own hours, its own forms, its own preferences.
            We have relationships with consular staff across the country and know exactly what each office needs.
            You never have to make a consulate appointment or fill out a foreign-language form.
          </p>
          <div className="bg-[#F5F2EC] p-6 lg:p-8 max-w-2xl">
            <div className="font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] mb-2">
              Consulate Locations
            </div>
            <p className="text-base text-[#071A2E] font-medium">
              {country.consulate}
            </p>
          </div>
        </div>
      </section>

      {/* Process Timeline */}
      <section className="bg-[#071A2E] py-16 lg:py-20 relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-[0.03] pointer-events-none"
          style={{
            backgroundImage:
              "repeating-linear-gradient(0deg, white 0 1px, transparent 1px 40px), repeating-linear-gradient(90deg, white 0 1px, transparent 1px 40px)",
          }}
        />
        <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="text-[#E3B341] mb-4">The Process</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl font-700 text-white tracking-[-0.03em] mb-4">
            How we get it done
          </h2>
          <p className="font-serif italic text-lg text-[#8FD3E8]/80 max-w-2xl mb-12">
            You make one call. Here is everything that happens after.
          </p>

          <div className="space-y-0">
            {country.process.map((step, i) => (
              <div key={i} className="flex gap-6 lg:gap-8">
                <div className="flex flex-col items-center">
                  <div className="w-10 h-10 rounded-full bg-[#0088B3] flex items-center justify-center flex-shrink-0">
                    <span className="font-mono text-sm font-bold text-white">{i + 1}</span>
                  </div>
                  {i < country.process.length - 1 && (
                    <div className="w-px h-full bg-white/10 my-2" />
                  )}
                </div>
                <div className="pb-10">
                  <h3 className="font-display text-lg font-700 text-white tracking-[-0.02em] mb-2">
                    {step.step}
                  </h3>
                  <p className="text-base text-white/55 leading-relaxed max-w-xl">
                    {step.detail}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Additional Notes */}
      <section className="bg-[#F5F2EC] py-16 lg:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Eyebrow className="mb-4">Good to Know</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-6">
            Additional notes for {country.name}
          </h2>
          <p className="text-base text-[#5A646E] leading-relaxed max-w-3xl">
            {country.notes}
          </p>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-white py-16 lg:py-20">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Eyebrow className="mb-4">Ready to Ship to {country.name}?</Eyebrow>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
            One call. We handle the rest.
          </h2>
          <p className="font-serif italic text-lg text-[#5A646E] mb-10">
            No booking fees. No surprises. Just get it done.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/book"
              className="inline-flex items-center justify-center gap-2 bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors"
            >
              Book This Shipment
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </Link>
            <a
              href="tel:+18662872583"
              className="inline-flex items-center justify-center gap-2 bg-[#071A2E] text-white px-7 py-3.5 font-semibold text-sm hover:bg-[#0A2440] transition-colors"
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
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-[#071A2E] py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-sm text-white/40">
            &copy; {new Date().getFullYear()} Cargo Sales International. All rights reserved.
          </p>
        </div>
      </footer>
    </main>
  );
}
