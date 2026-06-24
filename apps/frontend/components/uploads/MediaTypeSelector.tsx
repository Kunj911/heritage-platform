"use client";

import React from "react";
import { useAuthStore } from "../../stores/auth";

interface MediaTypeOption {
  value: string;
  label: string;
  icon: string;
  permission: string;
  description: string;
}

const MEDIA_TYPE_OPTIONS: MediaTypeOption[] = [
  {
    value: "image",
    label: "Photos",
    icon: "🖼",
    permission: "media.create.image",
    description: "JPG, PNG, GIF, WebP",
  },
  {
    value: "document",
    label: "Documents",
    icon: "📄",
    permission: "media.create.document",
    description: "PDF, DOC, DOCX, TXT",
  },
  {
    value: "audio",
    label: "Audio",
    icon: "🎵",
    permission: "media.create.audio",
    description: "MP3, WAV, M4A, FLAC",
  },
  {
    value: "video",
    label: "Video",
    icon: "🎬",
    permission: "media.create.video",
    description: "MP4, MKV, MOV, WebM",
  },
  {
    value: "model_3d",
    label: "3D Models",
    icon: "🧊",
    permission: "media.create.model_3d",
    description: "GLB, GLTF, OBJ, STL",
  },
];

interface MediaTypeSelectorProps {
  selectedType: string;
  onSelect: (type: string) => void;
}

export function MediaTypeSelector({ selectedType, onSelect }: MediaTypeSelectorProps) {
  const hasPermission = useAuthStore((s) => s.hasPermission);

  const allowedTypes = MEDIA_TYPE_OPTIONS.filter(
    (opt) => hasPermission(opt.permission)
  );

  if (allowedTypes.length === 0) {
    return (
      <div className="p-4 bg-charcoal/5 dark:bg-cream/5 rounded-lg text-center">
        <p className="text-sm text-charcoal/60 dark:text-cream/60">
          You don&apos;t have permission to upload any media types.
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
      {allowedTypes.map((opt) => (
        <button
          key={opt.value}
          type="button"
          onClick={() => onSelect(opt.value)}
          className={`p-3 rounded-lg border text-center transition-all ${
            selectedType === opt.value
              ? "border-secondary bg-secondary/10 text-secondary"
              : "border-charcoal/10 dark:border-cream/10 hover:border-primary/30"
          }`}
        >
          <span className="text-xl block mb-1">{opt.icon}</span>
          <span className="text-xs font-bold block">{opt.label}</span>
          <span className="text-[10px] text-charcoal/50 dark:text-cream/50 block mt-0.5">
            {opt.description}
          </span>
        </button>
      ))}
    </div>
  );
}
