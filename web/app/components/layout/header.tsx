// src/components/layout/header.tsx
"use client"

import { ThemeToggle } from "@/app/components/theme-toggle"
import { Activity } from "lucide-react"
import Link from "next/link"
import { useHealthCheck } from "@/lib/api/queries"

export function Header() {
  const { data: health, isLoading: healthLoading, error } = useHealthCheck()

  // Determine connection status
  const isConnected = health?.status === "healthy"
  const isError = health?.error || error || health?.success === false

  return (
    <header className="bg-background/95 supports-[backdrop-filter]:bg-background/60 sticky top-0 z-50 border-b backdrop-blur">
      <div className="container mx-auto flex h-16 max-w-7xl items-center justify-between px-4">
        <Link
          href="/dashboard"
          className="flex items-center gap-3 transition-opacity hover:opacity-80"
        >
          <div className="bg-primary text-primary-foreground rounded-lg p-2">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold">Oil Price Impact Dashboard</h1>
            <p className="text-muted-foreground hidden text-xs sm:block">
              Analyze oil price effects on UK household spending
            </p>
          </div>
        </Link>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1 text-xs">
            <span
              className={`inline-block h-2 w-2 rounded-full ${
                healthLoading
                  ? "animate-pulse bg-yellow-500"
                  : isConnected
                    ? "animate-pulse bg-green-500"
                    : "bg-red-500"
              }`}
            />
            <span
              className={`text-muted-foreground ${
                healthLoading
                  ? "text-yellow-500"
                  : isConnected
                    ? "text-green-500"
                    : "text-red-500"
              }`}
            >
              {healthLoading
                ? "Checking..."
                : isConnected
                  ? "API Connected"
                  : "API Disconnected"}
            </span>
          </div>
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}
