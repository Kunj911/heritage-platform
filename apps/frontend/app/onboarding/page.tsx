"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useAuthStore } from "../../stores/auth";
import { useUIStore } from "../../stores/ui";
import { onboardingService, type OnboardingResult } from "../../services/onboarding";
import { Input } from "../../components/ui/Input";
import { Button } from "../../components/ui/Button";

type Step = "choose" | "create" | "join";

const createFamilySchema = z.object({
  family_name: z.string().min(1, "Family name is required").max(255),
  first_name: z.string().min(1, "Your first name is required"),
  last_name: z.string().optional(),
  gender: z.enum(["male", "female", "other"]),
  birth_year: z.coerce.number().optional(),
  origin_culture: z.string().optional(),
  primary_language: z.string().optional(),
});

const joinFamilySchema = z.object({
  family_id: z.string().min(1, "Select a family"),
  first_name: z.string().min(1, "Your first name is required"),
  last_name: z.string().optional(),
  gender: z.enum(["male", "female", "other"]),
  birth_year: z.coerce.number().optional(),
  relationship_to_head: z.string().default("member"),
});

type CreateForm = z.infer<typeof createFamilySchema>;
type JoinForm = z.infer<typeof joinFamilySchema>;

function GenderSelect({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  const options = [
    { value: "male", label: "Male", emoji: "👨" },
    { value: "female", label: "Female", emoji: "👩" },
    { value: "other", label: "Other", emoji: "🧑" },
  ];
  return (
    <div className="flex gap-3">
      {options.map((opt) => (
        <button
          key={opt.value}
          type="button"
          onClick={() => onChange(opt.value)}
          className={`flex-1 p-4 rounded-xl border-2 text-center transition-all ${
            value === opt.value
              ? "border-primary bg-primary/10"
              : "border-border bg-bg-card hover:border-primary/30"
          }`}
        >
          <span className="text-2xl block mb-1">{opt.emoji}</span>
          <span className="text-sm font-medium">{opt.label}</span>
        </button>
      ))}
    </div>
  );
}

export default function OnboardingPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading, user, loadProfile } = useAuthStore();
  const addToast = useUIStore((state) => state.addToast);
  const [step, setStep] = useState<Step>("choose");
  const [submitting, setSubmitting] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (user?.onboarding_completed) router.push("/");
  }, [user, router]);

  const createForm = useForm<CreateForm>({ resolver: zodResolver(createFamilySchema) });
  const joinForm = useForm<JoinForm>({ resolver: zodResolver(joinFamilySchema) });

  const handleCreate = async (data: CreateForm) => {
    setSubmitting(true);
    try {
      const result = await onboardingService.createFamilyAndProfile(data);
      await loadProfile();
      addToast("success", `Welcome to ${result.family_name}! Your family heritage journey begins.`);
      router.push("/");
    } catch (err: any) {
      addToast("error", err?.message || "Failed to create family");
    } finally {
      setSubmitting(false);
    }
  };

  const handleJoin = async (data: JoinForm) => {
    setSubmitting(true);
    try {
      const result = await onboardingService.joinFamily(data);
      await loadProfile();
      const msg = result.verification_status === "pending"
        ? `Welcome to ${result.family_name}! Your membership is pending approval.`
        : `Welcome to ${result.family_name}!`;
      addToast("success", msg);
      router.push("/");
    } catch (err: any) {
      addToast("error", err?.message || "Failed to join family");
    } finally {
      setSubmitting(false);
    }
  };

  const handleSearch = useCallback(async (q: string) => {
    setSearchQuery(q);
    if (q.length < 2) { setSearchResults([]); return; }
    setSearching(true);
    try {
      const res = await onboardingService.searchFamilies(q);
      setSearchResults(res.results);
    } catch { setSearchResults([]); }
    finally { setSearching(false); }
  }, []);

  if (authLoading || user?.onboarding_completed) return null;

  return (
    <div className="min-h-[80vh] flex items-center justify-center p-6">
      <div className="absolute top-20 right-20 w-80 h-80 rounded-full bg-primary/5 blur-3xl -z-10" />
      <div className="absolute bottom-20 left-20 w-80 h-80 rounded-full bg-secondary/5 blur-3xl -z-10" />

      <div className="max-w-2xl w-full">
        {step === "choose" && (
          <div className="space-y-8">
            <div className="text-center space-y-2">
              <h1 className="text-3xl font-bold font-display text-text">Welcome to Family Heritage</h1>
              <p className="text-text-secondary">Let&apos;s get you started. Choose an option below.</p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <button onClick={() => setStep("create")} className="p-8 rounded-xl border-2 border-border bg-bg-card hover:border-primary hover:shadow-lg transition-all text-left group">
                <span className="text-4xl block mb-4">🏠</span>
                <h2 className="text-xl font-bold font-display text-text group-hover:text-primary transition-colors">Create New Family</h2>
                <p className="text-sm text-text-secondary mt-2 leading-relaxed">Start fresh — build your family tree, add stories, recipes, and heritage content from scratch.</p>
                <span className="inline-block mt-4 text-sm font-semibold text-primary">Get Started →</span>
              </button>
              <button onClick={() => setStep("join")} className="p-8 rounded-xl border-2 border-border bg-bg-card hover:border-primary hover:shadow-lg transition-all text-left group">
                <span className="text-4xl block mb-4">👋</span>
                <h2 className="text-xl font-bold font-display text-text group-hover:text-primary transition-colors">Join Existing Family</h2>
                <p className="text-sm text-text-secondary mt-2 leading-relaxed">Join a family already on the platform. Search for your family name and request to join.</p>
                <span className="inline-block mt-4 text-sm font-semibold text-primary">Search Families →</span>
              </button>
            </div>
          </div>
        )}

        {step === "create" && (
          <div className="bg-bg-card border border-border rounded-xl p-8 shadow-lg space-y-6">
            <div className="flex items-center gap-4">
              <button onClick={() => setStep("choose")} className="text-text-secondary hover:text-text transition-colors">← Back</button>
              <h2 className="text-2xl font-bold font-display text-text">Create Your Family</h2>
            </div>
            <form onSubmit={createForm.handleSubmit(handleCreate)} className="space-y-5">
              <div className="border-b border-border pb-4">
                <h3 className="font-semibold text-text mb-1">Family Information</h3>
                <p className="text-xs text-text-secondary">Tell us about your family heritage.</p>
              </div>
              <Input label="Family Name" placeholder="e.g. Patel Family" error={createForm.formState.errors.family_name?.message} {...createForm.register("family_name")} />
              <div className="grid grid-cols-2 gap-4">
                <Input label="Origin Culture" placeholder="e.g. Gujarati" {...createForm.register("origin_culture")} />
                <Input label="Primary Language" placeholder="e.g. Gujarati" {...createForm.register("primary_language")} />
              </div>
              <div className="border-b border-border pb-4 pt-2">
                <h3 className="font-semibold text-text mb-1">Your Profile</h3>
                <p className="text-xs text-text-secondary">This will be your personal profile in the family tree.</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Input label="Your First Name" placeholder="First name" error={createForm.formState.errors.first_name?.message} {...createForm.register("first_name")} />
                <Input label="Your Last Name" placeholder="Last name" {...createForm.register("last_name")} />
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-2">Gender</label>
                <GenderSelect value={createForm.watch("gender") || "other"} onChange={(v) => createForm.setValue("gender", v as any)} />
              </div>
              <Input label="Birth Year" type="number" placeholder="e.g. 1990" {...createForm.register("birth_year")} />
              <Button type="submit" className="w-full" isLoading={submitting}>Create Family & Start Journey</Button>
            </form>
          </div>
        )}

        {step === "join" && (
          <div className="bg-bg-card border border-border rounded-xl p-8 shadow-lg space-y-6">
            <div className="flex items-center gap-4">
              <button onClick={() => setStep("choose")} className="text-text-secondary hover:text-text transition-colors">← Back</button>
              <h2 className="text-2xl font-bold font-display text-text">Join a Family</h2>
            </div>
            <form onSubmit={joinForm.handleSubmit(handleJoin)} className="space-y-5">
              <div>
                <label className="block text-sm font-medium text-text mb-2">Search Family</label>
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => handleSearch(e.target.value)}
                  placeholder="Type your family name..."
                  className="w-full px-4 py-3 rounded-xl border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/50"
                />
                {searchResults.length > 0 && (
                  <div className="mt-3 space-y-2 max-h-60 overflow-y-auto">
                    {searchResults.map((f) => (
                      <button
                        key={f.id}
                        type="button"
                        onClick={() => {
                          joinForm.setValue("family_id", f.id);
                          setSearchQuery(f.name);
                          setSearchResults([]);
                        }}
                        className={`w-full text-left p-4 rounded-xl border-2 transition-all ${
                          joinForm.watch("family_id") === f.id
                            ? "border-primary bg-primary/10"
                            : "border-border hover:border-primary/30 bg-bg-muted/30"
                        }`}
                      >
                        <span className="font-semibold text-text">{f.name}</span>
                        <span className="text-xs text-text-secondary ml-2">{f.member_count} members</span>
                        {f.origin_culture && <span className="text-xs text-text-secondary block">{f.origin_culture}</span>}
                      </button>
                    ))}
                  </div>
                )}
                {searching && <p className="text-xs text-text-secondary mt-2">Searching...</p>}
                {searchQuery.length >= 2 && searchResults.length === 0 && !searching && (
                  <p className="text-xs text-text-secondary mt-2">No families found. Try a different name or create a new family.</p>
                )}
                {joinForm.formState.errors.family_id && (
                  <p className="text-xs text-red-500 mt-1">{joinForm.formState.errors.family_id.message}</p>
                )}
              </div>
              <div className="border-b border-border pb-2">
                <h3 className="font-semibold text-text mb-1">Your Profile</h3>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Input label="Your First Name" placeholder="First name" error={joinForm.formState.errors.first_name?.message} {...joinForm.register("first_name")} />
                <Input label="Your Last Name" placeholder="Last name" {...joinForm.register("last_name")} />
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-2">Gender</label>
                <GenderSelect value={joinForm.watch("gender") || "other"} onChange={(v) => joinForm.setValue("gender", v as any)} />
              </div>
              <Input label="Birth Year" type="number" placeholder="e.g. 1990" {...joinForm.register("birth_year")} />
              <Button type="submit" className="w-full" isLoading={submitting}>Request to Join</Button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}
