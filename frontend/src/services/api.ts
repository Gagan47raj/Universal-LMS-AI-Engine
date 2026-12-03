/**
 * API Client Service
 * Centralized HTTP client for backend communication
 */
import axios, { AxiosError } from 'axios';
import type { AxiosInstance, InternalAxiosRequestConfig } from 'axios';
import type { ChatRequest, ChatResponse, HealthResponse, LLMHealthResponse, ApiError } from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 180000, // 3 minutes for LLM responses
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor for logging
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        console.debug(`[API] ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error: AxiosError) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ApiError>) => {
        if (error.response) {
          // Server responded with error status
          const apiError = error.response.data;
          console.error('[API Error]', apiError?.error?.code, apiError?.error?.message);
        } else if (error.request) {
          // Network error
          console.error('[API Network Error]', error.message);
        } else {
          // Other error
          console.error('[API Error]', error.message);
        }
        return Promise.reject(error);
      }
    );
  }

  /**
   * Health check endpoints
   */
  async getHealth(): Promise<HealthResponse> {
    const response = await this.client.get<HealthResponse>('/health/');
    return response.data;
  }

  async getLLMHealth(): Promise<LLMHealthResponse> {
    const response = await this.client.get<LLMHealthResponse>('/health/llm');
    return response.data;
  }

  /**
   * Chat completion endpoint
   */
  async chatCompletion(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/chat/', request);
    return response.data;
  }

  /**
   * Get the underlying axios instance for advanced usage
   */
  getAxiosInstance(): AxiosInstance {
    return this.client;
  }
}

// Export singleton instance
export const apiClient = new ApiClient();
export default apiClient;