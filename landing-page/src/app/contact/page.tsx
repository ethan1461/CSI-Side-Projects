"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Navigation,
  Footer,
  FloatingCTA,
  Reveal,
  Eyebrow,
} from "@/components/shared";

function ContactForm() {
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      setSubmitted(true);
    }, 1500);
  };

  if (submitted) {
    return (
      <div className="bg-[#F5F2EC] p-8 lg:p-10 text-center">
        <div className="w-12 h-12 bg-[#0088B3] flex items-center justify-center mx-auto mb-4">
          <svg className="w-6 h-6 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="20 6 9 17 4 12" />
          </svg>
        </div>
        <h3 className="font-display text-xl font-700 text-[#071A2E] tracking-[-0.02em] mb-2">
          Message received.
        </h3>
        <p className="text-sm text-[#5A646E]">
          A member of our team will be in touch within one business day.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="grid sm:grid-cols-2 gap-5">
        <div>
          <label className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E] mb-1.5 block">
            Name
          </label>
          <input
            type="text"
            required
            className="w-full border border-[#EEF3F6] px-4 py-3 text-sm text-[#0A0F14] focus:outline-none focus:border-[#0088B3] transition-colors bg-white"
            placeholder="Full name"
          />
        </div>
        <div>
          <label className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E] mb-1.5 block">
            Company
          </label>
          <input
            type="text"
            className="w-full border border-[#EEF3F6] px-4 py-3 text-sm text-[#0A0F14] focus:outline-none focus:border-[#0088B3] transition-colors bg-white"
            placeholder="Funeral home or organization"
          />
        </div>
      </div>

      <div className="grid sm:grid-cols-2 gap-5">
        <div>
          <label className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E] mb-1.5 block">
            Email
          </label>
          <input
            type="email"
            required
            className="w-full border border-[#EEF3F6] px-4 py-3 text-sm text-[#0A0F14] focus:outline-none focus:border-[#0088B3] transition-colors bg-white"
            placeholder="you@example.com"
          />
        </div>
        <div>
          <label className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E] mb-1.5 block">
            Phone
          </label>
          <input
            type="tel"
            className="w-full border border-[#EEF3F6] px-4 py-3 text-sm text-[#0A0F14] focus:outline-none focus:border-[#0088B3] transition-colors bg-white"
            placeholder="(555) 555-5555"
          />
        </div>
      </div>

      <div>
        <label className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E] mb-1.5 block">
          Message
        </label>
        <textarea
          required
          rows={5}
          className="w-full border border-[#EEF3F6] px-4 py-3 text-sm text-[#0A0F14] focus:outline-none focus:border-[#0088B3] transition-colors bg-white resize-none"
          placeholder="How can we help?"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-[#0088B3] text-white px-7 py-3.5 font-bold text-sm hover:bg-[#007BC0] transition-colors disabled:opacity-60 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        {loading ? (
          <>
            <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" strokeDasharray="60" strokeDashoffset="20" />
            </svg>
            Sending...
          </>
        ) : (
          <>
            Send Message
            <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </>
        )}
      </button>
    </form>
  );
}

export default function ContactPage() {
  return (
    <main className="min-h-screen">
      <Navigation />

      {/* Hero */}
      <section className="bg-[#071A2E] pt-28 pb-20 lg:pt-36 lg:pb-28">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <Eyebrow className="text-[#E3B341] mb-4">Contact</Eyebrow>
          </Reveal>
          <Reveal delay={0.1}>
            <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-800 text-white tracking-[-0.035em] leading-[0.95] mb-6">
              Get in touch.
            </h1>
          </Reveal>
          <Reveal delay={0.2}>
            <p className="font-serif italic text-lg text-[#8FD3E8] max-w-lg">
              A live person answers. Always.
            </p>
          </Reveal>
        </div>
      </section>

      {/* Contact Content */}
      <section className="bg-white section-pad">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-5 gap-12 lg:gap-20">
            {/* Left: Contact Info */}
            <div className="lg:col-span-2">
              <Reveal>
                <div className="space-y-8">
                  <div>
                    <Eyebrow className="mb-4">Reach Us Directly</Eyebrow>
                    <p className="text-[#5A646E] text-sm leading-relaxed mb-6">
                      For immediate assistance or to book a shipment, call us any
                      time. For general inquiries, use the form or send an email.
                    </p>
                  </div>

                  <div className="space-y-5">
                    <a
                      href="tel:+18662872583"
                      className="flex items-start gap-3 group"
                    >
                      <div className="w-9 h-9 bg-[#EEF3F6] flex items-center justify-center shrink-0 group-hover:bg-[#0088B3] transition-colors">
                        <svg className="w-4 h-4 text-[#0088B3] group-hover:text-white transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-display font-700 text-sm text-[#071A2E] block">
                          866.287.2583
                        </span>
                        <span className="text-xs text-[#5A646E]">Toll-free &middot; 24/7/365</span>
                      </div>
                    </a>

                    <a
                      href="mailto:bookings@cargosalesintl.com"
                      className="flex items-start gap-3 group"
                    >
                      <div className="w-9 h-9 bg-[#EEF3F6] flex items-center justify-center shrink-0 group-hover:bg-[#0088B3] transition-colors">
                        <svg className="w-4 h-4 text-[#0088B3] group-hover:text-white transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
                          <polyline points="22,6 12,13 2,6" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-display font-700 text-sm text-[#071A2E] block">
                          bookings@cargosalesintl.com
                        </span>
                        <span className="text-xs text-[#5A646E]">Email us anytime</span>
                      </div>
                    </a>

                    <div className="flex items-start gap-3">
                      <div className="w-9 h-9 bg-[#EEF3F6] flex items-center justify-center shrink-0">
                        <svg className="w-4 h-4 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-display font-700 text-sm text-[#071A2E] block">
                          Fax: 305.599.9218
                        </span>
                        <span className="text-xs text-[#5A646E]">Documents and paperwork</span>
                      </div>
                    </div>

                    <div className="flex items-start gap-3">
                      <div className="w-9 h-9 bg-[#EEF3F6] flex items-center justify-center shrink-0">
                        <svg className="w-4 h-4 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                          <circle cx="12" cy="10" r="3" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-display font-700 text-sm text-[#071A2E] block">
                          Doral, Florida
                        </span>
                        <span className="text-xs text-[#5A646E]">
                          8200 NW 41st St, Suite 200<br />
                          Doral, FL 33166
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="pt-6 border-t border-[#EEF3F6]">
                    <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] block mb-3">
                      Languages
                    </span>
                    <div className="flex gap-3">
                      {["English", "Spanish", "Portuguese"].map((lang) => (
                        <span
                          key={lang}
                          className="font-mono text-xs tracking-[0.08em] text-[#5A646E] border border-[#EEF3F6] px-3 py-1.5"
                        >
                          {lang}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </Reveal>
            </div>

            {/* Right: Form */}
            <div className="lg:col-span-3">
              <Reveal delay={0.15}>
                <div className="bg-[#EEF3F6] p-6 sm:p-8 lg:p-10">
                  <h2 className="font-display text-xl font-700 text-[#071A2E] tracking-[-0.02em] mb-6">
                    Send us a message
                  </h2>
                  <ContactForm />
                </div>
              </Reveal>
            </div>
          </div>
        </div>
      </section>

      {/* Trust Strip */}
      <section className="bg-[#F5F2EC] py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Reveal>
            <div className="flex flex-wrap justify-center gap-x-10 gap-y-4">
              {[
                "IATA Certified",
                "No Booking Fees",
                "24/7 Live Support",
                "100% Female Owned",
                "26 Years in Business",
              ].map((item) => (
                <span
                  key={item}
                  className="font-mono text-xs uppercase tracking-[0.14em] text-[#5A646E]"
                >
                  {item}
                </span>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-white section-pad">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <Reveal>
            <h2 className="font-display text-3xl sm:text-4xl font-700 text-[#071A2E] tracking-[-0.03em] mb-4">
              Ready to ship?
            </h2>
            <p className="font-serif italic text-lg text-[#5A646E] mb-8">
              Skip the form. Book directly.
            </p>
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
          </Reveal>
        </div>
      </section>

      <Footer />
      <FloatingCTA />
    </main>
  );
}
