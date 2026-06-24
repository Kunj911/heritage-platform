"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyStory } from "../../../types";

const STORY_TYPES = ["all", "oral_history", "written", "legend", "personal", "historical", "other"];

export default function FamilyStories() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [expanded, setExpanded] = useState<string | null>(null);
  const [stories, setStories] = useState<FamilyStory[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then((fams) => {
      setFamilies(fams);
      if (fams.length > 0) setActiveFamilyId(fams[0].id);
    }).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!activeFamilyId) return;
    setLoading(true);
    const storyType = filter === "all" ? undefined : filter;
    familyService.getStories(activeFamilyId, storyType)
      .then(setStories)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, filter]);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold font-display text-text">Family Stories</h1>
              <p className="text-text-secondary mt-1">
                {families[0]?.name ? `Oral histories and narratives from the ${families[0].name}` : "Family stories"}
              </p>
            </div>
          </div>
        </div>

        <div className="flex gap-2 mb-8 flex-wrap">
          {STORY_TYPES.map((t) => (
            <button
              key={t}
              onClick={() => setFilter(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                filter === t
                  ? "bg-primary text-white"
                  : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {t.replace("_", " ")}
            </button>
          ))}
        </div>

        {stories.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No stories found.</div>
        ) : (
          <div className="max-w-4xl mx-auto space-y-6">
            {stories.map((story) => (
              <div
                key={story.id}
                className={`rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all ${
                  story.is_featured ? "ring-1 ring-primary/30" : ""
                }`}
              >
                {story.cover_image && (
                  <div className="aspect-[3/1] bg-bg-muted overflow-hidden">
                    <img src={story.cover_image} alt={story.title} className="w-full h-full object-cover" />
                  </div>
                )}
                <button
                  onClick={() => setExpanded(expanded === story.id ? null : story.id)}
                  className="w-full p-6 text-left flex items-start justify-between gap-4"
                >
                  <div className="space-y-2 flex-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      {story.is_featured && (
                        <span className="px-2 py-0.5 rounded-full bg-yellow-500/10 text-yellow-600 text-xs font-medium">Featured</span>
                      )}
                      {story.story_type && (
                        <span className="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                          {story.story_type.replace("_", " ")}
                        </span>
                      )}
                    </div>
                    <h3 className="text-lg font-bold font-display text-text">{story.title}</h3>
                    <div className="flex items-center gap-3 text-sm text-text-secondary">
                      {story.era && <span>{story.era}</span>}
                      {story.created_by_relationship && (
                        <span className="text-primary text-xs">Shared by {story.created_by_relationship}</span>
                      )}
                      {story.visibility && (
                        <span className={`text-xs px-1.5 py-0.5 rounded-full ${
                          story.visibility === "public" ? "bg-green-500/10 text-green-600" : "bg-blue-500/10 text-blue-600"
                        }`}>
                          {story.visibility.replace("_", " ")}
                        </span>
                      )}
                    </div>
                  </div>
                  <svg
                    className={`h-5 w-5 text-text-muted mt-1 transition-transform shrink-0 ${expanded === story.id ? "rotate-180" : ""}`}
                    fill="none" stroke="currentColor" viewBox="0 0 24 24"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </button>
                {expanded === story.id && story.narrative && (
                  <div className="px-6 pb-6 animate-fade-in">
                    <div className="p-4 rounded-lg bg-bg-muted/50 border border-border">
                      <p className="text-sm text-text-secondary leading-relaxed italic font-serif">
                        &ldquo;{story.narrative}&rdquo;
                      </p>
                    </div>
                    {story.media_attachments && story.media_attachments.length > 0 && (
                      <div className="flex gap-2 mt-3">
                        {story.media_attachments.map((att, i) => (
                          typeof att === "string" ? (
                            <img key={i} src={att} alt="" className="w-24 h-24 object-cover rounded-lg" />
                          ) : null
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
