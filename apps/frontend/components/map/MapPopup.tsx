// apps/frontend/components/map/MapPopup.tsx

"use client";

import React from "react";
import Link from "next/link";
import { HeritageAsset } from "../../types";
import { Button } from "../ui/Button";

interface MapPopupProps {
  asset: HeritageAsset;
  onSave?: () => void;
}

export const MapPopup: React.FC<MapPopupProps> = ({ asset, onSave }) => {
  return (
    <div className="w-56 p-2 text-left space-y-2.5">
      {/* Thumbnail placeholder */}
      <div className="w-full h-24 bg-primary/10 rounded-md overflow-hidden relative">
        <div className="absolute inset-0 bg-gradient-to-tr from-primary/20 to-secondary/20" />
        <div className="absolute bottom-1.5 left-1.5 px-1.5 py-0.5 bg-black/60 text-[10px] font-bold text-white uppercase rounded">
          {asset.heritage_type}
        </div>
      </div>

      <div className="space-y-1">
        <h4 className="text-xs sm:text-sm font-bold text-primary dark:text-cream leading-tight truncate">
          {asset.title}
        </h4>
        {asset.historical_period && (
          <span className="text-[10px] text-secondary font-semibold uppercase block">
            {asset.historical_period.name}
          </span>
        )}
        {asset.location && (
          <span className="text-[10px] text-charcoal/60 dark:text-cream/60 truncate block">
            📍 {asset.location.address || `${asset.location.latitude.toFixed(3)}, ${asset.location.longitude.toFixed(3)}`}
          </span>
        )}
      </div>

      <div className="flex gap-1.5 pt-1 border-t border-charcoal/5 dark:border-cream/5">
        <Link href={`/heritage/${asset.slug}`} className="flex-1">
          <Button variant="primary" size="sm" className="w-full text-[10px] py-1 px-2">
            View details
          </Button>
        </Link>
        {onSave && (
          <button
            onClick={onSave}
            title="Bookmark Asset"
            className="p-1 rounded border border-charcoal/20 hover:bg-charcoal/5 dark:border-cream/20 dark:hover:bg-cream/5"
          >
            ⭐
          </button>
        )}
      </div>
    </div>
  );
};
