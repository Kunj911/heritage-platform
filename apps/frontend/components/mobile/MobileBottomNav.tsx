"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const BOTTOM_NAV_ITEMS = [
  { label: "Home", href: "/", icon: "⌂" },
  { label: "Feed", href: "/feed", icon: "≡" },
  { label: "Tree", href: "/family/tree", icon: "⊞" },
  { label: "Members", href: "/family/members", icon: "⊕" },
  { label: "Add", href: "/dashboard/contributions/new?quick=true", icon: "+" },
];

export function MobileBottomNav() {
  const pathname = usePathname();

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 bg-bg/95 backdrop-blur-lg border-t border-border md:hidden safe-area-bottom">
      <div className="flex items-center justify-around h-14">
        {BOTTOM_NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex flex-col items-center justify-center gap-0.5 px-3 py-1 rounded-lg transition-colors ${
                isActive ? "text-primary" : "text-text-muted hover:text-text-secondary"
              }`}
            >
              <span className="text-lg font-bold">{item.icon}</span>
              <span className="text-[9px] font-medium uppercase tracking-wider">{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
