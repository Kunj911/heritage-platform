// apps/frontend/app/error.tsx

"use client";

import { useEffect } from "react";
import { Button } from "../components/ui/Button";

interface ErrorProps {
  error: Error & { digest?: string };
  reset: () => void;
}

export default function ErrorBoundary({ error, reset }: ErrorProps) {
  useEffect(() => {
    console.error("Uncaught application error:", error);
  }, [error]);

  return (
    <main className="flex-1 flex flex-col items-center justify-center p-6 text-center space-y-6 min-h-[70vh]">
      <div className="p-4 rounded-full bg-alert/10 text-alert">
        <svg
          className="h-10 w-10"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth="1.5"
            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
          />
        </svg>
      </div>

      <div className="space-y-2 max-w-md">
        <h1 className="text-2xl font-bold text-primary dark:text-cream">Something went wrong!</h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 leading-relaxed">
          An unexpected error occurred in the browser workspace. This may be due to connection issues with local dockerized containers.
        </p>
      </div>

      <div className="flex gap-4">
        <Button onClick={reset} variant="primary">
          Try Again
        </Button>
        <Button onClick={() => window.location.reload()} variant="outline">
          Reload Page
        </Button>
      </div>
    </main>
  );
}
