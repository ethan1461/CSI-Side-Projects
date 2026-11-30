"use client";

import { useState, FormEvent } from "react";
import Link from "next/link";
import { Navigation, Footer, FloatingCTA, Reveal, Eyebrow } from "@/components/shared";

const OMS_URL = process.env.NEXT_PUBLIC_OMS_URL || "";
const OMS_EMBED = process.env.NEXT_PUBLIC_OMS_EMBED === "true";

function BookingForm() {
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      setSubmitted(true);
    }, 1500);
  };

  if (submitted) {
    return (
      <div className="bg-white border border-[#EEF3F6] p-10 lg:p-14 text-center">
        <div className="w-14 h-14 bg-[#0088B3]/10 flex items-center justify-center mx-auto mb-6">
          <svg className="w-7 h-7 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="20 6 9 17 4 12" />
          </svg>
        </div>
        <h2 className="font-display text-2xl font-700 text-[#071A2E] tracking-[-0.03em] mb-3">
          Request received.
        </h2>
        <p className="text-[#5A646E] text-sm mb-2">
          A member of our team will reach out within the hour.
        </p>
        <p className="font-serif italic text-sm text-[#5A646E] mb-8">
          Need it sooner? Call us directly.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <a
            href="tel:+18662872583"
            className="inline-flex items-center justify-center gap-2 bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors"
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
            </svg>
            866.287.2583
          </a>
          <Link
            href="/"
            className="inline-flex items-center justify-center gap-2 border border-[#071A2E]/10 text-[#071A2E] px-7 py-3.5 font-semibold text-sm hover:border-[#071A2E]/20 transition-colors"
          >
            Back to home
          </Link>
        </div>
      </div>
    );
  }

  const inputClass =
    "w-full border border-[#EEF3F6] bg-white px-4 py-3 text-sm text-[#0A0F14] placeholder:text-[#8A939C] focus:outline-none focus:border-[#0088B3] transition-colors";
  const labelClass = "block text-xs font-medium text-[#071A2E] mb-1.5 tracking-[-0.01em]";

  return (
    <form onSubmit={handleSubmit} className="bg-white border border-[#EEF3F6]">
      {/* Your Information */}
      <div className="p-8 lg:p-10 border-b border-[#EEF3F6]">
        <Eyebrow className="mb-4">Your Information</Eyebrow>
        <div className="grid sm:grid-cols-2 gap-5">
          <div>
            <label className={labelClass}>Full Name</label>
            <input
              type="text"
              name="name"
              required
              placeholder="Jane Smith"
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>Funeral Home / Company</label>
            <input
              type="text"
              name="company"
              required
              placeholder="Smith & Sons Funeral Home"
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>Email</label>
            <input
              type="email"
              name="email"
              required
              placeholder="jane@smithfuneralhome.com"
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>Phone</label>
            <input
              type="tel"
              name="phone"
              required
              placeholder="(555) 123-4567"
              className={inputClass}
            />
          </div>
        </div>
      </div>

      {/* Shipment Details */}
      <div className="p-8 lg:p-10 border-b border-[#EEF3F6]">
        <Eyebrow className="mb-4">Shipment Details</Eyebrow>
        <div className="grid sm:grid-cols-2 gap-5">
          <div>
            <label className={labelClass}>Service Type</label>
            <select name="serviceType" required className={inputClass}>
              <option value="">Select service</option>
              <option value="domestic">Domestic</option>
              <option value="international">International</option>
              <option value="cremated">Cremated Remains</option>
            </select>
          </div>
          <div>
            <label className={labelClass}>Urgency</label>
            <select name="urgency" required className={inputClass}>
              <option value="">Select urgency</option>
              <option value="standard">Standard</option>
              <option value="priority">Priority</option>
              <option value="emergency">Emergency</option>
            </select>
          </div>
          <div>
            <label className={labelClass}>Origin (City, State)</label>
            <input
              type="text"
              name="origin"
              required
              placeholder="Miami, FL"
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>Destination (City, Country)</label>
            <input
              type="text"
              name="destination"
              required
              placeholder="Bogota, Colombia"
              className={inputClass}
            />
          </div>
          <div className="sm:col-span-2">
            <label className={labelClass}>Additional Notes</label>
            <textarea
              name="notes"
              rows={3}
              placeholder="Any details that will help us prepare your shipment."
              className={inputClass + " resize-none"}
            />
          </div>
        </div>
      </div>

      {/* Submit */}
      <div className="p-8 lg:p-10">
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors disabled:opacity-60 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Submitting...
            </>
          ) : (
            <>
              Submit Booking Request
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </>
          )}
        </button>
      </div>
    </form>
  );
}

function EmbedView() {
  return (
    <div className="bg-white border border-[#EEF3F6] overflow-hidden">
      <iframe
        src={OMS_URL}
        className="w-full border-0"
        style={{ minHeight: "800px" }}
        title="Book a Shipment"
      />
    </div>
  );
}

function RedirectView() {
  return (
    <div className="bg-white border border-[#EEF3F6] p-10 lg:p-14 text-center">
      <h2 className="font-display text-2xl font-700 text-[#071A2E] tracking-[-0.03em] mb-3">
        Book through our portal.
      </h2>
      <p className="text-[#5A646E] text-sm mb-8 max-w-md mx-auto">
        Track shipments, manage documents, and communicate with your team — all in one place.
      </p>
      <a
        href={OMS_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center justify-center gap-2 bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors"
      >
        Open Booking Portal
        <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
          <polyline points="15 3 21 3 21 9" />
          <line x1="10" y1="14" x2="21" y2="3" />
        </svg>
      </a>
      <div className="mt-10 grid sm:grid-cols-3 gap-6 pt-10 border-t border-[#EEF3F6]">
        {[
          { title: "Real-time tracking", desc: "Follow your shipment from pickup to delivery." },
          { title: "Document management", desc: "Upload and access all paperwork in one place." },
          { title: "Direct communication", desc: "Message your CSI coordinator at any time." },
        ].map((item) => (
          <div key={item.title} className="text-left">
            <h4 className="text-sm font-semibold text-[#071A2E] mb-1">{item.title}</h4>
            <p className="text-xs text-[#5A646E]">{item.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function BookPage() {
  const mode: "form" | "embed" | "redirect" = OMS_URL
    ? OMS_EMBED
      ? "embed"
      : "redirect"
    : "form";

  return (
    <main className="min-h-screen bg-[#F5F2EC]">
      <Navigation />

      <section className="pt-28 lg:pt-36 pb-16 lg:pb-24">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="mb-10">
              <Eyebrow className="mb-4">Book a Shipment</Eyebrow>
              <h1 className="font-display text-3xl sm:text-4xl font-800 text-[#071A2E] tracking-[-0.035em] mb-3">
                {mode === "form"
                  ? "Start your shipment."
                  : mode === "embed"
                    ? "Book online."
                    : "Access the portal."}
              </h1>
              <p className="font-serif italic text-lg text-[#5A646E]">
                {mode === "form"
                  ? "Fill out the details below and we'll handle the rest."
                  : "Manage your shipments in one place."}
              </p>
            </div>
          </Reveal>

          <Reveal delay={0.15}>
            {mode === "form" && <BookingForm />}
            {mode === "embed" && <EmbedView />}
            {mode === "redirect" && <RedirectView />}
          </Reveal>

          {/* Trust indicators */}
          <Reveal delay={0.3}>
            <div className="mt-10 flex flex-wrap justify-center gap-x-8 gap-y-3">
              {[
                { label: "No booking fees", icon: "M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" },
                { label: "24/7 support", icon: "M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" },
                { label: "Secure & private", icon: "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" },
              ].map((item) => (
                <span key={item.label} className="flex items-center gap-2 text-xs text-[#5A646E]">
                  <svg className="w-3.5 h-3.5 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d={item.icon} />
                  </svg>
                  {item.label}
                </span>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      <Footer />
      <FloatingCTA />
    </main>
  );
}
