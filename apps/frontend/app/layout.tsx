import type { Metadata } from "next";
import "../styles/globals.css";
import Providers from "./providers";
import { Header } from "../components/layout/Header";
import { Footer } from "../components/layout/Footer";
import { ToastContainer } from "../components/ui/Toast";
import ParticleCursor from "../components/ui/ParticleCursor";
import { QuickContributionFAB } from "../components/mobile/QuickContributionCenter";
import { MobileBottomNav } from "../components/mobile/MobileBottomNav";

export const metadata: Metadata = {
  title: "Family Heritage",
  description: "Preserve your family's unique history, traditions, stories, and cultural legacy for generations to come.",
  manifest: "/manifest.json",
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "Heritage",
  },
  icons: {
    icon: "/icons/icon-192x192.svg",
    apple: [
      { url: "/icons/icon-192x192.svg", sizes: "192x192", type: "image/svg+xml" },
    ],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <meta name="theme-color" content="#0f172a" />
        <meta name="mobile-web-app-capable" content="yes" />
        <meta name="application-name" content="Heritage" />
      </head>
      <body className="min-h-screen flex flex-col bg-bg text-text antialiased">
        <Providers>
          <ParticleCursor />
          <Header />
          <main className="flex-1 w-full">
            {children}
          </main>
          <Footer />
          <MobileBottomNav />
          <QuickContributionFAB />
          <ToastContainer />
        </Providers>
      </body>
    </html>
  );
}
