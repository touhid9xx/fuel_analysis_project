/* eslint-disable react-hooks/set-state-in-effect */
// src/lib/hooks/use-api-data.ts
import { useState, useEffect, useCallback } from "react"
import { toast } from "sonner"
import { APIError, handleAPIError } from "@/lib/utils/error-handler"

interface UseAPIDataOptions<T> {
  fetchFn: () => Promise<T>
  onSuccess?: (data: T) => void
  onError?: (error: APIError) => void
  showSuccessToast?: boolean
  showErrorToast?: boolean
  successMessage?: string
  errorMessage?: string
  initialData?: T
  autoFetch?: boolean
}

export function useAPIData<T>({
  fetchFn,
  onSuccess,
  onError,
  showSuccessToast = false,
  showErrorToast = true,
  successMessage = "Data loaded successfully",
  errorMessage,
  initialData,
  autoFetch = true,
}: UseAPIDataOptions<T>) {
  const [data, setData] = useState<T | undefined>(initialData)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<APIError | null>(null)
  const [isSuccess, setIsSuccess] = useState(false)

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    setIsSuccess(false)

    try {
      const result = await fetchFn()
      setData(result)
      setIsSuccess(true)
      setError(null)

      if (showSuccessToast) {
        toast.success(`✅ ${successMessage}`)
      }

      onSuccess?.(result)
      return result
    } catch (err) {
      let apiError: APIError

      if (err instanceof APIError) {
        apiError = err
      } else if (err instanceof Error) {
        apiError = new APIError(err.message, 500, "UNKNOWN_ERROR")
      } else {
        apiError = new APIError("Unknown error occurred", 500, "UNKNOWN_ERROR")
      }

      setError(apiError)
      setIsSuccess(false)

      if (showErrorToast) {
        const message = errorMessage || apiError.message
        if (apiError.status === 0 || apiError.code === "NETWORK_ERROR") {
          toast.error(`🔌 ${message}`, {
            description: "Check if the Flask API is running on port 5000",
          })
        } else {
          toast.error(`❌ ${message}`)
        }
      }

      onError?.(apiError)
      throw apiError
    } finally {
      setLoading(false)
    }
  }, [
    fetchFn,
    onSuccess,
    onError,
    showSuccessToast,
    showErrorToast,
    successMessage,
    errorMessage,
  ])

  useEffect(() => {
    if (autoFetch) {
      fetchData()
    }
  }, [autoFetch, fetchData])

  return {
    data,
    loading,
    error,
    isSuccess,
    refetch: fetchData,
    setData,
  }
}
