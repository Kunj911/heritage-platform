"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { useUIStore } from "../../stores/ui";
import { cn } from "../../lib/utils";
import { NotificationBell } from "../ui/NotificationBell";

const NAV_ITEMS = [
  { name: "Dashboard", href: "/" },
  { name: "Feed", href: "/feed" },
  { name: "Family Tree", href: "/family/tree" },
  { name: "Members", href: "/family/members" },
  { name: "Traditions", href: "/family/traditions" },
  { name: "Stories", href: "/family/stories" },
  { name: "Recipes", href: "/family/recipes" },
  { name: "Migrations", href: "/family/migrations" },
  { name: "Festivals", href: "/heritage/festivals" },
  { name: "Heirlooms", href: "/heritage/heirlooms" },
  { name: "Businesses", href: "/heritage/businesses" },
  { name: "Timeline", href: "/heritage/events" },
  { name: "Archive", href: "/heritage/archive" },
  { name: "Albums", href: "/heritage/albums" },
  { name: "Timeline", href: "/heritage/timeline" },
  { name: "Milestones", href: "/heritage/milestones" },
  { name: "Announcements", href: "/announcements" },
  { name: "Challenges", href: "/dashboard/challenges" },
  { name: "Interviews", href: "/interviews" },
  { name: "Analytics", href: "/heritage/analytics" },
  { name: "Branches", href: "/heritage/branches" },
  { name: "Events Center", href: "/heritage/events-center" },
  { name: "Calendar", href: "/heritage/calendar" },
  { name: "Reunions", href: "/heritage/reunions" },
];

export const Header: React.FC = () => {
  const pathname = usePathname();
  const { isAuthenticated, user, logout } = useAuthStore();
  const { theme, toggleTheme, isMobileMenuOpen, setMobileMenuOpen } = useUIStore();
  const [scrolled, setScrolled] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={cn(
        "sticky top-0 z-50 w-full transition-all duration-300",
        scrolled
          ? "bg-bg/85 backdrop-blur-xl border-b border-border shadow-sm"
          : "bg-transparent"
      )}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-8 h-8 rounded-lg bg-primary text-white flex items-center justify-center text-sm font-bold font-display group-hover:scale-105 transition-transform">
            FH
          </div>
          <span className="text-lg font-bold font-display text-text tracking-tight">
            Family<span className="text-primary">Heritage</span>
          </span>
        </Link>

        {mounted && isAuthenticated && (
          <nav className="hidden md:flex items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const isActive = pathname === item.href || pathname.startsWith(item.href + "/");
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "px-3 py-2 text-sm font-medium rounded-md transition-colors",
                    isActive
                      ? "bg-primary/10 text-primary"
                      : "text-text-secondary hover:text-text hover:bg-bg-muted"
                  )}
                >
                  {item.name}
                </Link>
              );
            })}
          </nav>
        )}

        <div className="hidden md:flex items-center gap-2">
          <button
            onClick={toggleTheme}
            aria-label="Toggle theme"
            className="p-2 rounded-md text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
          >
            {theme === "light" ? (
              <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
              </svg>
            ) : (
              <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364-6.364l-.707.707M6.343 17.657l-.707.707m0-12.728l.707.707m12.728 12.728l.707-.707M12 8a4 4 0 100 8 4 4 0 000-8z" />
              </svg>
            )}
          </button>

          {mounted && isAuthenticated ? (
            <div className="flex items-center gap-3">
              <NotificationBell />
              <Link
                href="/profile"
                className="flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
              >
                <div className="w-7 h-7 rounded-full bg-primary/20 text-primary flex items-center justify-center text-xs font-bold">
                  {user?.first_name?.charAt(0) || user?.email?.charAt(0) || "U"}
                </div>
                <span>{user?.first_name || "User"}</span>
              </Link>
              <button
                onClick={logout}
                className="px-4 py-2 text-sm font-medium rounded-md border border-border text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
              >
                Logout
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                href="/login"
                className="px-4 py-2 text-sm font-medium rounded-md text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
              >
                Sign In
              </Link>
              <Link
                href="/register"
                className="px-4 py-2 text-sm font-medium rounded-md bg-primary text-white hover:bg-primary-600 transition-colors shadow-sm"
              >
                Register
              </Link>
            </div>
          )}
        </div>

        <button
          onClick={() => setMobileMenuOpen(!isMobileMenuOpen)}
          className="md:hidden p-2 rounded-md text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
          aria-label="Toggle menu"
        >
          {isMobileMenuOpen ? (
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          ) : (
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          )}
        </button>
      </div>

      {isMobileMenuOpen && (
        <div className="md:hidden border-t border-border bg-bg px-4 pt-2 pb-6 space-y-1 animate-fade-in">
          {mounted && isAuthenticated && NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMobileMenuOpen(false)}
              className={cn(
                "block px-3 py-2.5 rounded-md text-sm font-medium transition-colors",
                pathname === item.href
                  ? "bg-primary/10 text-primary"
                  : "text-text-secondary hover:text-text hover:bg-bg-muted"
              )}
            >
              {item.name}
            </Link>
          ))}
          <div className="pt-3 border-t border-border space-y-2">
            {mounted && isAuthenticated ? (
              <>
                <Link
                  href="/profile"
                  onClick={() => setMobileMenuOpen(false)}
                  className="block px-3 py-2.5 rounded-md text-sm font-medium text-text-secondary hover:text-text hover:bg-bg-muted"
                >
                  Profile
                </Link>
                <button
                  onClick={() => { logout(); setMobileMenuOpen(false); }}
                  className="w-full px-3 py-2.5 rounded-md text-sm font-medium border border-border text-text-secondary hover:text-text hover:bg-bg-muted text-left"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  href="/login"
                  onClick={() => setMobileMenuOpen(false)}
                  className="block px-3 py-2.5 rounded-md text-sm font-medium text-text-secondary hover:text-text hover:bg-bg-muted"
                >
                  Sign In
                </Link>
                <Link
                  href="/register"
                  onClick={() => setMobileMenuOpen(false)}
                  className="block px-3 py-2.5 rounded-md text-sm font-medium bg-primary text-white text-center"
                >
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
};
