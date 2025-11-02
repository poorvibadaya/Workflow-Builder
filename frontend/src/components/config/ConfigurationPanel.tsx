import React, { useState, useEffect } from 'react';
import { Node } from 'reactflow';
import { NodeData } from '../../types/workflow';

interface ConfigurationPanelProps {
  node: Node;
  onUpdate: (config: any) => void;
  onClose: () => void;
}

const ConfigurationPanel: React.FC<ConfigurationPanelProps> = ({ node, onUpdate, onClose }) => {
  const [config, setConfig] = useState(node.data.config || {});

  useEffect(() => {
    setConfig(node.data.config || {});
  }, [node]);

  const handleUpdate = (key: string, value: any) => {
    const newConfig = { ...config, [key]: value };
    setConfig(newConfig);
    onUpdate(newConfig);
  };

  const renderConfigFields = () => {
    const nodeType = node.data.type;

    switch (nodeType) {
      case 'userQuery':
        return (
          <div className="space-y-4">
            <p className="text-sm text-gray-600">User Query component accepts queries from users.</p>
          </div>
        );

      case 'knowledgeBase':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Top K Results
              </label>
              <input
                type="number"
                min="1"
                max="20"
                value={config.top_k || 5}
                onChange={(e) => handleUpdate('top_k', parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Embedding Model
              </label>
              <select
                value={config.embedding_model || 'openai'}
                onChange={(e) => handleUpdate('embedding_model', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="openai">OpenAI</option>
                <option value="gemini">Gemini</option>
              </select>
            </div>
          </div>
        );

      case 'llmEngine':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                LLM Provider
              </label>
              <select
                value={config.llm_model || 'openai'}
                onChange={(e) => handleUpdate('llm_model', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="openai">OpenAI</option>
                <option value="gemini">Gemini</option>
              </select>
            </div>
            {config.llm_model === 'openai' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Model Name
                </label>
                <select
                  value={config.model_name || 'gpt-3.5-turbo'}
                  onChange={(e) => handleUpdate('model_name', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
                  <option value="gpt-4">GPT-4</option>
                  <option value="gpt-4-turbo">GPT-4 Turbo</option>
                </select>
              </div>
            )}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Temperature
              </label>
              <input
                type="number"
                min="0"
                max="2"
                step="0.1"
                value={config.temperature || 0.7}
                onChange={(e) => handleUpdate('temperature', parseFloat(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Max Tokens
              </label>
              <input
                type="number"
                min="100"
                max="4000"
                value={config.max_tokens || 1000}
                onChange={(e) => handleUpdate('max_tokens', parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Custom Prompt (Optional)
              </label>
              <textarea
                value={config.prompt || ''}
                onChange={(e) => handleUpdate('prompt', e.target.value)}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
                placeholder="Enter custom system prompt..."
              />
            </div>
            <div className="flex items-center">
              <input
                type="checkbox"
                id="use_web_search"
                checked={config.use_web_search || false}
                onChange={(e) => handleUpdate('use_web_search', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="use_web_search" className="text-sm font-medium text-gray-700">
                Enable Web Search
              </label>
            </div>
            {config.use_web_search && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Web Search Provider
                </label>
                <select
                  value={config.web_search_provider || 'serpapi'}
                  onChange={(e) => handleUpdate('web_search_provider', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value="serpapi">SerpAPI</option>
                  <option value="brave">Brave Search</option>
                </select>
              </div>
            )}
            {config.use_web_search && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Number of Search Results
                </label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={config.web_search_results || 5}
                  onChange={(e) => handleUpdate('web_search_results', parseInt(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>
            )}
          </div>
        );

      case 'output':
        return (
          <div className="space-y-4">
            <p className="text-sm text-gray-600">Output component displays the final response to users.</p>
          </div>
        );

      default:
        return <div>No configuration available</div>;
    }
  };

  return (
    <div className="w-80 bg-white shadow-lg h-full overflow-y-auto">
      <div className="p-4 border-b flex items-center justify-between">
        <h2 className="text-lg font-bold text-gray-800">Configuration</h2>
        <button
          onClick={onClose}
          className="text-gray-500 hover:text-gray-700"
        >
          ✕
        </button>
      </div>
      <div className="p-4">
        <div className="mb-4">
          <h3 className="text-sm font-medium text-gray-700 mb-1">Node Type</h3>
          <p className="text-sm text-gray-600">{node.data.type}</p>
        </div>
        {renderConfigFields()}
      </div>
    </div>
  );
};

export default ConfigurationPanel;

