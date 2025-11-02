import React, { useState, useEffect, useRef } from 'react';
import { FiSend } from 'react-icons/fi';
import { workflowAPI, chatAPI } from '../../services/api';

interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
}

interface ChatInterfaceProps {
  workflowId: number;
  onClose: () => void;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ workflowId, onClose }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    initializeSession();
  }, [workflowId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const initializeSession = async () => {
    try {
      const session = await chatAPI.createSession(workflowId, `Chat Session ${new Date().toLocaleTimeString()}`);
      setSessionId(session.id);
      
      // Load existing messages if any
      const existingMessages = await chatAPI.getMessages(session.id);
      setMessages(existingMessages);
    } catch (error) {
      console.error('Error initializing session:', error);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    setLoading(true);

    // Add user message to UI immediately
    setMessages((prev) => [
      ...prev,
      {
        id: Date.now(),
        role: 'user',
        content: userMessage,
        created_at: new Date().toISOString(),
      },
    ]);

    try {
      const response = await workflowAPI.execute(workflowId, userMessage, sessionId || undefined);
      
      // Add assistant response
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: response.response,
          created_at: new Date().toISOString(),
        },
      ]);

      // Update session ID if it was created
      if (response.session_id && !sessionId) {
        setSessionId(response.session_id);
      }
    } catch (error: any) {
      console.error('Error sending message:', error);
      
      // Extract error message
      let errorMessage = 'Sorry, I encountered an error processing your request.';
      
      if (error?.response?.data?.detail) {
        const detail = error.response.data.detail;
        if (typeof detail === 'string') {
          errorMessage = `Error: ${detail}`;
        } else if (detail.message) {
          errorMessage = `Error: ${detail.message}`;
          if (detail.errors && Array.isArray(detail.errors)) {
            errorMessage += `\n\n${detail.errors.join('\n')}`;
          }
        } else {
          errorMessage = `Error: ${JSON.stringify(detail)}`;
        }
      } else if (error?.message) {
        errorMessage = `Error: ${error.message}`;
      }
      
      // Check if it's an API key error
      if (errorMessage.includes('API key') || errorMessage.includes('key not configured')) {
        errorMessage = 'Error: API key not configured. Please add a valid OpenAI or Google Gemini API key to use this feature.';
      }
      
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: errorMessage,
          created_at: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl h-5/6 flex flex-col">
        <div className="p-4 border-b flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-800">Chat with Stack</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ✕
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-8">
              <p>Start a conversation by asking a question!</p>
            </div>
          )}
          
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${
                message.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              <div
                className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                  message.role === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-200 text-gray-800'
                }`}
              >
                <p className="whitespace-pre-wrap">{message.content}</p>
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-200 px-4 py-2 rounded-lg">
                <p className="text-gray-600">Thinking...</p>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
        
        <div className="p-4 border-t">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            />
            <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              <FiSend />
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;

