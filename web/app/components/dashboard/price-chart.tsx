/* eslint-disable react-hooks/set-state-in-effect */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/price-chart.tsx
"use client"

import { useState, useEffect } from "react"
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts"
import { apiClient } from "@/lib/api/client"
import { Skeleton } from "@/components/ui/skeleton"
import { Card, CardContent } from "@/components/ui/card"
import { AlertCircle } from "lucide-react"
import { toast } from "sonner"

interface PriceData {
  date: string
  oil: number
  petrol: number
  diesel: number
}

export function PriceChart() {
  const [data, setData] = useState<PriceData[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchPriceData = async () => {
    try {
      setLoading(true)
      setError(null)

      // Try to get real data from the API
      const response = await apiClient.post("/query", {
        query: "Show me oil and fuel price trends over time",
      })

      const chartData = response?.data?.data?.chart_data

      if (chartData?.x && chartData?.x.length > 0 && chartData?.series) {
        // Transform API data into chart format
        const formattedData = chartData.x.map((date: string, index: number) => {
          return {
            date: date,
            oil: chartData.series?.[0]?.data?.[index] || 0,
            petrol: chartData.series?.[1]?.data?.[index] || 0,
            diesel: chartData.series?.[2]?.data?.[index] || 0,
          }
        })

        // Filter out any zero values (which indicate missing data)
        const hasRealData = formattedData.some(
          (d: { oil: number; petrol: number; diesel: number }) => d.oil > 0 || d.petrol > 0 || d.diesel > 0
        )

        if (hasRealData) {
          setData(formattedData)
          toast.success("📊 Price data loaded successfully")
        } else {
          setError("No price data available from the API")
        }
      } else {
        setError("No price data available from the API")
      }
    } catch (err: any) {
      console.error("Error fetching price data:", err)
      const errorMsg =
        err?.response?.data?.error ||
        err?.message ||
        "Failed to load price data"
      setError(errorMsg)
      toast.error(`❌ ${errorMsg}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPriceData()
  }, [])

  if (loading) {
    return (
      <div className="w-full">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-lg font-semibold">Oil & Fuel Price Trends</h3>
        </div>
        <div className="h-[300px] w-full">
          <Skeleton className="h-full w-full" />
        </div>
      </div>
    )
  }

  if (error || data.length === 0) {
    return (
      <div className="w-full">
        <h3 className="mb-4 text-lg font-semibold">Oil & Fuel Price Trends</h3>
        <Card>
          <CardContent className="p-8">
            <div className="flex flex-col items-center justify-center gap-4 text-center">
              <AlertCircle className="text-destructive h-12 w-12" />
              <div>
                <p className="font-medium">No price data available</p>
                <p className="text-muted-foreground text-sm">
                  {error || "Could not load price data from the API"}
                </p>
                <button
                  onClick={fetchPriceData}
                  className="bg-primary text-primary-foreground hover:bg-primary/90 mt-4 rounded-lg px-4 py-2 transition-colors"
                >
                  Retry
                </button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="w-full">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-lg font-semibold">Oil & Fuel Price Trends</h3>
        <div className="flex flex-wrap items-center gap-4 text-sm">
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded-full bg-blue-600" />
            Oil Price
          </span>
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded-full bg-green-500" />
            Petrol
          </span>
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded-full bg-orange-500" />
            Diesel
          </span>
        </div>
      </div>
      <div className="h-[300px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={data}
            margin={{ top: 10, right: 30, left: 0, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="date" tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <YAxis tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <Tooltip
              contentStyle={{
                backgroundColor: "white",
                border: "1px solid #e2e8f0",
                borderRadius: "8px",
                padding: "12px",
              }}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="oil"
              stroke="#2563eb"
              strokeWidth={2}
              name="Oil Price"
              dot={{ r: 4 }}
            />
            <Line
              type="monotone"
              dataKey="petrol"
              stroke="#22c55e"
              strokeWidth={2}
              name="Petrol"
              dot={{ r: 4 }}
            />
            <Line
              type="monotone"
              dataKey="diesel"
              stroke="#f97316"
              strokeWidth={2}
              name="Diesel"
              dot={{ r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
