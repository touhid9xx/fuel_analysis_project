/* eslint-disable @typescript-eslint/no-explicit-any */
// src/lib/api/queries.ts
import { useQuery, useMutation } from "@tanstack/react-query"
import { apiClient } from "./client"
import { toast } from "sonner"

// Types - Export all types
export interface HealthResponse {
  status: string
  timestamp: string
  service: string
  version: string
  // Add optional properties for error states
  error?: string
  success?: boolean
}

export interface ModelInfo {
  total_models: number
  model_names: string[]
  feature_count: number
  target_count: number
  targets: string[]
  scaler_loaded: boolean
  imputer_loaded: boolean
}

export interface ChartData {
  type: string
  x: any[]
  y?: any[]
  series: any[]
  title: string
  x_label?: string
  y_label?: string
}

export interface AnalysisData {
  elasticity: number
  lag_months: number
  category: string
  income_group: string
  interpretation: string
}

export interface QueryResponse {
  success: boolean
  chart_data: ChartData
  analysis: AnalysisData
  insights: string[]
  query_components: any
}

export interface ElasticityResponse {
  income_group: string
  category: string
  elasticity: number
  interpretation: string
}

export interface LagResponse {
  category: string
  lag_months: number
  strength: number
  interpretation: string
}

export interface SensitivityResponse {
  sensitivity_matrix: Record<string, Record<string, number>>
  categories: string[]
  income_groups: string[]
}

export interface PredictionResponse {
  prediction: number
  model_used: string
  feature_count: number
}

// Health Check
export const useHealthCheck = () => {
  return useQuery({
    queryKey: ["health"],
    queryFn: async (): Promise<HealthResponse> => {
      try {
        const response = await apiClient.get("/health")
        return response.data
      } catch (error: any) {
        if (error.isHealthCheck) {
          return {
            status: "disconnected",
            timestamp: new Date().toISOString(),
            service: "API",
            version: "unknown",
          }
        }
        throw error
      }
    },
    retry: false,
    refetchInterval: 5000,
    refetchOnWindowFocus: true,
    staleTime: 0,
    gcTime: 30000,
  })
}

// Models
export const useModels = () => {
  return useQuery({
    queryKey: ["models"],
    queryFn: async (): Promise<ModelInfo> => {
      const response = await apiClient.get("/models")
      return response.data.data
    },
    staleTime: 5 * 60 * 1000,
    retry: 1,
  })
}

// Example Queries
export const useExampleQueries = () => {
  return useQuery({
    queryKey: ["examples"],
    queryFn: async (): Promise<string[]> => {
      const response = await apiClient.get("/query/examples")
      return response.data.data.examples
    },
    staleTime: 10 * 60 * 1000,
    retry: 1,
  })
}

// Sensitivity
export const useSensitivity = () => {
  return useQuery({
    queryKey: ["sensitivity"],
    queryFn: async (): Promise<SensitivityResponse> => {
      const response = await apiClient.get("/analysis/sensitivity")
      return response.data.data
    },
    staleTime: 5 * 60 * 1000,
    retry: 1,
  })
}

// Process Query
export const useProcessQuery = () => {
  return useMutation({
    mutationFn: async (query: string): Promise<QueryResponse> => {
      if (!query || query.trim().length === 0) {
        throw new Error("Please enter a query")
      }

      try {
        const response = await apiClient.post("/query", { query })

        if (!response?.data) {
          throw new Error("No data received from the server")
        }

        if (response.data.success === false) {
          throw new Error(response.data.error || "Query processing failed")
        }

        return response.data.data
      } catch (error: any) {
        if (error.response?.data?.error) {
          throw new Error(error.response.data.error)
        }
        throw error
      }
    },
    onError: (error: any) => {
      const message =
        error?.response?.data?.error ||
        error?.message ||
        "Failed to process query"
      toast.error(`❌ ${message}`)
    },
    retry: 1,
  })
}

// Predict
export const usePredict = () => {
  return useMutation({
    mutationFn: async (
      features: Record<string, number>
    ): Promise<PredictionResponse> => {
      const response = await apiClient.post("/predict", { features })
      return response.data.data
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.error || "Prediction failed")
    },
  })
}

// Elasticity
export const useElasticity = () => {
  return useMutation({
    mutationFn: async ({
      incomeGroup,
      category,
    }: {
      incomeGroup: string
      category: string
    }): Promise<ElasticityResponse> => {
      const response = await apiClient.post("/analysis/elasticity", {
        income_group: incomeGroup,
        category,
      })
      return response.data.data
    },
    onError: (error: any) => {
      toast.error(
        error.response?.data?.error || "Failed to calculate elasticity"
      )
    },
  })
}

// Lag Effect
export const useLagEffect = () => {
  return useMutation({
    mutationFn: async (category: string): Promise<LagResponse> => {
      const response = await apiClient.post("/analysis/lag", { category })
      return response.data.data
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.error || "Failed to get lag effect")
    },
  })
}
