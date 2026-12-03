/**
 * Chat Interface Component
 * Main chat container with messages, input, and controls
 */
import { useState, useEffect, useRef } from 'react';
import { useChat } from '../hooks/useChat';
import { useHealth } from '../hooks/useHealth';
import { Message } from './Message';
import { MessageInput } from './MessageInput';
import { ModelSelector } from './ModelSelector';

export function ChatInterface() {
  const { messages, isLoading, error, sendMessage, clearMessages, retryLastMessage } = useChat();
  const { llmHealth, isChecking } = useHealth();
  const [selectedModel, setSelectedModel] = useState('mistral');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = (content: string) => {
    sendMessage(content, { model: selectedModel });
  };

  const handleClear = () => {
    if (window.confirm('Clear all messages?')) {
      clearMessages();
    }
  };

  const handleRetry = () => {
    retryLastMessage();
  };

  const isHealthy = llmHealth?.status === 'healthy';

  return (
    <div className="flex flex-col h-full bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-primary-600 flex items-center justify-center text-white font-bold">
            AI
          </div>
          <div>
            <h1 className="text-xl font-semibold text-gray-900 dark:text-gray-100">
              {import.meta.env.VITE_APP_NAME || 'Universal LMS AI Playground'}
            </h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Powered by Ollama • {llmHealth?.model || 'mistral'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Model Selector */}
          <ModelSelector
            selectedModel={selectedModel}
            onModelChange={setSelectedModel}
            disabled={isLoading}
          />

          {/* Health Status */}
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-gray-100 dark:bg-gray-700">
            <span className={`status-indicator ${isHealthy ? 'status-healthy' : 'status-unhealthy'} ${isChecking ? 'animate-pulse-slow' : ''}`} />
            <span className="text-sm text-gray-700 dark:text-gray-300">
              {isHealthy ? 'Connected' : 'Disconnected'}
            </span>
          </div>

          {/* Clear Button */}
          <button
            onClick={handleClear}
            disabled={messages.length === 0 || isLoading}
            className="btn-danger"
            title="Clear conversation"
          >
            Clear
          </button>
        </div>
      </header>

      {/* Messages Area */}
      <main className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.length === 0 && (
          <div className="empty-state">
            <svg className="w-16 h-16 mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            <h2 className="text-xl font-medium text-gray-700 dark:text-gray-300 mb-2">
              Start a conversation
            </h2>
            <p className="max-w-md">
              Ask questions, get explanations, or explore topics with the AI assistant.
            </p>
          </div>
        )}

        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}

        {/* Loading Indicator */}
        {isLoading && (
          <div className="flex gap-3 animate-fade-in">
            <div className="chat-avatar chat-avatar-ai">
              AI
            </div>
            <div className="chat-message-bubble chat-message-assistant">
              <div className="loading-dots">
                <span className="loading-dot" style={{ animationDelay: '0ms' }} />
                <span className="loading-dot" style={{ animationDelay: '150ms' }} />
                <span className="loading-dot" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </main>

      {/* Error Banner */}
      {error && (
        <div className="error-banner">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-red-800 dark:text-red-200">
              <svg className="w-5 h-5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
              <span className="text-sm">{error}</span>
            </div>
            <button
              onClick={handleRetry}
              disabled={isLoading}
              className="text-sm text-red-600 dark:text-red-400 hover:underline disabled:opacity-50"
            >
              Retry
            </button>
          </div>
        </div>
      )}

      {/* Input Area */}
      <footer className="px-6 py-4 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700">
        <MessageInput
          onSend={handleSend}
          disabled={isLoading}
          placeholder="Ask me anything... (Shift+Enter for new line)"
        />
      </footer>
    </div>
  );
}