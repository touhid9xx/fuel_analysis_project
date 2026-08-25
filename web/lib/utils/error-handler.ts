// src/lib/utils/error-handler.ts
import { toast } from "sonner"

export class APIError extends Error {
  constructor(
    public message: string,
    public status?: number,
    public code?: string,
    public endpoint?: string
  ) {
    super(message)
    this.name = "APIError"
  }
}

export function handleAPIError(error: unknown, context?: string): string {
  console.error(`[${context || "API"}] Error:`, error)

  let message = "An unexpected error occurred"
  let status = 500

  if (error instanceof APIError) {
    message = error.message
    status = error.status || 500
    toast.error(`❌ ${message}`, {
      description:
        status === 404
          ? "Endpoint not found"
          : status === 401
            ? "Unauthorized"
            : status === 500
              ? "Server error"
              : "Please try again later",
    })
    return message
  }

  if (error instanceof Error) {
    if (
      error.message.includes("Network Error") ||
      error.message.includes("ECONNREFUSED")
    ) {
      message =
        "Cannot connect to API server. Please make sure the API is running."
      toast.error(`🔌 ${message}`, {
        description: "Check if the Flask API is running on port 5000",
      })
    } else if (error.message.includes("timeout")) {
      message = "Request timed out. The API is taking too long to respond."
      toast.error(`⏱️ ${message}`, {
        description: "Please try again in a moment",
      })
    } else {
      message = error.message
      toast.error(`❌ ${message}`)
    }
    return message
  }

  toast.error(`❌ ${message}`)
  return message
}

export function handleSuccess(message: string) {
  toast.success(`✅ ${message}`)
}

export function handleInfo(message: string) {
  toast.info(`ℹ️ ${message}`)
}

export function handleWarning(message: string) {
  toast.warning(`⚠️ ${message}`)
}
