import { memo, useCallback, useEffect, useState } from "react";
import { useReactFlow, useOnViewportChange } from "@xyflow/react";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { COLORS } from "../utils/constants";

interface ControlsPanelProps {
  totalPersons: number;
  totalMarriages: number;
  totalGenerations: number;
  onFitView: () => void;
  onCenterRoot: () => void;
  focusMode: boolean;
}

function ControlsPanelInner({
  totalPersons,
  totalMarriages,
  totalGenerations,
  onFitView,
  onCenterRoot,
  focusMode,
}: ControlsPanelProps) {
  const reactFlow = useReactFlow();
  const toggleFocusMode = useFamilyTreeStore((s) => s.toggleFocusMode);
  const toggleFilters = useFamilyTreeStore((s) => s.toggleFilters);
  const showFilters = useFamilyTreeStore((s) => s.showFilters);
  const toggleExplorer = useFamilyTreeStore((s) => s.toggleExplorer);
  const expandAllGenerations = useFamilyTreeStore((s) => s.expandAllGenerations);
  const collapseAllGenerations = useFamilyTreeStore((s) => s.collapseAllGenerations);
  const [zoomLevel, setZoomLevel] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [fullscreenAvailable, setFullscreenAvailable] = useState(false);

  useEffect(() => {
    setFullscreenAvailable(typeof document !== "undefined" && !!document.documentElement.requestFullscreen);
  }, []);

  useEffect(() => {
    const handler = () => setIsFullscreen(!!document.fullscreenElement);
    document.addEventListener("fullscreenchange", handler);
    return () => document.removeEventListener("fullscreenchange", handler);
  }, []);

  useOnViewportChange({
    onChange: (viewport) => setZoomLevel(Math.round(viewport.zoom * 100)),
  });

  const handleZoomIn = useCallback(() => reactFlow.zoomIn({ duration: 200 }), [reactFlow]);
  const handleZoomOut = useCallback(() => reactFlow.zoomOut({ duration: 200 }), [reactFlow]);

  const handleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  }, []);

  const btnBase = "text-[10px] px-2 py-1 rounded transition-colors";
  const btnInactive = "text-slate-400 hover:text-white hover:bg-slate-700";
  const btnActive = "bg-amber-500/20 text-amber-400";

  return (
    <div
      className="absolute bottom-6 left-1/2 -translate-x-1/2 z-20 flex items-center gap-2 px-3 py-2 rounded-xl shadow-2xl"
      style={{ backgroundColor: COLORS.BG_PANEL, border: `1px solid ${COLORS.CARD_BORDER}` }}
    >
      {/* Stats */}
      <div className="flex items-center gap-2 pr-3 border-r border-slate-600">
        <span className="text-[10px] text-slate-400 whitespace-nowrap">
          <span className="text-white font-semibold">{totalPersons}</span> members
        </span>
        <span className="text-[10px] text-slate-400 whitespace-nowrap">
          <span className="text-white font-semibold">{totalMarriages}</span> marriages
        </span>
        <span className="text-[10px] text-slate-400 whitespace-nowrap">
          <span className="text-white font-semibold">{totalGenerations}</span> gen
        </span>
      </div>

      {/* Zoom */}
      <button onClick={handleZoomOut} className={`${btnBase} ${btnInactive}`} title="Zoom Out">&minus;</button>
      <span className="text-[10px] text-slate-500 w-8 text-center font-mono">{zoomLevel}%</span>
      <button onClick={handleZoomIn} className={`${btnBase} ${btnInactive}`} title="Zoom In">+</button>

      <div className="w-px h-4 bg-slate-600" />

      {/* Fit / Center */}
      <button onClick={onFitView} className={`${btnBase} ${btnInactive}`} title="Fit All">Fit</button>
      <button onClick={onCenterRoot} className={`${btnBase} ${btnInactive}`} title="Center on Root">Center</button>

      <div className="w-px h-4 bg-slate-600" />

      {/* Expand / Collapse */}
      <button onClick={expandAllGenerations} className={`${btnBase} ${btnInactive}`} title="Expand All Generations">
        Expand
      </button>
      <button onClick={collapseAllGenerations} className={`${btnBase} ${btnInactive}`} title="Collapse All Generations">
        Collapse
      </button>

      <div className="w-px h-4 bg-slate-600" />

      {/* Labels */}
      <button
        onClick={toggleFilters}
        className={`${btnBase} ${showFilters ? btnActive : btnInactive}`}
        title="Toggle Generation Labels"
      >
        Labels
      </button>

      {/* Focus */}
      <button
        onClick={toggleFocusMode}
        className={`${btnBase} ${focusMode ? btnActive : btnInactive}`}
        title="Focus Mode - dim non-relatives"
      >
        Focus
      </button>

      {/* Explorer */}
      <button onClick={toggleExplorer} className={`${btnBase} ${btnInactive}`} title="Toggle Explorer Panel">
        Details
      </button>

      {/* Fullscreen */}
      {fullscreenAvailable && (
        <>
          <div className="w-px h-4 bg-slate-600" />
          <button
            onClick={handleFullscreen}
            className={`${btnBase} ${isFullscreen ? btnActive : btnInactive}`}
            title={isFullscreen ? "Exit Fullscreen" : "Fullscreen"}
          >
            {isFullscreen ? "Exit FS" : "Fullscreen"}
          </button>
        </>
      )}
    </div>
  );
}

export default memo(ControlsPanelInner);
