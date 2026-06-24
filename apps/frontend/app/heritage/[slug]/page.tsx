// apps/frontend/app/heritage/[slug]/page.tsx

"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { heritageService } from "../../../services/heritage";
import { searchService } from "../../../services/search";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";
import { Card } from "../../../components/ui/Card";
import { DetailSkeleton } from "../../../components/ui/Skeletons";

export default function HeritageDetailPage() {
  const params = useParams();
  const router = useRouter();
  const slug = typeof params.slug === "string" ? params.slug : "";

  // Query details by slug
  const { data: asset, isLoading } = useQuery({
    queryKey: ["assetDetail", slug],
    queryFn: async () => {
      try {
        const res = await heritageService.getAssetBySlug(slug);
        if (res) return res;
      } catch (err) {
        console.warn("Backend unavailable, using mock asset details.");
      }

      // Mock database matching common featured slugs
      const mockDatabase: Record<string, any> = {
        "taj-mahal": {
          id: "1",
          asset_code: "BHN-001",
          title: "Taj Mahal",
          slug: "taj-mahal",
          summary: "An immense mausoleum of white marble, built in Agra by Mughal emperor Shah Jahan.",
          description: "The Taj Mahal is an ivory-white marble mausoleum on the south bank of the Yamuna river in the Indian city of Agra. It was commissioned in 1632 by the Mughal emperor Shah Jahan (reigned from 1628 to 1658) to house the tomb of his favorite wife, Mumtaz Mahal; it also houses the tomb of Shah Jahan himself. The tomb is the centerpiece of a 17-hectare (42-acre) complex, which includes a mosque and a guest house, and is set in formal gardens bounded on three sides by a crenellated wall.",
          heritage_type: "tangible",
          preservation_status: "intact",
          category: { name: "Monuments", slug: "monuments" },
          historical_period: { name: "Medieval India", description: "Period of Mughal and Sultanate dynasties." },
          location: { latitude: 27.1751, longitude: 78.0421, address: "Agra, Uttar Pradesh, India" },
          media: [
            { id: "m1", title: "Taj Mahal South View", media_type: "image", file_url: "" },
            { id: "m2", title: "Oral Guide of Agra", media_type: "audio", file_url: "" },
            { id: "m3", title: "Drone footage", media_type: "video", file_url: "" }
          ]
        },
        "kathakali-dance": {
          id: "2",
          asset_code: "BHN-002",
          title: "Kathakali Classical Dance",
          slug: "kathakali-dance",
          summary: "A story play genre of art, distinguished by the elaborately colorful make-up and costumes.",
          description: "Kathakali is a major form of classical Indian dance. It is a 'story play' genre of art, but one distinguished by the elaborately colorful make-up, costumes and face masks that the traditionally male actor-dancers wear. Kathakali is a Hindu performing art in the Malayalam-speaking southwestern region of India (Kerala). It traditional performance includes music, theatrical gestures, complex drumming, and vocalized narratives.",
          heritage_type: "intangible",
          preservation_status: "intact",
          category: { name: "Performing Arts", slug: "performing-arts" },
          historical_period: { name: "Medieval India", description: "Renaissance of classical arts." },
          location: { latitude: 10.8505, longitude: 76.2711, address: "Cochin, Kerala, India" },
          media: [
            { id: "m4", title: "Performance Stage Photo", media_type: "image", file_url: "" },
            { id: "m5", title: "Traditional Drum Rhythms", media_type: "audio", file_url: "" }
          ]
        },
        "hampi-ruins": {
          id: "3",
          asset_code: "BHN-003",
          title: "Hampi Ruins",
          slug: "hampi-ruins",
          summary: "The capital of the Vijayanagara Empire, featuring grand temples and palaces.",
          description: "Hampi was the capital of the Vijayanagara Empire in the 14th century. It is a UNESCO World Heritage Site located in east-central Karnataka, India. Hampi's ruins are spread over 4,100 hectares (16 sq mi) and have been described by UNESCO as an 'austere, grandiose site' of more than 1,600 surviving remains of the last great Hindu kingdom in South India.",
          heritage_type: "tangible",
          preservation_status: "ruins",
          category: { name: "Monuments", slug: "monuments" },
          historical_period: { name: "Medieval India", description: "The golden age of Vijayanagara." },
          location: { latitude: 15.3350, longitude: 76.4600, address: "Bellary, Karnataka, India" },
          media: [
            { id: "m6", title: "Stone Chariot", media_type: "image", file_url: "" }
          ]
        }
      };

      return mockDatabase[slug] || mockDatabase["taj-mahal"];
    }
  });

  // Query related assets
  const { data: related } = useQuery({
    queryKey: ["relatedAssets", asset?.id],
    queryFn: async () => {
      if (!asset?.id) return [];
      try {
        return await searchService.getRelatedAssets(asset.id);
      } catch (_) {
        // Fallback mock recommendations
        return [
          {
            asset: {
              id: "99",
              asset_code: "BHN-099",
              title: "Humayun's Tomb",
              slug: "humayuns-tomb",
              summary: "Tomb of the Mughal Emperor Humayun in Delhi, India.",
              heritage_type: "tangible" as const,
              preservation_status: "intact" as const,
              visibility_level: "public" as const,
              verification_status: "verified" as const,
              category: { id: "c1", name: "Monuments", slug: "monuments" },
              historical_period: { id: "p1", name: "Medieval India" },
              location: { id: "l1", latitude: 28.5933, longitude: 77.2507, address: "Delhi, India" },
              created_at: new Date().toISOString(),
              updated_at: new Date().toISOString()
            }
          }
        ];
      }
    },
    enabled: !!asset?.id
  });

  if (isLoading) {
    return <DetailSkeleton />;
  }

  if (!asset) {
    return (
      <div className="py-20">
        <h2 className="text-xl font-bold">Profile not found</h2>
        <Button onClick={() => router.push("/explore")} variant="primary" className="mt-4">
          Return to Registry
        </Button>
      </div>
    );
  }

  const mediaList = asset.media || [];
  const images = mediaList.filter((m: any) => m.media_type === "image");
  const audios = mediaList.filter((m: any) => m.media_type === "audio");
  const videos = mediaList.filter((m: any) => m.media_type === "video");

  return (
    <main className="w-full pb-20 space-y-12">
      {/* 1. Detail Cover Hero */}
      <section className="relative w-full h-[350px] sm:h-[450px] bg-primary/10 flex items-center justify-center overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/30 to-black/10 z-10" />
        <div className="absolute inset-0 bg-gradient-to-tr from-primary/30 to-secondary/30" />
        
        {/* Float navigation button */}
        <div className="absolute top-6 left-6 z-20">
          <Button onClick={() => router.back()} variant="outline" className="border-cream text-cream hover:bg-cream/10 bg-transparent py-1.5 px-3.5 text-xs">
            ← Back
          </Button>
        </div>

        {/* Hero title container */}
        <div className="absolute bottom-8 left-0 right-0 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 z-20 text-left space-y-3">
          <div className="flex flex-wrap gap-2">
            <Badge variant="primary">{asset.heritage_type}</Badge>
            <Badge variant="secondary">{asset.category?.name}</Badge>
            <Badge variant="accent">{asset.preservation_status}</Badge>
          </div>
          <h1 className="text-3xl sm:text-5xl font-bold font-display text-white leading-tight">
            {asset.title}
          </h1>
          <p className="text-sm sm:text-base text-cream/90 max-w-2xl font-medium">
            {asset.summary}
          </p>
        </div>
      </section>

      {/* 2. Page Content Columns */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-3 gap-8 text-left">
        {/* Description Column */}
        <div className="lg:col-span-2 space-y-8">
          <div className="space-y-4">
            <h2 className="text-xl sm:text-2xl font-bold text-primary dark:text-cream">History & Description</h2>
            <p className="text-sm sm:text-base text-charcoal/80 dark:text-cream/80 leading-relaxed whitespace-pre-line">
              {asset.description || "No full description has been submitted for this heritage profile yet."}
            </p>
          </div>

          {/* Media Player Integration */}
          {mediaList.length > 0 && (
            <div className="space-y-6 pt-4">
              <h2 className="text-xl sm:text-2xl font-bold text-primary dark:text-cream">Media Gallery</h2>
              
              {/* Image slideshow */}
              {images.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {images.map((img: any, i: number) => (
                    <div key={i} className="aspect-video bg-charcoal/5 dark:bg-cream/5 rounded border border-charcoal/10 dark:border-cream/10 flex flex-col justify-between p-3 relative overflow-hidden">
                      <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
                      <div className="z-10 mt-auto text-white text-xs font-semibold">{img.title}</div>
                    </div>
                  ))}
                </div>
              )}

              {/* Audio players */}
              {audios.map((audio: any, i: number) => (
                <div key={i} className="p-4 rounded-md border border-charcoal/15 dark:border-cream/15 glass-panel space-y-2">
                  <div className="text-sm font-semibold text-charcoal dark:text-cream flex items-center gap-2">
                    🎙️ {audio.title || "Oral Story / Audio Guide"}
                  </div>
                  <audio controls className="w-full h-10 outline-none">
                    <source src={audio.file_url || "#"} type="audio/mpeg" />
                    Your browser does not support the audio element.
                  </audio>
                </div>
              ))}

              {/* Video viewer */}
              {videos.map((vid: any, i: number) => (
                <div key={i} className="aspect-video bg-charcoal/90 dark:bg-black rounded-lg overflow-hidden border border-charcoal/20 flex flex-col items-center justify-center relative">
                  <span className="text-sm text-cream font-semibold z-10">{vid.title}</span>
                  <div className="absolute inset-0 flex items-center justify-center bg-black/40">
                    <button className="h-14 w-14 rounded-full bg-primary/90 text-white flex items-center justify-center shadow-lg hover:scale-105 transition-transform">
                      ▶
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Sidebar Info Column */}
        <div className="space-y-6">
          {/* Location details card */}
          {asset.location && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream">Geographic Location</h3>
              <div className="text-xs sm:text-sm text-charcoal/80 dark:text-cream/80 space-y-2">
                <div>
                  <span className="font-semibold text-charcoal/50 dark:text-cream/50 uppercase block">Address</span>
                  <span>{asset.location.address || "Agra, India"}</span>
                </div>
                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-charcoal/5">
                  <div>
                    <span className="font-semibold text-charcoal/50 dark:text-cream/50 uppercase block">Latitude</span>
                    <span>{asset.location.latitude.toFixed(5)}</span>
                  </div>
                  <div>
                    <span className="font-semibold text-charcoal/50 dark:text-cream/50 uppercase block">Longitude</span>
                    <span>{asset.location.longitude.toFixed(5)}</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Historical period card */}
          {asset.historical_period && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream">Historical Period</h3>
              <div className="text-xs sm:text-sm text-charcoal/80 dark:text-cream/80 space-y-1">
                <span className="font-bold text-secondary">{asset.historical_period.name}</span>
                {asset.historical_period.description && (
                  <p className="text-xs text-charcoal/60 dark:text-cream/60 pt-1">
                    {asset.historical_period.description}
                  </p>
                )}
              </div>
            </div>
          )}

          {/* Related items */}
          {related && related.length > 0 && (
            <div className="space-y-4">
              <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream">Related Monuments</h3>
              <div className="space-y-4">
                {related.map((item: any) => (
                  <Card key={item.asset.id} asset={item.asset} href={`/heritage/${item.asset.slug}`} className="w-full text-xs" />
                ))}
              </div>
            </div>
          )}
        </div>
      </section>
    </main>
  );
}
