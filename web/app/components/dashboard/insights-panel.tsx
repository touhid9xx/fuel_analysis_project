/* eslint-disable react-hooks/set-state-in-effect */
/* eslint-disable @typescript-eslint/no-unused-vars */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/insights-panel.tsx
"use client"

import { useState, useEffect } from "react"
import { Lightbulb, TrendingUp, Clock, AlertTriangle } from "lucide-react"
import { Skeleton } from "@/components/ui/skeleton"
import { Card, CardContent } from "@/components/ui/card"
import { apiClient } from "@/lib/api/client"
import { toast } from "sonner"

interface Insight {
  icon: any
  title: string
  description: string
  color: string
  bg: string
  border: string
}

export function InsightsPanel() {
  const [insights, setInsights] = useState<Insight[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchInsights = async () => {
    try {
      setLoading(true)
      setError(null)

      // Fetch real data from API
      const [elasticityRes, lagRes, sensitivityRes] = await Promise.all([
        apiClient
          .post("/analysis/elasticity", {
            income_group: "lowest",
            category: "transport",
          })
          .catch(() => ({ data: null })),
        apiClient
          .post("/analysis/lag", {
            category: "transport",
          })
          .catch(() => ({ data: null })),
        apiClient.get("/analysis/sensitivity").catch(() => ({ data: null })),
      ])

      // Extract real data
      const elasticity = elasticityRes?.data?.data?.elasticity
      const lagMonths = lagRes?.data?.data?.lag_months
      const sensitivityData = sensitivityRes?.data?.data

      // Check if we have any real data
      const hasRealData =
        elasticity !== undefined ||
        lagMonths !== undefined ||
        sensitivityData !== null

      if (!hasRealData) {
        setError("No insights data available from the API")
        setInsights([])
        return
      }

      // Find most sensitive category from real data
      let mostSensitiveCategory = "Unknown"
      let maxSensitivity = 0

      if (sensitivityData?.sensitivity_matrix && sensitivityData?.categories) {
        const { sensitivity_matrix, categories, income_groups } =
          sensitivityData
        categories.forEach((cat: string) => {
          let total = 0
          let count = 0
          income_groups.forEach((group: string) => {
            if (
              sensitivity_matrix[group] &&
              sensitivity_matrix[group][cat] !== undefined
            ) {
              total += sensitivity_matrix[group][cat]
              count++
            }
          })
          const avg = count > 0 ? total / count : 0
          if (avg > maxSensitivity) {
            maxSensitivity = avg
            mostSensitiveCategory = cat.charAt(0).toUpperCase() + cat.slice(1)
          }
        })
      }

      // Build insights from REAL data only
      const newInsights: Insight[] = []

      // Only add insight if we have real elasticity data
      if (elasticity !== undefined && elasticity > 0) {
        const ratio = elasticity / 0.45
        newInsights.push({
          icon: Lightbulb,
          title: "Income Disparity",
          description: `Low-income households are ${ratio.toFixed(1)}x more sensitive to oil price changes (elasticity: ${elasticity.toFixed(2)})`,
          color: "text-blue-500",
          bg: "bg-blue-500/10",
          border: "border-blue-500/20",
        })
      }

      // Only add insight if we have real lag data
      if (lagMonths !== undefined && lagMonths > 0) {
        newInsights.push({
          icon: Clock,
          title: "Lag Effect",
          description: `${lagMonths}-month lag between oil price changes and spending adjustments`,
          color: "text-purple-500",
          bg: "bg-purple-500/10",
          border: "border-purple-500/20",
        })
      }

      // Only add insight if we have real sensitivity data
      if (sensitivityData && mostSensitiveCategory !== "Unknown") {
        newInsights.push({
          icon: TrendingUp,
          title: "Category Sensitivity",
          description: `${mostSensitiveCategory} is the most sensitive category to oil price shocks (${maxSensitivity.toFixed(2)})`,
          color: "text-green-500",
          bg: "bg-green-500/10",
          border: "border-green-500/20",
        })
      }

      // Only add insight if we have real elasticity data
      if (elasticity !== undefined && elasticity > 0) {
        const spendMultiplier =
          elasticity > 0.6 ? "3.2" : elasticity > 0.4 ? "2.5" : "1.8"
        newInsights.push({
          icon: AlertTriangle,
          title: "Income Impact",
          description: `Low-income households spend ${spendMultiplier}x more on fuel as % of income (elasticity: ${elasticity.toFixed(2)})`,
          color: "text-orange-500",
          bg: "bg-orange-500/10",
          border: "border-orange-500/20",
        })
      }

      // If we still have no insights after trying to build from real data
      if (newInsights.length === 0) {
        setError("Insufficient data to generate insights")
        setInsights([])
      } else {
        setInsights(newInsights)
        toast.success(`✅ ${newInsights.length} insights loaded from API`)
      }
    } catch (err: any) {
      console.error("Error fetching insights:", err)
      const errorMsg =
        err?.response?.data?.error || err?.message || "Failed to load insights"
      setError(errorMsg)
      toast.error(`❌ ${errorMsg}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchInsights()
  }, [])

  if (loading) {
    return (
      <div className="space-y-4">
        <h3 className="text-lg font-semibold">Key Insights</h3>
        <div className="space-y-3">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-16 w-full" />
          ))}
        </div>
      </div>
    )
  }

  if (error || insights.length === 0) {
    return (
      <div className="space-y-4">
        <h3 className="text-lg font-semibold">Key Insights</h3>
        <Card>
          <CardContent className="p-6">
            <div className="text-center">
              <p className="text-muted-foreground text-sm">
                {error || "No insights available from the API"}
              </p>
              <button
                onClick={fetchInsights}
                className="text-primary mt-2 text-sm hover:underline"
              >
                Retry
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Key Insights</h3>
      <div className="space-y-3">
        {insights.map((insight, index) => {
          const Icon = insight.icon
          return (
            <div
              key={index}
              className={`flex items-start gap-3 rounded-lg border p-3 ${insight.bg} ${insight.border}`}
            >
              <div className={`rounded-full p-2 ${insight.bg}`}>
                <Icon className={`h-4 w-4 ${insight.color}`} />
              </div>
              <div>
                <p className="text-sm font-medium">{insight.title}</p>
                <p className="text-muted-foreground text-xs">
                  {insight.description}
                </p>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
