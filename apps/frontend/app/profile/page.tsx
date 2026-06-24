// apps/frontend/app/profile/page.tsx

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";

export default function ProfilePage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading, logout, loadProfile } = useAuthStore();

  useEffect(() => {
    if (!isAuthenticated && !isLoading) {
      router.push("/login");
    } else {
      loadProfile();
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading || !user) {
    return (
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="animate-pulse space-y-4 max-w-md w-full text-left">
          <div className="h-6 w-24 bg-charcoal/10 rounded" />
          <div className="h-10 w-full bg-charcoal/10 rounded" />
          <div className="h-20 w-full bg-charcoal/10 rounded" />
        </div>
      </div>
    );
  }

  const userRoles = user.roles || [];
  const permissions = userRoles.reduce((acc: string[], role) => {
    const rolePerms = role.permissions || [];
    rolePerms.forEach((p) => {
      if (!acc.includes(p.name)) acc.push(p.name);
    });
    return acc;
  }, []);

  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      <div className="flex justify-between items-center pb-4 border-b border-border">
        <h1 className="text-3xl font-bold font-display text-text">
          My Account
        </h1>
        <Button onClick={logout} variant="outline" size="sm">
          Sign Out
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Personal Details */}
        <div className="md:col-span-2 p-6 rounded-lg border border-border bg-bg-card space-y-4">
          <h2 className="text-xl font-bold text-text">Personal Details</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
            <div>
              <span className="font-semibold text-text-muted uppercase text-xs block">First Name</span>
              <span className="font-medium">{user.first_name || "N/A"}</span>
            </div>
            <div>
              <span className="font-semibold text-text-muted uppercase text-xs block">Last Name</span>
              <span className="font-medium">{user.last_name || "N/A"}</span>
            </div>
            <div className="sm:col-span-2">
              <span className="font-semibold text-text-muted uppercase text-xs block">Email Address</span>
              <span className="font-medium">{user.email}</span>
            </div>
          </div>
        </div>

        {/* Roles & Permissions */}
        <div className="p-6 rounded-lg border border-border bg-bg-card space-y-4">
          <h2 className="text-xl font-bold text-text">Assigned Roles</h2>
          
          <div className="flex flex-wrap gap-1.5">
            {userRoles.map((role) => (
              <Badge key={role.id} variant="secondary">
                {role.name}
              </Badge>
            ))}
            {userRoles.length === 0 && (
              <span className="text-xs text-text-muted">No roles assigned.</span>
            )}
          </div>

          <div className="space-y-2 pt-2 border-t border-border/50">
            <span className="font-semibold text-text-muted uppercase text-xs block">
              Authorization Permissions
            </span>
            <div className="flex flex-wrap gap-1">
              {permissions.map((pName) => (
                <span
                  key={pName}
                  className="px-2 py-0.5 rounded bg-bg-muted/50 text-[10px] sm:text-xs font-mono border border-border"
                >
                  {pName}
                </span>
              ))}
              {permissions.length === 0 && (
                <span className="text-xs text-text-muted">No active scopes.</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
