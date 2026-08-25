/* eslint-disable react/no-unescaped-entities */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/query-bar.tsx
"use client"

import { useState, useEffect, useRef } from "react"
import { Search, Loader2, Sparkles } from "lucide-react"
import { useProcessQuery } from "@/lib/api/queries"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { toast } from "sonner"

interface QueryBarProps {
  onResult?: (data: any, isLoading: boolean) => void
  onQuerySubmit?: (query: string) => void
}

export function QueryBar({ onResult, onQuerySubmit }: QueryBarProps) {
  const [query, setQuery] = useState("")
  const inputRef = useRef<HTMLInputElement>(null)
  const { mutate, isPending } = useProcessQuery()

  // Expose method to set query from external clicks
  const setQueryValue = (value: string) => {
    setQuery(value)
    if (inputRef.current) {
      inputRef.current.focus()
    }
  }

  // Listen for example query clicks
  useEffect(() => {
    const handleExampleClick = (event: CustomEvent) => {
      const exampleQuery = event.detail
      console.log("📝 Example query clicked:", exampleQuery)
      setQueryValue(exampleQuery)
      // Auto-submit after setting the value
      setTimeout(() => {
        const form = document.querySelector("form")
        if (form) {
          form.dispatchEvent(new Event("submit", { bubbles: true }))
        }
      }, 100)
    }

    window.addEventListener(
      "exampleQueryClick",
      handleExampleClick as EventListener
    )
    return () => {
      window.removeEventListener(
        "exampleQueryClick",
        handleExampleClick as EventListener
      )
    }
  }, [])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    const trimmedQuery = query.trim()
    if (!trimmedQuery) {
      toast.warning("Please enter a query")
      return
    }

    console.log("🔍 Submitting query:", trimmedQuery)

    // Notify parent to switch to analysis tab FIRST
    if (onQuerySubmit) {
      console.log("🔄 Notifying parent to switch tabs...")
      onQuerySubmit(trimmedQuery)
    }

    // Set loading state
    if (onResult) {
      onResult(null, true)
    }

    // Show processing toast
    toast.info("🔄 Processing your query...")

    mutate(trimmedQuery, {
      onSuccess: (data) => {
        toast.success("✅ Query processed successfully!")
        if (onResult) {
          onResult(data, false)
        }
      },
      onError: (error: any) => {
        const errorMessage =
          error?.response?.data?.error ||
          error?.message ||
          "Failed to process query"
        toast.error(`❌ ${errorMessage}`)
        if (onResult) {
          onResult(null, false)
        }
      },
    })
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  return (
    <Card>
      <CardContent className="p-4">
        <form onSubmit={handleSubmit} className="flex flex-col gap-3">
          <div className="flex items-center gap-3">
            <div className="relative flex-1">
              <Search className="text-muted-foreground absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2" />
              <Input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask anything about oil price impact on UK households..."
                className="h-11 pl-10"
                disabled={isPending}
              />
            </div>
            <Button
              type="submit"
              disabled={isPending || !query.trim()}
              className="h-11 px-6"
            >
              {isPending ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <Sparkles className="mr-2 h-4 w-4" />
                  Analyze
                </>
              )}
            </Button>
          </div>
          <div className="text-muted-foreground text-xs">
            💡 Try: "Compare low and middle-income household spending on food"
          </div>
        </form>
      </CardContent>
    </Card>
  )
}

export const triggerExampleQuery = (query: string) => {
  console.log("🎯 Triggering example query:", query)
  window.dispatchEvent(new CustomEvent("exampleQueryClick", { detail: query }))
}
