/* eslint-disable @typescript-eslint/no-unused-vars */
// src/lib/api/client.ts
import axios from "axios"
import { APIError, handleAPIError } from "@/lib/utils/error-handler"

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000/api"

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 15000,
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Log request in development
    if (process.env.NODE_ENV === "development") {
      console.log(`📤 ${config.method?.toUpperCase()} ${config.url}`)
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    // Log response in development
    if (process.env.NODE_ENV === "development") {
      console.log(`📥 ${response.status} ${response.config.url}`)
    }
    return response
  },
  (error) => {
    // Handle network errors
    if (!error.response) {
      if (error.code === "ECONNABORTED") {
        return Promise.reject(
          new APIError(
            "Request timeout - API took too long to respond",
            408,
            "TIMEOUT"
          )
        )
      }
      return Promise.reject(
        new APIError(
          "Cannot connect to API server. Please make sure the Flask API is running on port 5000",
          0,
          "NETWORK_ERROR"
        )
      )
    }

    // Handle HTTP errors
    const status = error.response.status
    const data = error.response.data
    const message =
      data?.error || data?.message || error.message || "Unknown error"

    const errorMessages: Record<number, string> = {
      400: "Bad request - Please check your input",
      401: "Unauthorized - Please check your credentials",
      403: "Forbidden - You don't have permission to access this resource",
      404: "Resource not found - The requested endpoint doesn't exist",
      408: "Request timeout - Please try again",
      429: "Too many requests - Please slow down",
      500: "Internal server error - Something went wrong on the server",
      502: "Bad gateway - The API server is unreachable",
      503: "Service unavailable - The API server is down",
      504: "Gateway timeout - The API server took too long to respond",
    }

    const friendlyMessage = errorMessages[status] || message

    return Promise.reject(
      new APIError(friendlyMessage, status, data?.code || `HTTP_${status}`)
    )
  }
)
