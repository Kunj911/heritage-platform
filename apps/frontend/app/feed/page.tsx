"use client";

import { useEffect, useState, useCallback, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { feedService, type FeedItem, type FeedResponse } from "../../services/feed";

const TYPE_CONFIG: Record<string, { icon: string; color: string }> = {
  story:      { icon: "→", color: "text-amber-400" },
  recipe:     { icon: "←", color: "text-emerald-400" },
  photo:      { icon: "⊞", color: "text-sky-400" },
  event:      { icon: "★", color: "text-violet-400" },
  archive:    { icon: "▣", color: "text-slate-400" },
  memory:     { icon: "❤", color: "text-rose-400" },
  announcement: { icon: "⚑", color: "text-orange-400" },
};

function getRelativeTime(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return new Date(dateStr).toLocaleDateString();
}

export default function FamilyFeedPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [items, setItems] = useState<FeedItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [activeFilter, setActiveFilter] = useState<string>("all");
  const observerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  const loadFeed = useCallback(async (pageNum: number, append: boolean) => {
    setLoading(true);
    try {
      const params: Record<string, any> = { page: pageNum, size: 20 };
      if (activeFilter !== "all") params.type = activeFilter;
      const data = await feedService.getFeed(params);
      if (append) setItems((prev) => [...prev, ...data.items]);
      else setItems(data.items);
      setHasMore(data.has_more);
    } catch {
      if (!append) setItems([]);
    } finally {
      setLoading(false);
    }
  }, [activeFilter]);

  useEffect(() => { loadFeed(1, false); }, [loadFeed]);

  useEffect(() => {
    const el = observerRef.current;
    if (!el || !hasMore) return;
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && !loading) {
        setPage((p) => p + 1);
        loadFeed(page + 1, true);
      }
    }, { threshold: 0.1 });
    observer.observe(el);
    return () => observer.disconnect();
  }, [hasMore, loading, page, loadFeed]);

  const filters = [
    { key: "all", label: "All Activity" },
    { key: "story", label: "Stories" },
    { key: "recipe", label: "Recipes" },
    { key: "photo", label: "Photos" },
    { key: "event", label: "Events" },
    { key: "announcement", label: "Announcements" },
  ];

  if (authLoading) return null;
  if (!isAuthenticated) return null;

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <div className="mb-6">
        <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Dashboard</Link>
        <h1 className="text-2xl font-bold font-display text-text">Family Feed</h1>
        <p className="text-sm text-text-secondary mt-1">Recent stories, recipes, photos, and announcements</p>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-3 mb-4 -mx-4 px-4 scrollbar-none">
        {filters.map((f) => (
          <button key={f.key} onClick={() => { setActiveFilter(f.key); setPage(1); }}
            className={`whitespace-nowrap text-xs px-4 py-2 rounded-full transition-colors shrink-0 ${
              activeFilter === f.key ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border hover:bg-border"
            }`}>
            {f.label}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {items.map((item) => {
          const typeCfg = TYPE_CONFIG[item.type] || { icon: "•", color: "text-slate-400" };
          return (
            <div key={item.id} className="bg-bg-card border border-border rounded-xl p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-3">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold shrink-0 bg-opacity-20 ${typeCfg.color} bg-current`}>
                  <span className="text-white">{typeCfg.icon}</span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="text-sm font-bold text-text truncate">{item.title}</h3>
                    <span className="text-[10px] text-text-muted whitespace-nowrap">{getRelativeTime(item.created_at)}</span>
                  </div>
                  {item.description && (
                    <p className="text-xs text-text-secondary mt-1 line-clamp-2">{item.description}</p>
                  )}
                  <div className="flex items-center gap-2 mt-2 text-[10px] text-text-muted">
                    {item.created_by_name && <span>{item.created_by_name}</span>}
                    {item.branch_name && <><span>·</span><span className="text-primary">{item.branch_name}</span></>}
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {loading && (
        <div className="flex justify-center py-8">
          <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin" />
        </div>
      )}

      {!hasMore && items.length > 0 && (
        <p className="text-center text-xs text-text-muted py-6">You&apos;ve caught up on all family activity</p>
      )}

      {!loading && items.length === 0 && (
        <div className="text-center py-12">
          <p className="text-text-muted text-sm">No recent activity yet. Start contributing!</p>
          <Link href="/dashboard/contributions/new" className="inline-block mt-3 text-xs px-4 py-2 rounded-lg bg-primary text-white">Add Your First Memory</Link>
        </div>
      )}

      <div ref={observerRef} className="h-4" />
    </div>
  );
}
