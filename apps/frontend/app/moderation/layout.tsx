// apps/frontend/app/moderation/layout.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useAuthStore } from "../../stores/auth";
import { useRouter, usePathname } from "next/navigation";
import Link from "next/link";
import { Button } from "../../components/ui/Button";

interface NavigationItem {
  name: string;
  href: string;
  icon: string;
  roles: string[];
}

export default function ModerationLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, isAuthenticated, isLoading } = useAuthStore();
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  useEffect(() => {
    if (!isAuthenticated && !isLoading) {
      router.push("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-cream dark:bg-charcoal p-6">
        <div className="text-center space-y-4">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary mx-auto"></div>
          <p className="text-sm font-semibold text-charcoal/60 dark:text-cream/60">Verifying credentials...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  // Parse user roles
  const userRoles: string[] = [];
  if (user.roles) {
    user.roles.forEach((r: any) => {
      if (typeof r === "string") {
        userRoles.push(r);
      } else if (r && typeof r === "object" && r.name) {
        userRoles.push(r.name);
      }
    });
  }

  const hasAccess = userRoles.some(role => 
    ["Researcher", "Moderator", "Admin", "Platform Administrator", "SuperUser"].includes(role)
  );

  if (!hasAccess) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-cream dark:bg-charcoal p-8 min-h-[80vh] text-center max-w-lg mx-auto">
        <div className="p-4 rounded-full bg-alert/10 text-alert text-4xl mb-4">
          ⚠️
        </div>
        <h1 className="text-2xl font-bold font-display text-primary dark:text-cream mb-2">
          Access Denied
        </h1>
        <p className="text-sm text-charcoal/70 dark:text-cream/70 mb-6">
          This governance workspace is restricted to Researchers, Moderators, and Platform Administrators. Your current role is not authorized.
        </p>
        <Button onClick={() => router.push("/dashboard")} variant="primary">
          Return to Dashboard
        </Button>
      </div>
    );
  }

  const navItems: NavigationItem[] = [
    { name: "Dashboard", href: "/moderation", icon: "📊", roles: ["Researcher", "Moderator", "Admin", "Platform Administrator", "SuperUser"] },
    { name: "Review Queue", href: "/moderation/queue", icon: "📥", roles: ["Researcher", "Moderator", "Admin", "Platform Administrator", "SuperUser"] },
    { name: "My Reviews", href: "/moderation/reviews", icon: "✍️", roles: ["Researcher", "Moderator", "Admin", "Platform Administrator", "SuperUser"] },
    { name: "Verifications", href: "/moderation/verifications", icon: "🔍", roles: ["Researcher", "Admin", "Platform Administrator", "SuperUser"] },
    { name: "Publication Controls", href: "/moderation/publications", icon: "🚀", roles: ["Admin", "Platform Administrator", "SuperUser"] },
    { name: "Audit Trail", href: "/moderation/audit", icon: "🛡️", roles: ["Admin", "Platform Administrator", "SuperUser"] },
  ];

  const filteredNavItems = navItems.filter(item => 
    item.roles.some(role => userRoles.includes(role))
  );

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-cream dark:bg-charcoal text-charcoal dark:text-cream">
      {/* Mobile Header */}
      <div className="lg:hidden flex items-center justify-between px-6 py-4 border-b border-charcoal/10 dark:border-cream/10 bg-cream/75 dark:bg-charcoal/75 backdrop-blur-md sticky top-0 z-30">
        <div className="flex items-center gap-2">
          <span className="text-lg font-bold font-display text-primary dark:text-cream">Governance Portal</span>
        </div>
        <button
          onClick={() => setIsSidebarOpen(!isSidebarOpen)}
          aria-expanded={isSidebarOpen}
          aria-label="Toggle navigation menu"
          className="p-1.5 rounded-md border border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream hover:bg-charcoal/5 dark:hover:bg-cream/5 focus:outline-none"
        >
          {isSidebarOpen ? "✕" : "☰"}
        </button>
      </div>

      {/* Sidebar Navigation */}
      <aside
        id="moderation-sidebar"
        className={`w-full lg:w-64 border-r border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal p-6 flex flex-col shrink-0 transition-transform z-20 ${
          isSidebarOpen ? "block" : "hidden lg:flex"
        }`}
      >
        <div className="mb-8 hidden lg:block">
          <span className="text-xl font-bold font-display text-primary dark:text-cream block">
            Governance Portal
          </span>
          <span className="text-[10px] font-bold uppercase tracking-wider text-charcoal/40 dark:text-cream/40 block mt-1">
            BHARAT HERITAGE REGISTRY
          </span>
        </div>

        {/* User Badge Info */}
        <div className="p-4 rounded-lg bg-primary/5 border border-primary/10 mb-6 text-left">
          <span className="text-xs text-charcoal/50 dark:text-cream/50 block font-semibold">Logged In As:</span>
          <span className="text-sm font-bold truncate block">{user.email}</span>
          <div className="flex flex-wrap gap-1 mt-2">
            {userRoles.map((role) => (
              <span key={role} className="px-1.5 py-0.5 rounded text-[8px] font-bold uppercase bg-primary/10 border border-primary/20 text-primary dark:text-cream">
                {role}
              </span>
            ))}
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 space-y-1.5 text-left" aria-label="Governance Navigation">
          {filteredNavItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setIsSidebarOpen(false)}
                className={`flex items-center gap-3 px-4.5 py-3 rounded-md text-sm font-semibold transition-all focus:outline-none focus:ring-2 focus:ring-secondary/50 ${
                  isActive
                    ? "bg-primary text-cream shadow-md"
                    : "hover:bg-charcoal/5 dark:hover:bg-cream/5 text-charcoal/80 dark:text-cream/80"
                }`}
              >
                <span className="text-base">{item.icon}</span>
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>

        {/* Footer actions */}
        <div className="pt-6 border-t border-charcoal/10 dark:border-cream/10 mt-6 space-y-2">
          <Link href="/dashboard" className="block w-full">
            <Button variant="outline" size="sm" className="w-full text-xs font-semibold py-2">
              ⏪ Return to Registry
            </Button>
          </Link>
        </div>
      </aside>

      {/* Main Content Pane */}
      <div className="flex-1 overflow-x-hidden min-h-screen flex flex-col">
        {children}
      </div>
    </div>
  );
}
