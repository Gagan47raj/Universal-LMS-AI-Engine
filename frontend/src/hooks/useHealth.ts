/**
 * Health Check Hook
 * Manages application and LLM health status
 */
import { useState, useEffect, useCallback } from 'react';
import type { HealthResponse, LLMHealthResponse } from '../types/api';
import apiClient from '../services/api';

export interface UseHealthReturn {
  appHealth: HealthResponse | null;
  llmHealth: LLMHealthResponse | null;
  isChecking: boolean;
  checkHealth: () => Promise<void>;
}

export function useHealth(): UseHealthReturn {
  const [appHealth, setAppHealth] = useState<HealthResponse | null>(null);
  const [llmHealth, setLLMHealth] = useState<LLMHealthResponse | null>(null);
  const [isChecking, setIsChecking] = useState(false);

  const checkHealth = useCallback(async () => {
    setIsChecking(true);
    try {
      const [app, llm] = await Promise.all([
        apiClient.getHealth(),
        apiClient.getLLMHealth(),
      ]);
      setAppHealth(app);
      setLLMHealth(llm);
    } catch (err) {
      console.error('Health check failed:', err);
      setAppHealth(null);
      setLLMHealth(null);
    } finally {
      setIsChecking(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
    // Poll every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  return {
    appHealth,
    llmHealth,
    isChecking,
    checkHealth,
  };
}