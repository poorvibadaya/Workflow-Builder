import React from 'react';
import { FiDatabase, FiMessageSquare, FiCpu, FiArrowRight } from 'react-icons/fi';

interface ComponentLibraryProps {
  onAddNode: (type: string, label: string) => void;
}

const ComponentLibrary: React.FC<ComponentLibraryProps> = ({ onAddNode }) => {
  const components = [
    {
      type: 'userQuery',
      label: 'User Query',
      icon: <FiMessageSquare className="w-6 h-6" />,
      description: 'Accepts user queries via a simple interface',
      color: 'blue',
    },
    {
      type: 'knowledgeBase',
      label: 'Knowledge Base',
      icon: <FiDatabase className="w-6 h-6" />,
      description: 'Upload and process documents, retrieve relevant context',
      color: 'green',
    },
    {
      type: 'llmEngine',
      label: 'LLM Engine',
      icon: <FiCpu className="w-6 h-6" />,
      description: 'Generate responses using LLM with optional web search',
      color: 'purple',
    },
    {
      type: 'output',
      label: 'Output',
      icon: <FiArrowRight className="w-6 h-6" />,
      description: 'Display final response to the user',
      color: 'orange',
    },
  ];

  const handleDragStart = (e: React.DragEvent, type: string, label: string) => {
    e.dataTransfer.setData('application/reactflow', JSON.stringify({ type, label }));
    e.dataTransfer.effectAllowed = 'move';
  };

  return (
    <div className="w-64 bg-white shadow-lg h-full overflow-y-auto">
      <div className="p-4 border-b">
        <h2 className="text-lg font-bold text-gray-800">Component Library</h2>
        <p className="text-sm text-gray-500">Drag components to canvas</p>
      </div>
      <div className="p-2">
        {components.map((component) => (
          <div
            key={component.type}
            draggable
            onDragStart={(e) => handleDragStart(e, component.type, component.label)}
            onClick={() => onAddNode(component.type, component.label)}
            className={`mb-2 p-3 border-2 border-${component.color}-300 rounded-lg cursor-move hover:bg-${component.color}-50 transition-colors`}
          >
            <div className="flex items-center mb-2">
              <div className={`text-${component.color}-600 mr-2`}>
                {component.icon}
              </div>
              <h3 className="font-semibold text-gray-800">{component.label}</h3>
            </div>
            <p className="text-xs text-gray-500">{component.description}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ComponentLibrary;

