/* eslint-disable @typescript-eslint/no-unused-vars */
// src/components/dashboard/sensitivity-chart.tsx
"use client"

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts"
import { Skeleton } from "@/components/ui/skeleton"
import { useAPIData } from "@/hooks/use-api-data"
import { apiClient } from "@/lib/api/client"
import { Card, CardContent } from "@/components/ui/card"
import { AlertCircle } from "lucide-react"

interface SensitivityItem {
  category: string
  sensitivity: number
}

async function fetchSensitivityData(): Promise<SensitivityItem[]> {
  try {
    const response = await apiClient.get("/analysis/sensitivity")
    const sensitivityData = response?.data?.data

    if (!sensitivityData?.sensitivity_matrix || !sensitivityData?.categories) {
      throw new Error("Invalid sensitivity data format")
    }

    const { sensitivity_matrix, categories, income_groups } = sensitivityData

    // Calculate average sensitivity per category
    return categories
      .map((category: string) => {
        let total = 0
        let count = 0
        income_groups.forEach((group: string) => {
          if (
            sensitivity_matrix[group] &&
            sensitivity_matrix[group][category] !== undefined
          ) {
            total += sensitivity_matrix[group][category]
            count++
          }
        })
        return {
          category: category.charAt(0).toUpperCase() + category.slice(1),
          sensitivity: count > 0 ? Math.round((total / count) * 100) / 100 : 0,
        }
      })
      .sort((a: { sensitivity: number }, b: { sensitivity: number }) => b.sensitivity - a.sensitivity)
  } catch (error) {
    throw new Error("Failed to fetch sensitivity data. Please try again later.")
  }
}

export function SensitivityChart() {
  const { data, loading, error, refetch } = useAPIData({
    fetchFn: fetchSensitivityData,
    showErrorToast: true,
    errorMessage: "Could not load sensitivity data",
  })

  if (loading) {
    return (
      <div className="w-full">
        <p className="text-muted-foreground mb-4 text-sm">
          How each category responds to oil price changes
        </p>
        <div className="h-[250px] w-full">
          <Skeleton className="h-full w-full" />
        </div>
      </div>
    )
  }

  if (error || !data || data.length === 0) {
    return (
      <div className="w-full">
        <p className="text-muted-foreground mb-4 text-sm">
          How each category responds to oil price changes
        </p>
        <Card>
          <CardContent className="p-6">
            <div className="flex flex-col items-center justify-center gap-3 text-center">
              <AlertCircle className="text-destructive h-10 w-10" />
              <p className="text-sm font-medium">
                No sensitivity data available
              </p>
              <p className="text-muted-foreground text-xs">
                {error?.message ||
                  "Could not load sensitivity data from the API"}
              </p>
              <button
                onClick={() => refetch()}
                className="bg-primary text-primary-foreground hover:bg-primary/90 mt-2 rounded-lg px-3 py-1.5 text-sm transition-colors"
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
    <div className="w-full">
      <p className="text-muted-foreground mb-4 text-sm">
        How each category responds to oil price changes
      </p>
      <div className="h-[250px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{ left: 20, right: 20 }}
          >
            <XAxis
              type="number"
              domain={[0, 1]}
              tick={{ fontSize: 12 }}
              stroke="#94a3b8"
            />
            <YAxis
              dataKey="category"
              type="category"
              width={80}
              tick={{ fontSize: 12 }}
              stroke="#94a3b8"
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "white",
                border: "1px solid #e2e8f0",
                borderRadius: "8px",
                padding: "12px",
              }}
              formatter={(value) => {
                const numericValue = Array.isArray(value)
                  ? Number(value[0] ?? 0)
                  : Number(value ?? 0)

                return [numericValue.toFixed(2), "Sensitivity"]
              }}
            />
            <Bar dataKey="sensitivity" radius={[0, 4, 4, 0]}>
              {data.map((entry, index) => (
                <Bar
                  key={index}
                  dataKey="sensitivity"
                  fill={
                    entry.sensitivity >= 0.7
                      ? "#ef4444"
                      : entry.sensitivity >= 0.5
                        ? "#eab308"
                        : "#22c55e"
                  }
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="mt-4 flex items-center justify-center gap-4 text-sm">
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-full bg-red-500" />
          High
        </span>
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-full bg-yellow-500" />
          Medium
        </span>
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-full bg-green-500" />
          Low
        </span>
      </div>
    </div>
  )
}
