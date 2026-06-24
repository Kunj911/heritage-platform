declare module "elkjs/lib/elk.bundled.js" {
  interface ElkNodeInput {
    id: string;
    x?: number;
    y?: number;
    width?: number;
    height?: number;
    children?: ElkNodeInput[];
    edges?: ElkEdge[];
    layoutOptions?: Record<string, string>;
  }

  interface ElkNodeOutput {
    id: string;
    x: number;
    y: number;
    width: number;
    height: number;
    children?: ElkNodeOutput[];
    edges?: ElkEdge[];
  }

  interface ElkEdge {
    id: string;
    sources: string[];
    targets: string[];
  }

  interface ElkLayoutOptions {
    layoutOptions?: Record<string, string>;
  }

  class ELK {
    constructor(options?: { defaultLayoutOptions?: Record<string, string> });
    layout(node: ElkNodeInput, options?: ElkLayoutOptions): Promise<ElkNodeOutput>;
  }

  export default ELK;
}
