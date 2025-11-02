export interface NodeData {
  label: string;
  type: 'userQuery' | 'knowledgeBase' | 'llmEngine' | 'output';
  config?: any;
}

export interface WorkflowNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: NodeData;
}

export interface WorkflowEdge {
  id: string;
  source: string;
  target: string;
  type?: string;
  animated?: boolean;
}

export interface Workflow {
  id: number;
  name: string;
  description?: string;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  created_at: string;
  updated_at: string;
}

export interface ComponentConfig {
  [key: string]: any;
}

