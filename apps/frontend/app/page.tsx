"use client";

import { useEffect, useState, useMemo } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../stores/auth";
import { familyService } from "../services/family";
import { Family, FamilyMember, FamilyTradition, FamilyStory, FamilyMigration, FamilyRecipe } from "../types";

const NAV_SECTIONS = [
  { title: "Family Tree", desc: "Explore your family tree across generations", href: "/family/tree", icon: "🌳" },
  { title: "Members", desc: "View directory with biographies", href: "/family/members", icon: "👨‍👩‍👧‍👦" },
  { title: "Traditions", desc: "Festivals, rituals, and customs", href: "/family/traditions", icon: "🎉" },
  { title: "Stories", desc: "Oral histories and narratives", href: "/family/stories", icon: "📖" },
  { title: "Recipes", desc: "Traditional family recipes", href: "/family/recipes", icon: "🍲" },
  { title: "Migrations", desc: "Your family's journey across regions", href: "/family/migrations", icon: "🗺️" },
];

export default function Home() {
  const router = useRouter();
  const [mounted, setMounted] = useState(false);
  const { isAuthenticated, isLoading: authLoading, user } = useAuthStore();

  useEffect(() => { setMounted(true); }, []);
  const [families, setFamilies] = useState<Family[]>([]);
  const [loadingFamilies, setLoadingFamilies] = useState(true);
  const [members, setMembers] = useState<FamilyMember[]>([]);
  const [traditions, setTraditions] = useState<FamilyTradition[]>([]);
  const [stories, setStories] = useState<FamilyStory[]>([]);
  const [migrations, setMigrations] = useState<FamilyMigration[]>([]);
  const [recipes, setRecipes] = useState<FamilyRecipe[]>([]);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    } else if (isAuthenticated && user && !user.onboarding_completed) {
      router.push("/onboarding");
    }
  }, [isAuthenticated, authLoading, router, user]);

  useEffect(() => {
    if (!isAuthenticated) return;
    setLoadingFamilies(true);
    familyService.getFamilies()
      .then(async (fams) => {
        setFamilies(fams);
        if (fams.length > 0) {
          const fid = fams[0].id;
          const [m, t, s, mig, r] = await Promise.all([
            familyService.getMembers(fid).catch(() => []),
            familyService.getTraditions(fid).catch(() => []),
            familyService.getStories(fid).catch(() => []),
            familyService.getMigrations(fid).catch(() => []),
            familyService.getRecipes(fid).catch(() => []),
          ]);
          setMembers(m);
          setTraditions(t);
          setStories(s);
          setMigrations(mig);
          setRecipes(r);
        }
      })
      .catch(() => {})
      .finally(() => setLoadingFamilies(false));
  }, [isAuthenticated]);

  if (!mounted || authLoading || !isAuthenticated) {
    return null;
  }

  const family = families[0];
  const livingCount = members.filter((m) => !m.death_year).length;
  const generations = new Set(members.map((m) => m.generation).filter(Boolean)).size;

  const stats = [
    { label: "Members", value: members.length, icon: "👥" },
    { label: "Living", value: livingCount, icon: "🟢" },
    { label: "Generations", value: generations, icon: "📅" },
    { label: "Traditions", value: traditions.length, icon: "🎉" },
    { label: "Stories", value: stories.length, icon: "📖" },
    { label: "Migrations", value: migrations.length, icon: "🗺️" },
    { label: "Recipes", value: recipes.length, icon: "🍲" },
  ];

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-fade-in">
        {/* User Profile Header */}
        <div className="rounded-xl border border-border bg-gradient-to-br from-primary/5 to-transparent p-6 shadow-sm">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-full bg-primary text-white flex items-center justify-center text-xl font-bold shrink-0">
              {user?.first_name?.charAt(0) || user?.email?.charAt(0) || "U"}
            </div>
            <div>
              <h1 className="text-2xl sm:text-3xl font-bold font-display text-text">
                Welcome back{user?.first_name ? `, ${user.first_name}` : ""} 👋
              </h1>
              <p className="text-sm text-text-secondary">{user?.email}</p>
            </div>
          </div>
        </div>

        {/* Family Overview Card */}
        {family && (
          <div className="rounded-xl border border-border bg-bg-card p-6 shadow-sm space-y-4">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div>
                <h2 className="text-xl font-bold font-display text-text">{family.name}</h2>
                <p className="text-sm text-text-secondary mt-1 leading-relaxed">{family.description}</p>
              </div>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 text-sm">
              {family.origin_culture && (
                <div className="p-3 rounded-lg bg-bg-muted/50">
                  <span className="text-text-secondary text-xs block">Origin Culture</span>
                  <p className="font-medium text-text">{family.origin_culture}</p>
                </div>
              )}
              {family.primary_language && (
                <div className="p-3 rounded-lg bg-bg-muted/50">
                  <span className="text-text-secondary text-xs block">Primary Language</span>
                  <p className="font-medium text-text">{family.primary_language}</p>
                </div>
              )}
              {family.cuisine_type && (
                <div className="p-3 rounded-lg bg-bg-muted/50">
                  <span className="text-text-secondary text-xs block">Cuisine</span>
                  <p className="font-medium text-text">{family.cuisine_type}</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Stats Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
          {stats.map((stat) => (
            <div key={stat.label} className="rounded-xl border border-border bg-bg-card p-4 text-center hover:shadow-sm transition-shadow">
              <span className="text-xl block mb-1">{stat.icon}</span>
              <span className="text-lg font-bold font-display text-text block">
                {loadingFamilies ? "..." : stat.value}
              </span>
              <span className="text-xs text-text-secondary">{stat.label}</span>
            </div>
          ))}
        </div>

        {/* Explore Sections */}
        <div>
          <h2 className="text-xl font-bold font-display text-text mb-4">Explore Your Heritage</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {NAV_SECTIONS.map((section) => (
              <Link
                key={section.href}
                href={section.href}
                className="rounded-xl border border-border bg-bg-card p-5 hover:shadow-md hover:border-primary/30 transition-all group"
              >
                <div className="text-2xl mb-2">{section.icon}</div>
                <h3 className="font-semibold text-text group-hover:text-primary transition-colors">{section.title}</h3>
                <p className="text-sm text-text-secondary mt-1">{section.desc}</p>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
