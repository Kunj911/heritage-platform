// apps/frontend/components/dashboard/ContributionEditor.tsx

"use client";

import React, { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useDraftStore } from "../../stores/draft";
import { useUploadStore } from "../../stores/upload";
import { useUIStore } from "../../stores/ui";
import { useContributionStore } from "../../stores/contribution";
import { Input as FormInput } from "../ui/Input";
import { Button } from "../ui/Button";
import { useRouter } from "next/navigation";

const contributionFormSchema = z.object({
  title: z.string().min(1, "Title is required").max(100, "Title must be 100 characters or less"),
  summary: z.string().max(250, "Summary must be 250 characters or less").optional(),
  description: z.string().min(10, "Description must be at least 10 characters").optional(),
  heritage_type: z.enum(["tangible", "intangible"]),
  latitude: z.string().optional(),
  longitude: z.string().optional(),
  address: z.string().optional(),
});

type ContributionForm = z.infer<typeof contributionFormSchema>;

interface ContributionEditorProps {
  id: string;
  initialValues?: Record<string, any>;
}

export const ContributionEditor: React.FC<ContributionEditorProps> = ({ id, initialValues = {} }) => {
  const router = useRouter();
  const { draftValues, autosaveStatus, hasUnsavedChanges, startEditing, updateDraftFields, triggerAutosave, recoverOfflineDraft } = useDraftStore();
  const { queue, addToQueue, updateProgress, setSuccess, setFailed } = useUploadStore();
  const { submitForReview } = useContributionStore();
  const addToast = useUIStore((state) => state.addToast);
  
  const [offlineBackupAvailable, setOfflineBackupAvailable] = useState(false);

  const {
    register,
    handleSubmit,
    watch,
    reset,
    formState: { errors },
  } = useForm<ContributionForm>({
    resolver: zodResolver(contributionFormSchema),
    defaultValues: {
      title: initialValues.title || "",
      summary: initialValues.summary || "",
      description: initialValues.description || "",
      heritage_type: initialValues.heritage_type || "tangible",
      latitude: initialValues.location?.latitude?.toString() || "",
      longitude: initialValues.location?.longitude?.toString() || "",
      address: initialValues.location?.address || "",
    }
  });

  const formValues = watch();

  // Initialize store editing
  useEffect(() => {
    startEditing(formValues);
    
    // Check if there is an offline backup available
    if (typeof window !== "undefined") {
      const backup = localStorage.getItem(`bhn_offline_draft_${id}`);
      if (backup) {
        setOfflineBackupAvailable(true);
      }
    }
  }, [id]);

  // Sync React Hook Form fields into Zustand draftValues
  useEffect(() => {
    updateDraftFields(formValues);
  }, [formValues]);

  // Auto-save timer (30 seconds interval)
  useEffect(() => {
    const timer = setInterval(() => {
      triggerAutosave(id);
    }, 30000);

    return () => clearInterval(timer);
  }, [id, triggerAutosave]);

  // Alert on unsaved leaving
  useEffect(() => {
    const handleBeforeUnload = (e: BeforeUnloadEvent) => {
      if (hasUnsavedChanges) {
        e.preventDefault();
        e.returnValue = "You have unsaved changes in your draft. Are you sure you want to leave?";
      }
    };
    window.addEventListener("beforeunload", handleBeforeUnload);
    return () => window.removeEventListener("beforeunload", handleBeforeUnload);
  }, [hasUnsavedChanges]);

  const handleRecover = () => {
    recoverOfflineDraft(id);
    const recovered = useDraftStore.getState().draftValues;
    reset({
      title: recovered.title || "",
      summary: recovered.summary || "",
      description: recovered.description || "",
      heritage_type: recovered.heritage_type || "tangible",
      latitude: recovered.latitude || "",
      longitude: recovered.longitude || "",
      address: recovered.address || "",
    });
    setOfflineBackupAvailable(false);
    addToast("success", "Offline draft recovered successfully!");
  };

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files);
    
    files.forEach((file) => {
      const fileId = Math.random().toString(36).substring(2, 9);
      addToQueue(fileId, file.name, file.size);
      
      // Simulate file upload progress
      let currentProgress = 0;
      const interval = setInterval(() => {
        currentProgress += 25;
        updateProgress(fileId, currentProgress);
        if (currentProgress >= 100) {
          clearInterval(interval);
          setSuccess(fileId);
        }
      }, 500);
    });
  };

  const onSubmit = async () => {
    try {
      // First save draft
      await triggerAutosave(id);
      // Submit draft
      await submitForReview(id);
      addToast("success", "Contribution submitted successfully!");
      router.push("/dashboard/contributions");
    } catch (err: any) {
      addToast("error", err?.message || "Failed to submit contribution.");
    }
  };

  return (
    <div className="space-y-8 text-left">
      {/* Recovery Alert Banner */}
      {offlineBackupAvailable && (
        <div className="p-4 rounded bg-secondary/15 border border-secondary/30 flex justify-between items-center text-xs sm:text-sm">
          <span>An offline auto-saved version of this draft was detected on your browser.</span>
          <Button onClick={handleRecover} variant="outline" size="sm">
            Recover Draft
          </Button>
        </div>
      )}

      {/* Editor Main Form */}
      <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
            <div className="flex justify-between items-center pb-2 border-b border-charcoal/5 dark:border-cream/5">
              <h2 className="text-xl font-bold text-primary dark:text-cream">Propose Entry Details</h2>
              <span className="text-xs text-charcoal/40 font-mono">
                Autosave: <span className="font-semibold text-secondary">{autosaveStatus}</span>
              </span>
            </div>

            <FormInput
              label="Asset Title"
              placeholder="e.g. Gateway of India"
              error={errors.title?.message}
              {...register("title")}
            />

            <FormInput
              label="Brief Summary"
              placeholder="A brief overview of the cultural asset..."
              error={errors.summary?.message}
              {...register("summary")}
            />

            <div className="flex flex-col space-y-1.5">
              <label className="text-xs sm:text-sm font-semibold tracking-wide text-charcoal/80">
                Detailed Context & Narrative Description
              </label>
              <textarea
                placeholder="Include timelines, historical facts, and related evidence details..."
                rows={6}
                className="w-full px-3.5 py-2.5 text-sm sm:text-base border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
                {...register("description")}
              />
              {errors.description && (
                <span className="text-xs text-alert font-medium">{errors.description.message}</span>
              )}
            </div>

            {/* Coordinates Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <FormInput
                label="Latitude"
                placeholder="e.g. 28.6139"
                error={errors.latitude?.message}
                {...register("latitude")}
              />
              <FormInput
                label="Longitude"
                placeholder="e.g. 77.2090"
                error={errors.longitude?.message}
                {...register("longitude")}
              />
            </div>
            
            <FormInput
              label="Location Address"
              placeholder="e.g. Apollo Bunder, Mumbai, Maharashtra"
              error={errors.address?.message}
              {...register("address")}
            />
          </div>
        </div>

        {/* Right Sidebar: Drag & Drop Media & Form Type Toggles */}
        <div className="space-y-6">
          <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
            <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">
              Heritage Classification
            </h3>
            
            <div className="flex flex-col space-y-2">
              <span className="text-xs font-semibold text-charcoal/60">Registry Type</span>
              <div className="flex gap-2">
                {[
                  { id: "tangible", label: "Tangible (Monument)", icon: "🏛️" },
                  { id: "intangible", label: "Intangible (Folklore)", icon: "🎭" }
                ].map((item) => (
                  <label
                    key={item.id}
                    className={`flex-1 p-3 rounded border text-center cursor-pointer transition-all flex flex-col items-center gap-1.5 ${
                      formValues.heritage_type === item.id
                        ? "bg-primary/10 border-primary text-primary dark:text-cream"
                        : "border-charcoal/10 hover:bg-charcoal/5 dark:border-cream/10"
                    }`}
                  >
                    <input
                      type="radio"
                      value={item.id}
                      className="sr-only"
                      {...register("heritage_type")}
                    />
                    <span className="text-xl">{item.icon}</span>
                    <span className="text-[10px] font-bold uppercase tracking-wider">{item.label}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>

          {/* Media drag-and-drop */}
          <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
            <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">
              Media Attachments
            </h3>

            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleFileDrop}
              className="border-2 border-dashed border-charcoal/20 dark:border-cream/20 rounded-md p-6 text-center hover:bg-primary/5 cursor-pointer transition-colors"
            >
              <span className="text-2xl block mb-2">📁</span>
              <span className="text-xs text-charcoal/60 dark:text-cream/60 block font-semibold">
                Drag & Drop Photos, Audio, Video files here
              </span>
            </div>

            {/* Upload Queue Progress Bars */}
            {queue.length > 0 && (
              <ul className="space-y-3 pt-2">
                {queue.map((item) => (
                  <li key={item.id} className="text-xs p-3 rounded border border-charcoal/10 dark:border-cream/10 bg-cream/40 dark:bg-charcoal/40 space-y-1.5">
                    <div className="flex justify-between items-center gap-2">
                      <span className="font-semibold truncate">{item.name}</span>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-secondary">
                        {item.status}
                      </span>
                    </div>
                    {item.status === "uploading" && (
                      <div className="w-full bg-charcoal/10 rounded-full h-1">
                        <div className="bg-primary h-1 rounded-full transition-all" style={{ width: `${item.progress}%` }} />
                      </div>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="space-y-3">
            <Button type="submit" variant="primary" className="w-full py-3">
              Submit for Verification
            </Button>
            <Button
              type="button"
              variant="outline"
              className="w-full py-3"
              onClick={() => triggerAutosave(id).then(() => addToast("success", "Draft saved!"))}
            >
              Save Draft
            </Button>
          </div>
        </div>
      </form>
    </div>
  );
};
export default ContributionEditor;
