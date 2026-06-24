// apps/frontend/app/not-found.tsx

"use client";

import Link from "next/link";
import { Button } from "../components/ui/Button";

export default function NotFound() {
  return (
    <main className="flex-1 flex flex-col items-center justify-center p-6 text-center space-y-6 min-h-[70vh]">
      <div className="p-4 rounded-full bg-primary/10 text-primary dark:text-cream">
        <span className="text-5xl font-display font-bold">404</span>
      </div>

      <div className="space-y-2 max-w-sm">
        <h1 className="text-2xl font-bold text-primary dark:text-cream">Page Not Found</h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 leading-relaxed">
          The heritage archive, timeline event, or search page you are looking for does not exist or has been relocated.
        </p>
      </div>

      <div className="flex gap-4">
        <Link href="/">
          <Button variant="primary">Return Home</Button>
        </Link>
        <Link href="/explore">
          <Button variant="outline">Browse Registry</Button>
        </Link>
      </div>
    </main>
  );
}
