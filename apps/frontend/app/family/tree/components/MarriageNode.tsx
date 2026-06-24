import { memo } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { COLORS, NODE_DIMENSIONS } from "../utils/constants";

const W = NODE_DIMENSIONS.MARRIAGE.width;
const H = NODE_DIMENSIONS.MARRIAGE.height;

function MarriageNodeInner({ selected }: NodeProps) {
  return (
    <div
      className="flex items-center justify-center transition-all duration-150"
      style={{
        width: W,
        height: H,
        borderRadius: "50%",
        backgroundColor: selected ? COLORS.HIGHLIGHT : "#475569",
        border: `2px solid ${selected ? COLORS.HIGHLIGHT : COLORS.TEXT_MUTED}`,
        boxShadow: selected
          ? `0 0 0 2px ${COLORS.HIGHLIGHT}, 0 0 12px ${COLORS.HIGHLIGHT}66`
          : "0 1px 3px rgba(0,0,0,0.3)",
        cursor: "default",
      }}
    >
      <span className="text-white text-[11px] font-bold leading-none select-none">
        {"\u26AD"}
      </span>
      <Handle type="target" position={Position.Left} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="source" position={Position.Right} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="source" position={Position.Bottom} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="target" position={Position.Top} style={{ opacity: 0, width: 0, height: 0 }} />
    </div>
  );
}

export default memo(MarriageNodeInner);
