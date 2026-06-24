"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyAlbum } from "../../../types";

const ALBUM_TYPES = ["all", "family", "wedding", "travel", "holiday", "portrait", "event", "other"];

export default function AlbumsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [albums, setAlbums] = useState<FamilyAlbum[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");
  const [expandedAlbum, setExpandedAlbum] = useState<string | null>(null);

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
    familyService.getAlbums(activeFamilyId)
      .then(setAlbums)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const filtered = filter === "all" ? albums : albums.filter((a) => a.album_type === filter);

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
          <h1 className="text-3xl font-bold font-display text-text">Photo Albums</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Photo albums of the ${families[0].name}` : "Family albums"}
          </p>
        </div>

        <div className="flex gap-2 mb-8 flex-wrap">
          {ALBUM_TYPES.map((t) => (
            <button
              key={t}
              onClick={() => { setFilter(t); setExpandedAlbum(null); }}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                filter === t
                  ? "bg-primary text-white"
                  : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No albums found.</div>
        ) : (
          <div className="space-y-6">
            {filtered.map((album) => (
              <div key={album.id} className="rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all">
                <button
                  onClick={() => setExpandedAlbum(expandedAlbum === album.id ? null : album.id)}
                  className="w-full p-6 text-left flex items-center justify-between gap-4"
                >
                  <div className="flex items-center gap-4">
                    {album.cover_photo_url ? (
                      <img src={album.cover_photo_url} alt={album.name} className="w-16 h-16 rounded-lg object-cover" />
                    ) : (
                      <div className="w-16 h-16 rounded-lg bg-primary/10 text-primary flex items-center justify-center text-2xl">📸</div>
                    )}
                    <div>
                      <h3 className="text-lg font-bold font-display text-text">{album.name}</h3>
                      <div className="flex items-center gap-3 text-sm text-text-secondary mt-1">
                        {album.album_type && <span className="capitalize">{album.album_type}</span>}
                        {album.year && <span>{album.year}</span>}
                        {album.items && <span>{album.items.length} items</span>}
                      </div>
                    </div>
                  </div>
                  <svg className={`h-5 w-5 text-text-muted transition-transform ${expandedAlbum === album.id ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </button>

                {expandedAlbum === album.id && (
                  <div className="px-6 pb-6 animate-fade-in">
                    {album.description && (
                      <p className="text-sm text-text-secondary mb-4">{album.description}</p>
                    )}
                    {album.items && album.items.length > 0 ? (
                      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
                        {album.items.sort((a, b) => a.sort_order - b.sort_order).map((item) => (
                          <div key={item.id} className="group/item relative aspect-square rounded-lg bg-bg-muted overflow-hidden">
                            {item.file_url ? (
                              <img src={item.file_url} alt={item.caption || ""} className="w-full h-full object-cover group-hover/item:scale-105 transition-transform duration-300" />
                            ) : (
                              <div className="w-full h-full flex items-center justify-center text-text-muted text-sm">
                                {item.item_type}
                              </div>
                            )}
                            {item.caption && (
                              <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/60 to-transparent p-2 opacity-0 group-hover/item:opacity-100 transition-opacity">
                                <p className="text-white text-xs">{item.caption}</p>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-text-muted">No items in this album yet.</p>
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
