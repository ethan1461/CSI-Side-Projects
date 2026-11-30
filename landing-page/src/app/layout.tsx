import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Cargo Sales International | Human Remains Air Transport",
  description:
    "Your first call for reliable human remains transport. 150,000+ cases shipped, 8 U.S. gateways, 24/7 live support. No booking fees. Trusted by funeral homes nationwide for 26 years.",
  keywords: [
    "human remains shipping",
    "funeral home logistics",
    "repatriation services",
    "international shipping",
    "cremated remains transport",
    "mortuary transport",
    "air freight human remains",
  ],
  openGraph: {
    title: "Cargo Sales International | Human Remains Air Transport",
    description:
      "Your first call for reliable human remains transport. 150,000+ cases shipped. No booking fees. 24/7 live support.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="scroll-smooth">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800&family=Newsreader:ital,wght@0,300;0,400;1,300;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="antialiased">{children}</body>
    </html>
  );
}
