// apps/frontend/app/dashboard/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { useFamilyTreeStore } from "../../stores/family-tree";
import { useNotificationStore } from "../../stores/notification";
import { familyService } from "../../services/family";
import { QuickContributionBar } from "../../components/mobile/QuickContributionCenter";
import { HeritageChallenges } from "../../components/mobile/HeritageChallenges";
import { ContributionReminders } from "../../components/mobile/ContributionReminders";
import { Announcements } from "../../components/mobile/Announcements";
import type { Family } from "../../types";

export default function DashboardPage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { persons, fetchTree, viewerId, relationshipLabelMap, inferredRelationships } = useFamilyTreeStore();
  const { notifications, fetchNotifications, unreadCount } = useNotificationStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated && !authLoading) router.push("/login");
    else if (isAuthenticated && user && !user.onboarding_completed) router.push("/onboarding");
  }, [isAuthenticated, authLoading, router, user]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then((fams) => {
      setFamilies(fams);
      if (fams.length > 0) setActiveFamilyId(fams[0].id);
    }).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (activeFamilyId) {
      fetchTree(activeFamilyId).catch(() => {});
      fetchNotifications().catch(() => {});
    }
  }, [activeFamilyId, fetchTree, fetchNotifications]);

  const viewerName = viewerId
    ? persons.find((p) => p.id === viewerId)
    : null;
  const viewerDisplay = viewerName
    ? `${viewerName.first_name} ${viewerName.last_name || ""}`.trim()
    : user?.display_name || user?.first_name || "Family Member";

  const livingMembers = persons.filter((p) => p.living_status).length;
  const totalStories = 0; // would come from API
  const totalRecipes = 0;
  const upcomingEvents = 0;

  if (authLoading) return null;

  return (
    <div className="max-w-4xl mx-auto px-4 py-6">
      {/* Welcome */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold font-display text-text">
          Welcome, {viewerDisplay}
        </h1>
        <p className="text-sm text-text-secondary mt-1">
          Your family heritage dashboard
        </p>
      </div>

      {/* Quick stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <span className="text-xs text-text-muted uppercase tracking-wider">Living Members</span>
          <p className="text-2xl font-bold font-display text-text mt-1">{livingMembers}</p>
        </div>
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <span className="text-xs text-text-muted uppercase tracking-wider">Your Branch</span>
          <p className="text-sm font-bold text-text mt-1 truncate">
            {families[0]?.name || "Heritage"}
          </p>
        </div>
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <span className="text-xs text-text-muted uppercase tracking-wider">Family Line</span>
          <p className="text-sm font-bold text-text mt-1">{persons.length} members</p>
        </div>
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <span className="text-xs text-text-muted uppercase tracking-wider">Notifications</span>
          <p className="text-2xl font-bold font-display text-primary mt-1">{unreadCount}</p>
        </div>
      </div>

      {/* Quick navigation grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-6">
        <Link href="/family/tree" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-amber-500/20 flex items-center justify-center mb-2">⊞</div>
          <p className="text-sm font-bold text-text">Family Tree</p>
          <p className="text-[10px] text-text-muted">View your genealogy</p>
        </Link>
        <Link href="/feed" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-sky-500/20 flex items-center justify-center mb-2">≡</div>
          <p className="text-sm font-bold text-text">Family Feed</p>
          <p className="text-[10px] text-text-muted">Recent activity</p>
        </Link>
        <Link href="/family/members" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-emerald-500/20 flex items-center justify-center mb-2">⊕</div>
          <p className="text-sm font-bold text-text">Directory</p>
          <p className="text-[10px] text-text-muted">Family members</p>
        </Link>
        <Link href="/heritage/stories" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-violet-500/20 flex items-center justify-center mb-2">→</div>
          <p className="text-sm font-bold text-text">Stories</p>
          <p className="text-[10px] text-text-muted">Family narratives</p>
        </Link>
        <Link href="/heritage/recipes" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-orange-500/20 flex items-center justify-center mb-2">←</div>
          <p className="text-sm font-bold text-text">Recipes</p>
          <p className="text-[10px] text-text-muted">Family cooking</p>
        </Link>
        <Link href="/heritage/events" className="bg-bg-card border border-border rounded-xl p-4 hover:border-primary transition-colors">
          <div className="w-9 h-9 rounded-lg bg-rose-500/20 flex items-center justify-center mb-2">★</div>
          <p className="text-sm font-bold text-text">Events</p>
          <p className="text-[10px] text-text-muted">Upcoming events</p>
        </Link>
      </div>

      {/* Quick Contribution */}
      <div className="mb-6">
        <QuickContributionBar />
      </div>

      {/* Main content two-column */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-6">
          <Announcements />
        </div>
        <div className="space-y-6">
          <HeritageChallenges />
          <ContributionReminders />
        </div>
      </div>

      {/* Quick links footer */}
      <div className="mt-8 pt-6 border-t border-border">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs text-center">
          <Link href="/heritage/archive" className="bg-bg-card border border-border rounded-lg py-3 hover:bg-border/50 transition-colors">Archive</Link>
          <Link href="/heritage/timeline" className="bg-bg-card border border-border rounded-lg py-3 hover:bg-border/50 transition-colors">Timeline</Link>
          <Link href="/heritage/branches" className="bg-bg-card border border-border rounded-lg py-3 hover:bg-border/50 transition-colors">Branches</Link>
          <Link href="/heritage/governance" className="bg-bg-card border border-border rounded-lg py-3 hover:bg-border/50 transition-colors">Governance</Link>
        </div>
      </div>
    </div>
  );
}
