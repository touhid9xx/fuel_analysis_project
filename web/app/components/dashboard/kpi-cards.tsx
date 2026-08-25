/* eslint-disable react-hooks/set-state-in-effect */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/kpi-cards.tsx
"use client"

import { useState, useEffect } from "react"
import { TrendingUp, TrendingDown, Activity, AlertCircle } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { apiClient } from "@/lib/api/client"
import { toast } from "sonner"

interface KPI {
  title: string
  value: string
  change: string
  trend: "up" | "down" | "neutral"
  icon: any
}

export function KPICards() {
  const [kpiData, setKpiData] = useState<KPI[]>([
    {
      title: "Oil Price",
      value: "---",
      change: "---",
      trend: "neutral",
      icon: Activity,
    },
    {
      title: "Petrol Price",
      value: "---",
      change: "---",
      trend: "neutral",
      icon: TrendingDown,
    },
    {
      title: "Low-Income Spending",
      value: "---",
      change: "---",
      trend: "neutral",
      icon: TrendingUp,
    },
    {
      title: "Elasticity",
      value: "---",
      change: "---",
      trend: "neutral",
      icon: AlertCircle,
    },
    {
      title: "Lag Effect",
      value: "---",
      change: "---",
      trend: "neutral",
      icon: Activity,
    },
  ])
  const [loading, setLoading] = useState(true)

  const fetchKPIData = async () => {
    try {
      setLoading(true)

      // Fetch real data from multiple endpoints
      const [healthRes, modelsRes, elasticityRes, lagRes] = await Promise.all([
        apiClient.get("/health").catch(() => ({ data: null })),
        apiClient.get("/models").catch(() => ({ data: null })),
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
      ])

      const isHealthy = healthRes?.data?.status === "healthy"
      const elasticity = elasticityRes?.data?.data?.elasticity || 0
      const lagMonths = lagRes?.data?.data?.lag_months || 0

      // Fetch current prices
      let oilPrice = "---"
      let petrolPrice = "---"
      let lowIncomeSpending = "---"

      try {
        const priceRes = await apiClient.post("/query", {
          query: "Show me current oil and petrol prices",
        })

        if (priceRes?.data?.data?.chart_data?.series) {
          const series = priceRes.data.data.chart_data.series
          const lastIndex = series[0]?.data?.length - 1

          if (lastIndex !== undefined && lastIndex >= 0) {
            const oilData = series[0]?.data?.[lastIndex]
            const petrolData = series[1]?.data?.[lastIndex]

            if (oilData !== undefined && oilData > 0) {
              oilPrice = `£${oilData.toFixed(2)}`
            }
            if (petrolData !== undefined && petrolData > 0) {
              petrolPrice = `${petrolData.toFixed(1)}p`
            }
          }
        }
      } catch (e) {
        console.warn("Could not fetch price data:", e)
      }

      // Fetch spending data
      try {
        const spendingRes = await apiClient.post("/query", {
          query: "Show low-income household spending on transport",
        })
        if (spendingRes?.data?.data?.chart_data?.series?.[0]?.data) {
          const data = spendingRes.data.data.chart_data.series[0].data
          const lastValue = data[data.length - 1]
          if (lastValue !== undefined && lastValue > 0) {
            lowIncomeSpending = `£${lastValue.toFixed(2)}`
          }
        }
      } catch (e) {
        console.warn("Could not fetch spending data:", e)
      }

      setKpiData([
        {
          title: "Oil Price",
          value: oilPrice,
          change: isHealthy ? "Live" : "---",
          trend: isHealthy ? "up" : "neutral",
          icon: Activity,
        },
        {
          title: "Petrol Price",
          value: petrolPrice,
          change: isHealthy ? "Live" : "---",
          trend: isHealthy ? "down" : "neutral",
          icon: TrendingDown,
        },
        {
          title: "Low-Income Spending",
          value: lowIncomeSpending,
          change: isHealthy ? "Latest" : "---",
          trend: isHealthy ? "up" : "neutral",
          icon: TrendingUp,
        },
        {
          title: "Elasticity",
          value: elasticity > 0 ? elasticity.toFixed(2) : "---",
          change:
            elasticity > 0.7
              ? "High"
              : elasticity > 0.4
                ? "Medium"
                : elasticity > 0
                  ? "Low"
                  : "---",
          trend:
            elasticity > 0.7 ? "up" : elasticity > 0.4 ? "neutral" : "neutral",
          icon: AlertCircle,
        },
        {
          title: "Lag Effect",
          value: lagMonths > 0 ? `${lagMonths} months` : "---",
          change: "Transport",
          trend: "neutral",
          icon: Activity,
        },
      ])

      if (isHealthy) {
        toast.success("✅ KPI data updated")
      }
    } catch (err) {
      console.error("Error fetching KPI data:", err)
      toast.error("❌ Failed to load KPI data")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchKPIData()
  }, [])

  if (loading) {
    return (
      <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
        {[1, 2, 3, 4, 5].map((i) => (
          <Card key={i}>
            <CardContent className="p-4">
              <Skeleton className="mb-2 h-4 w-20" />
              <Skeleton className="mb-2 h-8 w-24" />
              <Skeleton className="h-4 w-16" />
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
      {kpiData.map((kpi, index) => {
        const Icon = kpi.icon
        const isUp = kpi.trend === "up"
        const isDown = kpi.trend === "down"

        return (
          <Card key={index}>
            <CardContent className="p-4">
              <div className="flex items-start justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-muted-foreground truncate text-sm">
                    {kpi.title}
                  </p>
                  <p className="mt-1 text-xl font-bold md:text-2xl">
                    {kpi.value}
                  </p>
                  <div className="mt-1 flex items-center gap-1">
                    {isUp && <TrendingUp className="h-3 w-3 text-green-500" />}
                    {isDown && (
                      <TrendingDown className="h-3 w-3 text-red-500" />
                    )}
                    <span
                      className={`text-xs font-medium ${
                        isUp
                          ? "text-green-500"
                          : isDown
                            ? "text-red-500"
                            : "text-yellow-500"
                      }`}
                    >
                      {kpi.change}
                    </span>
                  </div>
                </div>
                <div className="bg-primary/10 ml-2 flex-shrink-0 rounded-lg p-2">
                  <Icon className="text-primary h-4 w-4" />
                </div>
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
