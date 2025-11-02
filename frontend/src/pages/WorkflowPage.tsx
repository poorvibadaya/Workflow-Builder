import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import WorkflowBuilder from '../components/workflow/WorkflowBuilder';
import ChatInterface from '../components/chat/ChatInterface';
import { workflowAPI } from '../services/api';
import { Workflow, WorkflowNode, WorkflowEdge } from '../types/workflow';
import { Node, Edge } from 'reactflow';

const WorkflowPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState<Workflow | null>(null);
  const [nodes, setNodes] = useState<WorkflowNode[]>([]);
  const [edges, setEdges] = useState<WorkflowEdge[]>([]);
  const [showChat, setShowChat] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) {
      loadWorkflow(parseInt(id));
    } else {
      // Create new workflow
      setWorkflow(null);
      setNodes([]);
      setEdges([]);
      setLoading(false);
    }
  }, [id]);

  const loadWorkflow = async (workflowId: number) => {
    try {
      const data = await workflowAPI.get(workflowId);
      setWorkflow(data);
      setNodes(data.nodes);
      setEdges(data.edges);
    } catch (error) {
      console.error('Error loading workflow:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      if (workflow?.id) {
        // Update existing workflow
        await workflowAPI.update(workflow.id, {
          name: workflow.name,
          description: workflow.description,
          nodes,
          edges,
        });
        alert('Workflow saved successfully!');
      } else {
        // Create new workflow
        const name = prompt('Enter workflow name:');
        if (name) {
          const newWorkflow = await workflowAPI.create({
            name,
            description: '',
            nodes,
            edges,
          });
          setWorkflow(newWorkflow);
          navigate(`/workflow/${newWorkflow.id}`);
          alert('Workflow created successfully!');
        }
      }
    } catch (error: any) {
      console.error('Error saving workflow:', error);
      
      // Extract error message properly
      let errorMessage = 'Error saving workflow';
      
      if (error?.response?.data?.detail) {
        const detail = error.response.data.detail;
        
        // Handle different error detail formats
        if (typeof detail === 'string') {
          errorMessage = detail;
        } else if (typeof detail === 'object') {
          // If detail is an object with errors array
          if (detail.errors && Array.isArray(detail.errors)) {
            errorMessage = `Validation failed:\n${detail.errors.join('\n')}`;
          } else if (detail.message) {
            errorMessage = detail.message;
            if (detail.errors && Array.isArray(detail.errors)) {
              errorMessage += `\n${detail.errors.join('\n')}`;
            }
          } else {
            errorMessage = JSON.stringify(detail, null, 2);
          }
        }
      } else if (error?.message) {
        errorMessage = error.message;
      }
      
      alert(`Error saving workflow:\n${errorMessage}`);
    }
  };

  const handleExecute = () => {
    if (!workflow?.id) {
      alert('Please save the workflow first');
      return;
    }
    
    // Validate workflow
    workflowAPI.validate(workflow.id).then((validation) => {
      if (validation.valid) {
        setShowChat(true);
      } else {
        alert(`Workflow validation failed: ${validation.errors.join(', ')}`);
      }
    }).catch((error) => {
      console.error('Error validating workflow:', error);
      alert('Error validating workflow');
    });
  };

  const handleNodesChange = (updatedNodes: Node[]) => {
    const workflowNodes: WorkflowNode[] = updatedNodes.map((node) => ({
      id: node.id,
      type: node.type || 'default',
      position: node.position,
      data: node.data,
    }));
    setNodes(workflowNodes);
  };

  const handleEdgesChange = (updatedEdges: Edge[]) => {
    const workflowEdges: WorkflowEdge[] = updatedEdges.map((edge) => ({
      id: edge.id,
      source: edge.source,
      target: edge.target,
      type: edge.type,
      animated: edge.animated,
    }));
    setEdges(workflowEdges);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <>
      <WorkflowBuilder
        nodes={nodes}
        edges={edges}
        onNodesChange={handleNodesChange}
        onEdgesChange={handleEdgesChange}
        onSave={handleSave}
        onExecute={handleExecute}
      />
      {showChat && workflow?.id && (
        <ChatInterface
          workflowId={workflow.id}
          onClose={() => setShowChat(false)}
        />
      )}
    </>
  );
};

export default WorkflowPage;

