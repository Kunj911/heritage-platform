import React from "react";
import Link from "next/link";

export const Footer: React.FC = () => {
  return (
    <footer className="w-full border-t border-border bg-bg-muted/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="md:col-span-2 space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-primary text-white flex items-center justify-center text-sm font-bold font-display">
                FH
              </div>
              <span className="text-lg font-bold font-display text-text tracking-tight">
                Family<span className="text-primary">Heritage</span>
              </span>
            </div>
            <p className="text-sm text-text-secondary leading-relaxed max-w-md">
              A living archive preserving your family&apos;s unique history, traditions, and cultural legacy for generations to come. Document stories, track migrations, and celebrate your heritage.
            </p>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-text-muted">Family</h4>
            <div className="flex flex-col gap-2">
              <Link href="/family/tree" className="text-sm text-text-secondary hover:text-text transition-colors">Family Tree</Link>
              <Link href="/family/traditions" className="text-sm text-text-secondary hover:text-text transition-colors">Traditions</Link>
              <Link href="/family/stories" className="text-sm text-text-secondary hover:text-text transition-colors">Stories</Link>
              <Link href="/family/recipes" className="text-sm text-text-secondary hover:text-text transition-colors">Recipes</Link>
              <Link href="/family/migrations" className="text-sm text-text-secondary hover:text-text transition-colors">Migrations</Link>
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-text-muted">Connect</h4>
            <div className="flex flex-col gap-2">
              <Link href="/register" className="text-sm text-text-secondary hover:text-text transition-colors">Join Network</Link>
              <Link href="/login" className="text-sm text-text-secondary hover:text-text transition-colors">Sign In</Link>
              <Link href="/dashboard" className="text-sm text-text-secondary hover:text-text transition-colors">Dashboard</Link>
            </div>
          </div>
        </div>

        <div className="mt-10 pt-6 border-t border-border flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-xs text-text-muted">
            &copy; {new Date().getFullYear()} Family Heritage. All rights reserved.
          </p>
          <p className="text-xs text-text-muted">
            Preserving Families &middot; Protecting Heritage &middot; Connecting Generations
          </p>
        </div>
      </div>
    </footer>
  );
};
