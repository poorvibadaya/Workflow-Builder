import React, { useState, useCallback, useRef } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Background,
  Controls,
  MiniMap,
  addEdge,
  Connection,
  useNodesState,
  useEdgesState,
  MarkerType,
  NodeTypes,
  Handle,
  Position,
} from 'reactflow';
import 'reactflow/dist/style.css';
import ComponentLibrary from './ComponentLibrary';
import ConfigurationPanel from '../config/ConfigurationPanel';
import { WorkflowNode, WorkflowEdge, NodeData } from '../../types/workflow';

// Custom Node Components
function UserQueryNode({ data }: { data: NodeData }) {
  return (
    <div className="px-4 py-2 shadow-md rounded-md bg-white border-2 border-blue-500 relative">
      <Handle type="target" position={Position.Top} isConnectable />
      <div className="flex">
        <div className="rounded-full w-12 h-12 flex items-center justify-center bg-blue-100">
          <span className="text-blue-600 font-bold">Q</span>
        </div>
        <div className="ml-2">
          <div className="text-lg font-bold">{data.label}</div>
          <div className="text-xs text-gray-500">User Query</div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} isConnectable />
    </div>
  );
}

function KnowledgeBaseNode({ data }: { data: NodeData }) {
  return (
    <div className="px-4 py-2 shadow-md rounded-md bg-white border-2 border-green-500 relative">
      <Handle type="target" position={Position.Top} isConnectable />
      <div className="flex">
        <div className="rounded-full w-12 h-12 flex items-center justify-center bg-green-100">
          <span className="text-green-600 font-bold">KB</span>
        </div>
        <div className="ml-2">
          <div className="text-lg font-bold">{data.label}</div>
          <div className="text-xs text-gray-500">Knowledge Base</div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} isConnectable />
    </div>
  );
}

function LLMEngineNode({ data }: { data: NodeData }) {
  return (
    <div className="px-4 py-2 shadow-md rounded-md bg-white border-2 border-purple-500 relative">
      <Handle type="target" position={Position.Top} isConnectable />
      <div className="flex">
        <div className="rounded-full w-12 h-12 flex items-center justify-center bg-purple-100">
          <span className="text-purple-600 font-bold">LLM</span>
        </div>
        <div className="ml-2">
          <div className="text-lg font-bold">{data.label}</div>
          <div className="text-xs text-gray-500">LLM Engine</div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} isConnectable />
    </div>
  );
}

function OutputNode({ data }: { data: NodeData }) {
  return (
    <div className="px-4 py-2 shadow-md rounded-md bg-white border-2 border-orange-500 relative">
      <Handle type="target" position={Position.Top} isConnectable />
      <div className="flex">
        <div className="rounded-full w-12 h-12 flex items-center justify-center bg-orange-100">
          <span className="text-orange-600 font-bold">O</span>
        </div>
        <div className="ml-2">
          <div className="text-lg font-bold">{data.label}</div>
          <div className="text-xs text-gray-500">Output</div>
        </div>
      </div>
      <Handle type="source" position={Position.Bottom} isConnectable={false} />
    </div>
  );
}

const nodeTypes: NodeTypes = {
  userQuery: UserQueryNode,
  knowledgeBase: KnowledgeBaseNode,
  llmEngine: LLMEngineNode,
  output: OutputNode,
};

interface WorkflowBuilderProps {
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  onNodesChange: (nodes: Node[]) => void;
  onEdgesChange: (edges: Edge[]) => void;
  onSave?: () => void;
  onExecute?: () => void;
}

const WorkflowBuilder: React.FC<WorkflowBuilderProps> = ({
  nodes,
  edges,
  onNodesChange,
  onEdgesChange,
  onSave,
  onExecute,
}) => {
  const [reactFlowNodes, setReactFlowNodes, onNodesStateChange] = useNodesState(nodes);
  const [reactFlowEdges, setReactFlowEdges, onEdgesStateChange] = useEdgesState(edges);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [showComponentLibrary, setShowComponentLibrary] = useState(true);
  const [showConfigPanel, setShowConfigPanel] = useState(false);
  const reactFlowWrapper = useRef<HTMLDivElement>(null);

  const onConnect = useCallback(
    (params: Connection) => {
      const newEdge = {
        ...params,
        id: `edge-${params.source}-${params.target}`,
        type: 'smoothstep',
        animated: true,
        markerEnd: {
          type: MarkerType.ArrowClosed,
        },
      };
      setReactFlowEdges((eds) => addEdge(newEdge as Edge, eds));
    },
    [setReactFlowEdges]
  );

  const onNodeClick = useCallback((event: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
    setShowConfigPanel(true);
  }, []);

  const onPaneClick = useCallback(() => {
    setSelectedNode(null);
    setShowConfigPanel(false);
  }, []);

  const onNodeDragStop = useCallback(() => {
    // Sync React Flow nodes with parent nodes
    const updatedNodes = reactFlowNodes.map((node) => ({
      id: node.id,
      type: node.type || 'default',
      position: node.position,
      data: node.data,
    }));
    onNodesChange(updatedNodes as Node[]);
  }, [reactFlowNodes, onNodesChange]);

  const handleAddNode = useCallback((type: string, label: string) => {
    const newNode: Node = {
      id: `${type}-${Date.now()}`,
      type: type,
      position: {
        x: Math.random() * 400 + 100,
        y: Math.random() * 400 + 100,
      },
      data: {
        label,
        type: type as NodeData['type'],
      },
    };
    setReactFlowNodes((nds) => [...nds, newNode]);
  }, [setReactFlowNodes]);

  const handleConfigUpdate = useCallback((config: any) => {
    if (selectedNode) {
      const updatedNodes = reactFlowNodes.map((node) => {
        if (node.id === selectedNode.id) {
          return {
            ...node,
            data: {
              ...node.data,
              config,
            },
          };
        }
        return node;
      });
      setReactFlowNodes(updatedNodes);
      
      // Update parent nodes
      const updated = updatedNodes.map((node) => ({
        id: node.id,
        type: node.type || 'default',
        position: node.position,
        data: node.data,
      }));
      onNodesChange(updated as Node[]);
    }
  }, [selectedNode, reactFlowNodes, setReactFlowNodes, onNodesChange]);

  return (
    <div className="flex h-screen bg-gray-100">
      {showComponentLibrary && (
        <ComponentLibrary onAddNode={handleAddNode} />
      )}
      
      <div className="flex-1 flex flex-col">
        <div className="bg-white shadow-sm p-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-800">Workflow Builder</h1>
          <div className="flex gap-2">
            <button
              onClick={() => setShowComponentLibrary(!showComponentLibrary)}
              className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
            >
              {showComponentLibrary ? 'Hide' : 'Show'} Components
            </button>
            <button
              onClick={onSave}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600"
            >
              Save Workflow
            </button>
            <button
              onClick={onExecute}
              className="px-4 py-2 bg-purple-500 text-white rounded hover:bg-purple-600"
            >
              Chat with Stack
            </button>
          </div>
        </div>

        <div ref={reactFlowWrapper} className="flex-1">
          <ReactFlow
            nodes={reactFlowNodes}
            edges={reactFlowEdges}
            onNodesChange={(changes) => {
              onNodesStateChange(changes);
              const updated = reactFlowNodes.map((node) => ({
                id: node.id,
                type: node.type || 'default',
                position: node.position,
                data: node.data,
              }));
              onNodesChange(updated as Node[]);
            }}
            onEdgesChange={(changes) => {
              onEdgesStateChange(changes);
              const updated = reactFlowEdges.map((edge) => ({
                id: edge.id,
                source: edge.source,
                target: edge.target,
                type: edge.type,
              }));
              onEdgesChange(updated as Edge[]);
            }}
            onConnect={onConnect}
            onNodeClick={onNodeClick}
            onPaneClick={onPaneClick}
            onNodeDragStop={onNodeDragStop}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>
      </div>

      {showConfigPanel && selectedNode && (
        <ConfigurationPanel
          node={selectedNode}
          onUpdate={handleConfigUpdate}
          onClose={() => {
            setShowConfigPanel(false);
            setSelectedNode(null);
          }}
        />
      )}
    </div>
  );
};

export default WorkflowBuilder;

