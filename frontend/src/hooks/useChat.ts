/**
 * Chat Hook
 * Manages chat state and API interactions
 */
import { useState, useCallback, useRef } from 'react';
import type { ChatMessage, ChatRequest, ChatResponse } from '../types/api';
import apiClient from '../services/api';

export interface UseChatReturn {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  sendMessage: (content: string, options?: Partial<ChatRequest>) => Promise<void>;
  clearMessages: () => void;
  retryLastMessage: () => Promise<void>;
}

export function useChat(): UseChatReturn {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const lastRequestRef = useRef<ChatRequest | null>(null);

  const generateId = () => `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

  const sendMessage = useCallback(
    async (content: string, options?: Partial<ChatRequest>) => {
      if (!content.trim() || isLoading) return;

      const userMessage: ChatMessage = {
        id: generateId(),
        role: 'user',
        content: content.trim(),
        timestamp: new Date(),
      };

      // Optimistically add user message
      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);
      setError(null);

      const request: ChatRequest = {
        message: content.trim(),
        ...options,
      };
      lastRequestRef.current = request;

      try {
        const response: ChatResponse = await apiClient.chatCompletion(request);

        const assistantMessage: ChatMessage = {
          id: generateId(),
          role: 'assistant',
          content: response.response,
          timestamp: new Date(),
          model: response.model,
          usage: response.usage,
        };

        setMessages((prev) => [...prev, assistantMessage]);
      } catch (err) {
        const axiosError = err as Error & { response?: { data?: { error?: { message?: string } } } };
        const errorMessage =
          axiosError.response?.data?.error?.message ||
          axiosError.message ||
          'Failed to send message. Please try again.';

        setError(errorMessage);

        // Add error message to chat
        const errorMsg: ChatMessage = {
          id: generateId(),
          role: 'assistant',
          content: `⚠️ Error: ${errorMessage}`,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, errorMsg]);
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading]
  );

  const retryLastMessage = useCallback(async () => {
    if (lastRequestRef.current && !isLoading) {
      await sendMessage(lastRequestRef.current.message, lastRequestRef.current);
    }
  }, [isLoading, sendMessage]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
    lastRequestRef.current = null;
  }, []);

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    clearMessages,
    retryLastMessage,
  };
}