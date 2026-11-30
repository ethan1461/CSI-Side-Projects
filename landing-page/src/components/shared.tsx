"use client";

import { useState, useEffect, useRef } from "react";
import Image from "next/image";
import Link from "next/link";

export function useScrollReveal() {
  const ref = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) setVisible(true);
      },
      { threshold: 0.15 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  return { ref, visible };
}

export function Reveal({
  children,
  className = "",
  delay = 0,
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
}) {
  const { ref, visible } = useScrollReveal();

  return (
    <div
      ref={ref}
      className={className}
      style={{
        opacity: visible ? 1 : 0,
        transform: visible ? "translateY(0)" : "translateY(22px)",
        transition: `opacity 0.8s ease-out ${delay}s, transform 0.8s ease-out ${delay}s`,
      }}
    >
      {children}
    </div>
  );
}

export function Eyebrow({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <span
      className={`inline-block font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] ${className}`}
    >
      {children}
    </span>
  );
}

export function Navigation() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [servicesOpen, setServicesOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? "bg-white/95 backdrop-blur-md shadow-sm"
          : "bg-transparent"
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16 lg:h-20">
          <Link href="/" className="flex items-center">
            <img
              src="/logos/csi-horizontal-color.svg"
              alt="Cargo Sales International"
              className="h-9 lg:h-10 w-auto"
            />
          </Link>

          <div className="hidden md:flex items-center gap-8">
            <Link
              href="/"
              className="text-sm font-medium text-[#0A0F14] hover:text-[#0088B3] transition-colors tracking-[-0.01em]"
            >
              Home
            </Link>

            <div
              className="relative"
              onMouseEnter={() => setServicesOpen(true)}
              onMouseLeave={() => setServicesOpen(false)}
            >
              <div className="pt-2 -mt-2 pb-2 -mb-2">
                <Link
                  href="/services"
                  className="flex items-center gap-1 text-sm font-medium text-[#0A0F14] hover:text-[#0088B3] transition-colors tracking-[-0.01em]"
                >
                  Services
                  <svg
                    className={`w-3.5 h-3.5 transition-transform duration-200 ${servicesOpen ? "rotate-180" : ""}`}
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                  >
                    <polyline points="6 9 12 15 18 9" />
                  </svg>
                </Link>
              </div>

              {servicesOpen && (
                <div className="absolute top-full left-0 pt-1">
                  <div className="w-56 bg-white rounded-lg shadow-lg border border-[#EEF3F6] py-1">
                    <Link
                      href="/services"
                      className="block px-4 py-2.5 text-sm text-[#0A0F14] hover:bg-[#EEF3F6] hover:text-[#0088B3] transition-colors"
                    >
                      All Services
                    </Link>
                    <Link
                      href="/services/domestic"
                      className="block px-4 py-2.5 text-sm text-[#0A0F14] hover:bg-[#EEF3F6] hover:text-[#0088B3] transition-colors"
                    >
                      Domestic Shipping
                    </Link>
                    <Link
                      href="/services/international"
                      className="block px-4 py-2.5 text-sm text-[#0A0F14] hover:bg-[#EEF3F6] hover:text-[#0088B3] transition-colors"
                    >
                      International Repatriation
                    </Link>
                  </div>
                </div>
              )}
            </div>

            <Link
              href="/about"
              className="text-sm font-medium text-[#0A0F14] hover:text-[#0088B3] transition-colors tracking-[-0.01em]"
            >
              About
            </Link>

            <Link
              href="/contact"
              className="text-sm font-medium text-[#0A0F14] hover:text-[#0088B3] transition-colors tracking-[-0.01em]"
            >
              Contact
            </Link>
          </div>

          <div className="hidden md:flex items-center gap-4">
            <a
              href="tel:+18662872583"
              className="font-mono text-xs tracking-[0.08em] text-[#5A646E] hover:text-[#0088B3] transition-colors"
            >
              866.287.2583
            </a>
            <Link
              href="/book"
              className="bg-[#0088B3] text-white px-5 py-2.5 text-sm font-semibold hover:bg-[#007BC0] transition-colors"
            >
              Book a Shipment
            </Link>
          </div>

          <button
            className="md:hidden p-2 text-[#0A0F14]"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Toggle menu"
          >
            {mobileOpen ? (
              <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            ) : (
              <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="3" y1="6" x2="21" y2="6" />
                <line x1="3" y1="12" x2="21" y2="12" />
                <line x1="3" y1="18" x2="21" y2="18" />
              </svg>
            )}
          </button>
        </div>

        {mobileOpen && (
          <div className="md:hidden py-6 border-t border-[#EEF3F6]">
            <div className="flex flex-col gap-1">
              {[
                { href: "/", label: "Home" },
                { href: "/services", label: "Services" },
                { href: "/services/domestic", label: "Domestic Shipping", indent: true },
                { href: "/services/international", label: "International Repatriation", indent: true },
                { href: "/about", label: "About" },
                { href: "/contact", label: "Contact" },
              ].map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`py-2.5 text-sm font-medium transition-colors ${
                    item.indent
                      ? "pl-6 text-[#5A646E] hover:text-[#0088B3]"
                      : "text-[#0A0F14] hover:text-[#0088B3]"
                  }`}
                  onClick={() => setMobileOpen(false)}
                >
                  {item.label}
                </Link>
              ))}
              <div className="mt-4 pt-4 border-t border-[#EEF3F6] flex flex-col gap-3">
                <a
                  href="tel:+18662872583"
                  className="font-mono text-xs tracking-[0.08em] text-[#5A646E]"
                >
                  866.287.2583
                </a>
                <Link
                  href="/book"
                  className="bg-[#0088B3] text-white px-5 py-3 text-sm font-semibold text-center hover:bg-[#007BC0] transition-colors"
                  onClick={() => setMobileOpen(false)}
                >
                  Book a Shipment
                </Link>
              </div>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}

export function Footer() {
  return (
    <footer className="bg-[#071A2E] text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 lg:py-20">
        <div className="grid md:grid-cols-12 gap-12 lg:gap-16 mb-16">
          <div className="md:col-span-5">
            <img
              src="/logos/csi-horizontal-white.svg"
              alt="Cargo Sales International"
              className="h-9 w-auto mb-6"
            />
            <p className="text-[#8FD3E8]/70 text-sm leading-relaxed mb-8 max-w-sm">
              Your first call for reliable human remains transport.
              Serving the funeral care industry for 26 years.
            </p>
            <div className="space-y-3">
              <a
                href="tel:+18662872583"
                className="flex items-center gap-3 text-white/80 hover:text-white transition-colors text-sm"
              >
                <svg className="w-4 h-4 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
                </svg>
                866.287.2583
              </a>
              <a
                href="mailto:bookings@cargosalesintl.com"
                className="flex items-center gap-3 text-white/80 hover:text-white transition-colors text-sm"
              >
                <svg className="w-4 h-4 text-[#0088B3]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
                  <polyline points="22,6 12,13 2,6" />
                </svg>
                bookings@cargosalesintl.com
              </a>
              <div className="flex items-start gap-3 text-white/60 text-sm">
                <svg className="w-4 h-4 text-[#0088B3] mt-0.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                  <circle cx="12" cy="10" r="3" />
                </svg>
                8200 NW 41st St, Suite 200<br />
                Doral, FL 33166
              </div>
            </div>
          </div>

          <div className="md:col-span-3">
            <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] mb-4 block">
              Company
            </span>
            <ul className="space-y-3">
              {[
                { href: "/", label: "Home" },
                { href: "/about", label: "About" },
                { href: "/contact", label: "Contact" },
                { href: "/book", label: "Book a Shipment" },
              ].map((item) => (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className="text-sm text-white/60 hover:text-white transition-colors"
                  >
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          <div className="md:col-span-4">
            <span className="font-mono text-xs uppercase tracking-[0.14em] text-[#0088B3] mb-4 block">
              Services
            </span>
            <ul className="space-y-3">
              {[
                { href: "/services", label: "All Services" },
                { href: "/services/domestic", label: "Domestic Shipping" },
                { href: "/services/international", label: "International Repatriation" },
              ].map((item) => (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className="text-sm text-white/60 hover:text-white transition-colors"
                  >
                    {item.label}
                  </Link>
                </li>
              ))}
              <li className="text-sm text-white/40">Consular Paperwork</li>
              <li className="text-sm text-white/40">Customs Clearance</li>
              <li className="text-sm text-white/40">Local Pick-ups & Deliveries</li>
            </ul>
          </div>
        </div>

        <div className="pt-8 border-t border-white/10 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-white/40 text-xs">
            &copy; {new Date().getFullYear()} Cargo Sales International. All rights reserved.
          </p>
          <div className="flex items-center gap-2 text-xs">
            <span className="w-1.5 h-1.5 bg-green-400 rounded-full" />
            <span className="text-white/50">Available 24/7/365</span>
          </div>
        </div>
      </div>
    </footer>
  );
}

export function FloatingCTA() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > 500);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <div
      className={`fixed bottom-6 right-6 z-50 transition-all duration-300 ${
        visible ? "translate-y-0 opacity-100" : "translate-y-16 opacity-0"
      }`}
    >
      <Link
        href="/book"
        className="flex items-center gap-2 bg-[#0088B3] text-white px-5 py-3.5 text-sm font-semibold shadow-lg hover:bg-[#007BC0] transition-colors"
      >
        Book a Shipment
        <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <line x1="5" y1="12" x2="19" y2="12" />
          <polyline points="12 5 19 12 12 19" />
        </svg>
      </Link>
    </div>
  );
}

export { PlaneIntroAnimation } from "./PlaneIntro";
