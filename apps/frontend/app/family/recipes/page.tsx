"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyRecipe } from "../../../types";

export default function FamilyRecipes() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [expanded, setExpanded] = useState<string | null>(null);
  const [recipes, setRecipes] = useState<FamilyRecipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies()
      .then((fams) => {
        setFamilies(fams);
        if (fams.length > 0) setActiveFamilyId(fams[0].id);
      })
      .catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!activeFamilyId) return;
    setLoading(true);
    familyService.getRecipes(activeFamilyId)
      .then(setRecipes)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  function getIngredientsList(recipe: FamilyRecipe): string[] {
    if (!recipe.ingredients) return [];
    if (Array.isArray(recipe.ingredients)) return recipe.ingredients as string[];
    // ingredients is a Record<string, any> — flatten all string values
    const flat: string[] = [];
    for (const val of Object.values(recipe.ingredients)) {
      if (Array.isArray(val)) flat.push(...val.map(String));
      else if (typeof val === "string") flat.push(val);
    }
    return flat;
  }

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
          <h1 className="text-3xl font-bold font-display text-text">Family Recipes</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name
              ? `Traditional recipes passed down through the ${families[0].name}`
              : "Family recipes"}
          </p>
        </div>

        {recipes.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No recipes found.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {recipes.map((recipe) => {
              const ingredients = getIngredientsList(recipe);
              return (
                <div key={recipe.id} className="rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all">
                  <div className="p-6">
                    <div className="flex items-start justify-between mb-3">
                      <h3 className="text-lg font-bold font-display text-text">{recipe.name}</h3>
                    </div>
                    <div className="flex items-center gap-2 text-xs text-text-muted mb-4">
                      {recipe.occasion && (
                        <span className="px-2 py-0.5 rounded-full bg-accent/10 text-accent">{recipe.occasion}</span>
                      )}
                      {recipe.passed_down_by && <span>Passed down by {recipe.passed_down_by}</span>}
                    </div>

                    {ingredients.length > 0 && (
                      <div className="mb-4">
                        <p className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-2">Ingredients</p>
                        <div className="flex flex-wrap gap-1.5">
                          {ingredients.map((ing, j) => (
                            <span key={j} className="px-2 py-0.5 rounded-full bg-bg-muted text-xs text-text-secondary">
                              {ing}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {recipe.preparation && (
                      <>
                        <button
                          onClick={() => setExpanded(expanded === recipe.id ? null : recipe.id)}
                          className="flex items-center gap-1 text-xs font-medium text-primary hover:text-primary-600 transition-colors"
                        >
                          {expanded === recipe.id ? "Hide" : "View"} Preparation
                          <svg className={`h-3.5 w-3.5 transition-transform ${expanded === recipe.id ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
                          </svg>
                        </button>

                        {expanded === recipe.id && (
                          <div className="mt-4 p-4 rounded-lg bg-bg-muted/50 border border-border animate-fade-in">
                            <p className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-2">Method</p>
                            <p className="text-sm text-text-secondary leading-relaxed">{recipe.preparation}</p>
                          </div>
                        )}
                      </>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
