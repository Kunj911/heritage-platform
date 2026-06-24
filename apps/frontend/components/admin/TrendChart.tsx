"use client";

import React, { useState, useMemo } from "react";
import { MetricPoint } from "@/services/admin";

interface TrendChartProps {
  title: string;
  points: MetricPoint[];
  metricName: string;
  type?: "line" | "bar";
  height?: number;
}

export const TrendChart: React.FC<TrendChartProps> = ({
  title,
  points,
  metricName,
  type = "line",
  height = 240,
}) => {
  const [hoveredPoint, setHoveredPoint] = useState<MetricPoint | null>(null);
  const [tooltipPos, setTooltipPos] = useState({ x: 0, y: 0 });

  // Map values
  const values = useMemo(() => points.map((p) => p.value), [points]);
  const maxValue = useMemo(() => Math.max(...values, 10), [values]);
  const minValue = useMemo(() => Math.min(...values, 0), [values]);
  const valueRange = maxValue - minValue;

  // Render variables
  const padding = 40;
  const chartWidth = 600;
  const chartHeight = height;

  const pointsCount = points.length;

  const scaledPoints = useMemo(() => {
    return points.map((pt, i) => {
      const x = padding + (i / Math.max(pointsCount - 1, 1)) * (chartWidth - 2 * padding);
      // Invert Y axis for screen space
      const y =
        chartHeight -
        padding -
        ((pt.value - minValue) / Math.max(valueRange, 1)) * (chartHeight - 2 * padding);
      return { x, y, original: pt };
    });
  }, [points, pointsCount, minValue, valueRange, chartHeight]);

  const linePath = useMemo(() => {
    if (scaledPoints.length === 0) return "";
    return scaledPoints.map((pt, i) => `${i === 0 ? "M" : "L"} ${pt.x} ${pt.y}`).join(" ");
  }, [scaledPoints]);

  const areaPath = useMemo(() => {
    if (scaledPoints.length === 0) return "";
    const firstX = scaledPoints[0].x;
    const lastX = scaledPoints[scaledPoints.length - 1].x;
    const baseY = chartHeight - padding;
    return `${linePath} L ${lastX} ${baseY} L ${firstX} ${baseY} Z`;
  }, [scaledPoints, linePath, chartHeight]);

  const gridLines = useMemo(() => {
    const lines = [];
    const stepCount = 4;
    for (let i = 0; i <= stepCount; i++) {
      const val = minValue + (valueRange / stepCount) * i;
      const y =
        chartHeight -
        padding -
        ((val - minValue) / Math.max(valueRange, 1)) * (chartHeight - 2 * padding);
      lines.push({ y, value: val });
    }
    return lines;
  }, [minValue, valueRange, chartHeight]);

  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement | SVGCircleElement | SVGRectElement>, idx: number) => {
    const pt = scaledPoints[idx];
    if (!pt) return;
    const svg = (e.currentTarget as SVGSVGElement).ownerSVGElement || (e.currentTarget.closest("svg") as SVGSVGElement | null);
    if (!svg) return;
    const rect = svg.getBoundingClientRect();
    const xRatio = rect.width / chartWidth;
    const yRatio = rect.height / chartHeight;
    setHoveredPoint(pt.original);
    setTooltipPos({
      x: pt.x * xRatio,
      y: pt.y * yRatio - 40,
    });
  };

  return (
    <div className="relative border border-charcoal/10 dark:border-cream/10 rounded-lg p-5 shadow-sm glass-panel bg-white/5">
      <div className="flex justify-between items-center mb-4">
        <h4 className="text-sm uppercase tracking-wider text-charcoal/65 dark:text-cream/65 font-display font-medium">
          {title}
        </h4>
        <span className="text-xs text-secondary font-semibold font-display bg-secondary/10 px-2 py-0.5 rounded">
          {metricName}
        </span>
      </div>

      {points.length === 0 ? (
        <div
          style={{ height: `${chartHeight - 40}px` }}
          className="flex items-center justify-center text-xs text-charcoal/40 dark:text-cream/40"
        >
          No data points available
        </div>
      ) : (
        <div className="relative">
          <svg
            viewBox={`0 0 ${chartWidth} ${chartHeight}`}
            className="w-full h-auto overflow-visible"
            onMouseLeave={() => setHoveredPoint(null)}
          >
            <defs>
              <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--color-primary-terracotta)" stopOpacity="0.4" />
                <stop offset="100%" stopColor="var(--color-primary-terracotta)" stopOpacity="0.0" />
              </linearGradient>
              <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--color-secondary-brass)" stopOpacity="0.8" />
                <stop offset="100%" stopColor="var(--color-secondary-brass)" stopOpacity="0.2" />
              </linearGradient>
            </defs>

            {/* Grid Lines */}
            {gridLines.map((line, i) => (
              <g key={i} className="opacity-10">
                <line
                  x1={padding}
                  y1={line.y}
                  x2={chartWidth - padding}
                  y2={line.y}
                  stroke="currentColor"
                  strokeWidth="1"
                  strokeDasharray="4,4"
                />
                <text
                  x={padding - 5}
                  y={line.y + 4}
                  textAnchor="end"
                  fontSize="10"
                  className="fill-current font-medium"
                >
                  {Math.round(line.value)}
                </text>
              </g>
            ))}

            {/* Chart Types */}
            {type === "line" ? (
              <>
                {/* Area under the line */}
                <path d={areaPath} fill="url(#areaGradient)" />
                {/* The main stroke line */}
                <path
                  d={linePath}
                  fill="none"
                  stroke="var(--color-primary-terracotta)"
                  strokeWidth="3"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="transition-all duration-300"
                />

                {/* Hotspot/Interactive Circles */}
                {scaledPoints.map((pt, i) => (
                  <circle
                    key={i}
                    cx={pt.x}
                    cy={pt.y}
                    r={hoveredPoint === pt.original ? 6 : 4}
                    fill="var(--color-secondary-brass)"
                    stroke="var(--color-bg-warm-cream)"
                    strokeWidth={hoveredPoint === pt.original ? 2 : 1}
                    className="cursor-pointer transition-all duration-150"
                    onMouseMove={(e) => handleMouseMove(e, i)}
                  />
                ))}
              </>
            ) : (
              <>
                {/* Bar Chart representation */}
                {scaledPoints.map((pt, i) => {
                  const barWidth = Math.max(
                    ((chartWidth - 2 * padding) / pointsCount) * 0.7,
                    6
                  );
                  const barHeight = chartHeight - padding - pt.y;
                  const x = pt.x - barWidth / 2;
                  return (
                    <rect
                      key={i}
                      x={x}
                      y={pt.y}
                      width={barWidth}
                      height={Math.max(barHeight, 2)}
                      fill="url(#barGradient)"
                      rx="2"
                      className="cursor-pointer hover:opacity-85 transition-opacity duration-150"
                      onMouseMove={(e) => handleMouseMove(e, i)}
                    />
                  );
                })}
              </>
            )}

            {/* Bottom X labels */}
            {pointsCount > 0 && (
              <g className="opacity-45" fontSize="10">
                <text
                  x={padding}
                  y={chartHeight - 15}
                  textAnchor="start"
                  className="fill-current"
                >
                  {new Date(points[0].timestamp).toLocaleDateString(undefined, {
                    month: "short",
                    day: "numeric",
                  })}
                </text>
                <text
                  x={chartWidth - padding}
                  y={chartHeight - 15}
                  textAnchor="end"
                  className="fill-current"
                >
                  {new Date(points[pointsCount - 1].timestamp).toLocaleDateString(undefined, {
                    month: "short",
                    day: "numeric",
                  })}
                </text>
              </g>
            )}
          </svg>

          {/* Interactive HTML Tooltip */}
          {hoveredPoint && (
            <div
              style={{
                left: `${tooltipPos.x}px`,
                top: `${tooltipPos.y}px`,
                transform: "translateX(-50%)",
              }}
              className="absolute z-20 pointer-events-none bg-charcoal text-cream text-[11px] px-2.5 py-1.5 rounded shadow-lg border border-cream/10 font-sans leading-tight space-y-0.5"
            >
              <div className="font-semibold">{hoveredPoint.value.toLocaleString()}</div>
              <div className="opacity-60">
                {new Date(hoveredPoint.timestamp).toLocaleDateString(undefined, {
                  month: "short",
                  day: "numeric",
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
