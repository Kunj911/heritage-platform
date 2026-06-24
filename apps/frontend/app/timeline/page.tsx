// apps/frontend/app/timeline/page.tsx

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { useAuthStore } from "../../stores/auth";
import { heritageService } from "../../services/heritage";
import { Tabs } from "../../components/ui/Tabs";
import { Badge } from "../../components/ui/Badge";
import Link from "next/link";

export default function TimelinePage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);
  const [activeEra, setActiveEra] = useState<string>("all");

  const eras = [
    { id: "all", label: "All Eras" },
    { id: "ancient", label: "Ancient India" },
    { id: "medieval", label: "Medieval India" },
    { id: "colonial", label: "Colonial Period" },
    { id: "modern", label: "Modern India" }
  ];

  const { data: events, isLoading } = useQuery({
    queryKey: ["timelineEvents", activeEra],
    queryFn: async () => {
      // Mock historical timeline events database
      const fullTimeline = [
        {
          id: "e1",
          year: "c. 2500 BCE",
          title: "Indus Valley Civilization Peak",
          era: "ancient",
          description: "Urban development of Harappa and Mohenjo-Daro, utilizing sophisticated grid planning and brick engineering.",
          associatedAsset: { title: "Dholavira ruins", slug: "dholavira" }
        },
        {
          id: "e2",
          year: "c. 250 BCE",
          title: "Edicts of Emperor Ashoka",
          era: "ancient",
          description: "Inscriptions detailing moral laws and Buddhist principles carved on pillars and rocks across the subcontinent.",
          associatedAsset: { title: "Ashokan Pillars", slug: "ashoka-pillars" }
        },
        {
          id: "e3",
          year: "1010 CE",
          title: "Consecration of Brihadisvara Temple",
          era: "medieval",
          description: "Built by Rajaraja Chola I, representing the pinnacle of Dravidian architectural sculpture.",
          associatedAsset: { title: "Brihadisvara Temple", slug: "brihadisvara" }
        },
        {
          id: "e4",
          year: "1648 CE",
          title: "Completion of the Red Fort",
          era: "medieval",
          description: "Commissioned by Mughal emperor Shah Jahan in Old Delhi, serving as the throne of Delhi for two centuries.",
          associatedAsset: { title: "Taj Mahal", slug: "taj-mahal" }
        },
        {
          id: "e5",
          year: "1853 CE",
          title: "First Passenger Railway Network",
          era: "colonial",
          description: "Inauguration of the Bombay-Thane route line by Great Indian Peninsula Railway, starting the railway era.",
          associatedAsset: { title: "Chhatrapati Shivaji Terminal", slug: "cst-terminal" }
        },
        {
          id: "e6",
          year: "1947 CE",
          title: "Indian Independence Act",
          era: "modern",
          description: "End of British rule and partition of India, creating the independent nation state.",
          associatedAsset: { title: "Gateway of India", slug: "gateway-india" }
        }
      ];

      return activeEra === "all" ? fullTimeline : fullTimeline.filter((e) => e.era === activeEra);
    }
  });

  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Header */}
      <div className="space-y-2 text-left">
        <h1 className="text-3xl sm:text-4xl font-bold font-display text-primary dark:text-cream">
          Historical Timeline Engine
        </h1>
        <p className="text-sm sm:text-base text-charcoal/60 dark:text-cream/60 max-w-xl">
          {"Trace the chronological progression of landmarks and cultural items across the subcontinent's eras."}
        </p>
      </div>

      {/* Tabs */}
      <Tabs items={eras} activeTabId={activeEra} onChange={setActiveEra} />

      {/* Vertical Timeline Tree */}
      {isLoading ? (
        <div className="space-y-8 animate-pulse pt-4 text-left">
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="flex gap-4">
              <div className="h-6 w-16 bg-charcoal/10 rounded" />
              <div className="flex-1 space-y-2">
                <div className="h-5 w-1/3 bg-charcoal/10 rounded" />
                <div className="h-4 w-full bg-charcoal/10 rounded" />
              </div>
            </div>
          ))}
        </div>
      ) : events && events.length > 0 ? (
        <div className="relative border-l-2 border-primary/25 dark:border-cream/25 ml-4 sm:ml-24 pl-6 sm:pl-8 space-y-12 text-left pt-4">
          {events.map((event) => (
            <div key={event.id} className="relative">
              {/* Timeline circle indicator */}
              <span className="absolute -left-[31px] sm:-left-[39px] top-1.5 flex h-4 w-4 rounded-full bg-cream border-2 border-primary dark:bg-charcoal dark:border-cream z-10" />

              {/* Float year tag on larger screens */}
              <div className="sm:absolute sm:-left-32 sm:top-1 sm:w-24 text-left sm:text-right font-display font-bold text-secondary text-sm sm:text-base leading-none pb-2 sm:pb-0">
                {event.year}
              </div>

              {/* Content Panel */}
              <div className="p-5 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-3 shadow-sm hover:shadow-md transition-shadow">
                <div className="flex justify-between items-center gap-2">
                  <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream leading-tight">
                    {event.title}
                  </h3>
                  <Badge variant="neutral">{event.era}</Badge>
                </div>
                <p className="text-xs sm:text-sm text-charcoal/70 dark:text-cream/75 leading-relaxed">
                  {event.description}
                </p>
                {event.associatedAsset && (
                  <div className="pt-2 border-t border-charcoal/5 dark:border-cream/5 flex items-center justify-between text-xs">
                    <span className="text-charcoal/50 dark:text-cream/50">Associated Registry:</span>
                    <Link
                      href={`/heritage/${event.associatedAsset.slug}`}
                      className="font-semibold text-secondary hover:text-primary transition-colors"
                    >
                      {event.associatedAsset.title} →
                    </Link>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="py-10">
          <p className="text-sm text-charcoal/50">No events recorded for this era yet.</p>
        </div>
      )}
    </main>
  );
}
