"use client";

import React, { useRef, useState, useEffect, useCallback } from "react";
import { useUploadStore, UploadItem } from "../../../stores/upload";
import { useAuthStore } from "../../../stores/auth";
import { useMilestoneStore } from "../../../stores/milestone";
import { Button } from "../../../components/ui/Button";
import { MediaTypeSelector } from "../../../components/uploads/MediaTypeSelector";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { apiClient } from "../../../lib/api-client";
import { cn } from "../../../lib/utils";

interface UploadUrlResponse {
  media_id: string;
  upload_url: string;
  media_code: string;
  storage_key: string;
}

const MEDIA_TYPE_MAP: Record<string, string> = {
  jpg: "image", jpeg: "image", png: "image", gif: "image", webp: "image", svg: "image",
  pdf: "document", doc: "document", docx: "document", txt: "document", rtf: "document",
  mp3: "audio", wav: "audio", m4a: "audio", ogg: "audio", flac: "audio",
  mp4: "video", mkv: "video", mov: "video", avi: "video", webm: "video",
  glb: "model_3d", gltf: "model_3d", obj: "model_3d", fbx: "model_3d", stl: "model_3d",
};

const MIME_TYPE_MAP: Record<string, string> = {
  jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", gif: "image/gif",
  webp: "image/webp", svg: "image/svg+xml",
  pdf: "application/pdf", doc: "application/msword",
  docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  txt: "text/plain", rtf: "application/rtf",
  mp3: "audio/mpeg", wav: "audio/wav", m4a: "audio/x-m4a",
  ogg: "audio/ogg", flac: "audio/flac",
  mp4: "video/mp4", mkv: "video/x-matroska", mov: "video/quicktime",
  avi: "video/x-msvideo", webm: "video/webm",
  glb: "model/gltf-binary", gltf: "model/gltf+json",
  obj: "text/plain", fbx: "application/octet-stream", stl: "model/stl",
};

function detectMediaType(filename: string): string {
  const ext = filename.split(".").pop()?.toLowerCase() || "";
  return MEDIA_TYPE_MAP[ext] || "document";
}

function detectMimeType(filename: string): string {
  const ext = filename.split(".").pop()?.toLowerCase() || "";
  return MIME_TYPE_MAP[ext] || "application/octet-stream";
}

export default function UploadsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { queue, addToQueue, updateProgress, setSuccess, setFailed, clearQueue } = useUploadStore();
  const { checkMilestones } = useMilestoneStore();
  const [isDragging, setIsDragging] = useState(false);
  const [selectedMediaType, setSelectedMediaType] = useState<string>("image");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const hasPermission = useAuthStore((s) => s.hasPermission);

  useEffect(() => {
    if (!isAuthenticated && !authLoading) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  const uploadFile = useCallback(async (file: File) => {
    const fileId = Math.random().toString(36).substring(2, 9);
    const mediaType = detectMediaType(file.name);
    addToQueue(fileId, file.name, file.size);

    try {
      // Try registering as background sync for offline uploads
      try {
        const registration = await navigator.serviceWorker?.ready;
        if ((registration as any)?.sync) {
          const { offlineDraftsManager } = await import("../../../lib/offline-drafts");
          offlineDraftsManager.saveLocalDraft(`upload_${fileId}`, {
            type: "media_upload",
            fileId,
            fileName: file.name,
            fileSize: file.size,
            mediaType,
            mimeType: detectMimeType(file.name),
            fileData: await file.arrayBuffer().then((ab) => Array.from(new Uint8Array(ab))),
            created_at: new Date().toISOString(),
          });
        }
      } catch (_) {
        // Background sync not available, proceed with regular upload
      }

      // Step 1: Request upload URL
      updateProgress(fileId, 10);
      const uploadData = await apiClient.post<UploadUrlResponse>("/media/upload-url", {
        title: file.name,
        description: "",
        media_type: mediaType,
        mime_type: detectMimeType(file.name),
        file_size: file.size,
        filename: file.name,
      });

      updateProgress(fileId, 30);

      // Step 2: Upload file to R2 / storage using presigned URL
      const uploadResponse = await fetch(uploadData.upload_url, {
        method: "PUT",
        body: file,
        headers: { "Content-Type": detectMimeType(file.name) },
      });

      if (!uploadResponse.ok) {
        throw new Error(`Storage upload failed with status ${uploadResponse.status}`);
      }

      updateProgress(fileId, 70);

      // Step 3: Complete upload (triggers processing pipeline)
      await apiClient.post(`/media/${uploadData.media_id}/upload-complete`);

      updateProgress(fileId, 90);

      // Step 4: Check milestones
      const newCount = await checkMilestones();
      if (newCount > 0) {
        updateProgress(fileId, 100);
        setSuccess(fileId);
        return;
      }

      setSuccess(fileId);
    } catch (err: any) {
      setFailed(fileId, err?.message || "Upload failed");
    }
  }, [addToQueue, updateProgress, setSuccess, setFailed, checkMilestones]);

  const handleFiles = useCallback((files: File[]) => {
    files.forEach((file) => uploadFile(file));
  }, [uploadFile]);

  const canUpload = hasPermission("media.create");

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      <div className="flex items-center gap-2 text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase tracking-wider">
        <Link href="/dashboard" className="hover:text-secondary transition-colors">
          Dashboard
        </Link>
        <span>/</span>
        <span className="text-charcoal dark:text-cream">Uploads</span>
      </div>

      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            Media Uploads
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Upload photos, documents, and media files to the platform.
          </p>
        </div>
        <div className="flex gap-2">
          {queue.length > 0 && (
            <Button variant="outline" size="sm" onClick={clearQueue}>
              Clear History
            </Button>
          )}
          {canUpload && (
            <Button variant="primary" size="sm" onClick={() => fileInputRef.current?.click()}>
              Upload Files
            </Button>
          )}
          <input
            type="file"
            ref={fileInputRef}
            onChange={(e) => { if (e.target.files) handleFiles(Array.from(e.target.files)); }}
            multiple
            className="hidden"
          />
        </div>
      </div>

      {canUpload && (
        <div className="space-y-4">
          <div>
            <label className="text-xs font-semibold text-charcoal/70 dark:text-cream/70 block mb-2">
              Select media type to upload:
            </label>
            <MediaTypeSelector
              selectedType={selectedMediaType}
              onSelect={setSelectedMediaType}
            />
          </div>

          <div
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={(e) => { e.preventDefault(); setIsDragging(false); if (e.dataTransfer.files) handleFiles(Array.from(e.dataTransfer.files)); }}
            onClick={() => fileInputRef.current?.click()}
            className={cn(
              "border-2 border-dashed rounded-lg p-12 text-center transition-all cursor-pointer",
              isDragging
                ? "border-secondary bg-secondary/5"
                : "border-charcoal/20 dark:border-cream/20 hover:border-primary/55 hover:bg-primary/5"
            )}
          >
            <span className="text-4xl block mb-3">📤</span>
            <h3 className="text-lg font-bold text-primary dark:text-cream mb-1">
              Drag & Drop Files Here
            </h3>
            <p className="text-xs text-charcoal/60 dark:text-cream/60 max-w-sm mx-auto">
              Files are uploaded, validated, virus scanned, and processed automatically.
            </p>
            {/* Mobile camera capture */}
            <div className="mt-4 flex items-center justify-center gap-3">
              <label className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary/10 text-primary text-xs font-bold cursor-pointer hover:bg-primary/20 transition-colors">
                <span>📷</span> Take Photo
                <input type="file" accept="image/*" capture="environment" onChange={(e) => { if (e.target.files) handleFiles(Array.from(e.target.files)); }} className="hidden" />
              </label>
              <label className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-sky-500/10 text-sky-500 text-xs font-bold cursor-pointer hover:bg-sky-500/20 transition-colors">
                <span>🎤</span> Record Audio
                <input type="file" accept="audio/*" capture="user" onChange={(e) => { if (e.target.files) handleFiles(Array.from(e.target.files)); }} className="hidden" />
              </label>
            </div>
          </div>
        </div>
      )}

      {!canUpload && (
        <div className="p-6 bg-charcoal/5 dark:bg-cream/5 rounded-lg text-center">
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            You don&apos;t have permission to upload files. Contact a site administrator.
          </p>
        </div>
      )}

      <div className="space-y-4">
        <h2 className="text-lg font-bold text-primary dark:text-cream pb-1 border-b border-charcoal/5 dark:border-cream/5">
          Upload Queue ({queue.length})
        </h2>

        {queue.length > 0 ? (
          <div className="border rounded-lg divide-y divide-charcoal/10 dark:divide-cream/10 bg-cream dark:bg-charcoal overflow-hidden shadow-sm">
            {queue.map((item: UploadItem) => (
              <div
                key={item.id}
                className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 transition-colors hover:bg-primary/5 dark:hover:bg-cream/5"
              >
                <div className="flex-1 min-w-0 space-y-1">
                  <div className="flex items-center gap-2.5">
                    <span className="text-sm font-bold text-charcoal dark:text-cream truncate block max-w-md">
                      {item.name}
                    </span>
                    <span className="text-xs font-mono text-charcoal/50 dark:text-cream/50 shrink-0">
                      ({formatBytes(item.size)})
                    </span>
                  </div>
                  {item.status === "uploading" && (
                    <div className="w-full max-w-md bg-charcoal/10 dark:bg-cream/10 rounded-full h-2 mt-2">
                      <div
                        className="bg-secondary h-2 rounded-full transition-all duration-300"
                        style={{ width: `${item.progress}%` }}
                      />
                    </div>
                  )}
                  {item.error && (
                    <p className="text-xs text-alert font-medium mt-1">
                      Error: {item.error}
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-3 shrink-0 self-end md:self-center">
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase border tracking-wider ${
                      item.status === "success"
                        ? "bg-accent/15 text-accent border-accent/20"
                        : item.status === "failed"
                        ? "bg-alert/15 text-alert border-alert/20"
                        : item.status === "uploading"
                        ? "bg-secondary/15 text-secondary border-secondary/20"
                        : "bg-charcoal/15 text-charcoal/50 border-charcoal/20"
                    }`}
                  >
                    {item.status}
                  </span>
                  {item.status === "uploading" && (
                    <span className="text-xs font-semibold text-secondary">
                      {item.progress}%
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16 border rounded-lg bg-cream dark:bg-charcoal glass-panel border-charcoal/10 dark:border-cream/10">
            <span className="text-3xl block mb-2">📁</span>
            <h4 className="text-sm font-bold text-charcoal/60 dark:text-cream/60">No active uploads</h4>
            <p className="text-xs text-charcoal/40 dark:text-cream/40 mt-1">
              {canUpload ? "Drag files into the dropzone above or click to upload new items." : "Contact an administrator to request upload access."}
            </p>
          </div>
        )}
      </div>
    </main>
  );
}

function formatBytes(bytes: number, decimals = 2) {
  if (bytes === 0) return "0 Bytes";
  const k = 1024;
  const dm = decimals < 0 ? 0 : decimals;
  const sizes = ["Bytes", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + " " + sizes[i];
}
