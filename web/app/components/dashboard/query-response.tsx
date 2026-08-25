/* eslint-disable @typescript-eslint/no-unused-vars */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/query-response.tsx
"use client"

import { Card, CardContent } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ComposedChart,
  Area,
} from "recharts"
import { AlertCircle, CheckCircle2 } from "lucide-react"
import type { QueryResponse as QueryResponseType } from "@/lib/api/queries"

interface QueryResponseProps {
  data?: QueryResponseType
  isLoading?: boolean
  isError?: boolean
  error?: any
}

export function QueryResponse({
  data,
  isLoading,
  isError,
  error,
}: QueryResponseProps) {
  if (isLoading) {
    return (
      <Card>
        <CardContent className="p-6">
          <div className="flex min-h-[300px] flex-col items-center justify-center space-y-4">
            <Skeleton className="h-8 w-8 rounded-full" />
            <Skeleton className="h-4 w-48" />
            <Skeleton className="h-48 w-full" />
          </div>
        </CardContent>
      </Card>
    )
  }

  if (isError) {
    return (
      <Card>
        <CardContent className="p-6">
          <div className="flex min-h-[300px] flex-col items-center justify-center">
            <AlertCircle className="text-destructive mb-4 h-12 w-12" />
            <p className="text-destructive font-medium">
              Failed to process query
            </p>
            <p className="text-muted-foreground text-sm">
              {error?.message || "Please try again"}
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!data || !data.success) {
    return (
      <Card>
        <CardContent className="p-6">
          <div className="flex min-h-[200px] flex-col items-center justify-center">
            <p className="text-muted-foreground">
              Enter a query to see results
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  const { chart_data, analysis, insights } = data

  const renderChart = () => {
    if (!chart_data) return null

    const { type, x, y, series, title } = chart_data

    // Transform data for Recharts - Line/Bar charts
    const chartData =
      series?.[0]?.data?.map((value: any, index: number) => {
        const dataPoint: any = { name: x?.[index] || index, value: value }
        // Add additional series
        series?.forEach((s: any, i: number) => {
          dataPoint[`series_${i}`] = s.data?.[index] || 0
        })
        return dataPoint
      }) || []

    // Scatter chart data
    const scatterData =
      x?.map((xVal: number, i: number) => ({
        x: xVal,
        y: y?.[i] || 0,
      })) || []

    switch (type) {
      case "line":
        return (
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis dataKey="name" className="text-xs" />
              <YAxis className="text-xs" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--background))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                }}
              />
              <Legend />
              {series?.map((s: any, i: number) => (
                <Area
                  key={i}
                  type="monotone"
                  dataKey={`series_${i}`}
                  stroke={
                    [
                      "hsl(var(--primary))",
                      "#22c55e",
                      "#f97316",
                      "#8b5cf6",
                      "#ef4444",
                    ][i % 5]
                  }
                  strokeWidth={2}
                  name={s.name || `Series ${i + 1}`}
                  fill={`url(#gradient_${i})`}
                />
              ))}
            </ComposedChart>
          </ResponsiveContainer>
        )

      case "bar":
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis dataKey="name" className="text-xs" />
              <YAxis className="text-xs" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--background))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                }}
              />
              <Legend />
              {series?.map((s: any, i: number) => (
                <Bar
                  key={i}
                  dataKey={`series_${i}`}
                  fill={
                    [
                      "hsl(var(--primary))",
                      "#22c55e",
                      "#f97316",
                      "#8b5cf6",
                      "#ef4444",
                    ][i % 5]
                  }
                  name={s.name || `Series ${i + 1}`}
                  radius={[4, 4, 0, 0]}
                />
              ))}
            </BarChart>
          </ResponsiveContainer>
        )

      case "scatter":
        return (
          <ResponsiveContainer width="100%" height={300}>
            <ScatterChart>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis
                dataKey="x"
                className="text-xs"
                label={{ value: chart_data.x_label || "X", position: "bottom" }}
              />
              <YAxis
                dataKey="y"
                className="text-xs"
                label={{
                  value: chart_data.y_label || "Y",
                  angle: -90,
                  position: "left",
                }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--background))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                }}
                formatter={(value: any) => [value, ""]}
              />
              <Scatter data={scatterData} fill="hsl(var(--primary))" />
            </ScatterChart>
          </ResponsiveContainer>
        )

      default:
        return (
          <p className="text-muted-foreground">
            Unsupported chart type: {type}
          </p>
        )
    }
  }

  return (
    <div className="space-y-6">
      {chart_data && (
        <Card>
          <CardContent className="p-6">
            <h3 className="mb-4 text-lg font-semibold">
              {chart_data?.title || "Query Results"}
            </h3>
            {renderChart()}
          </CardContent>
        </Card>
      )}

      {analysis && (
        <Card>
          <CardContent className="p-6">
            <h4 className="mb-4 font-semibold">Analysis</h4>
            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              {analysis.elasticity !== undefined && (
                <div className="bg-primary/10 border-primary/20 rounded-lg border p-3">
                  <p className="text-muted-foreground text-xs">Elasticity</p>
                  <p className="text-primary text-lg font-bold">
                    {analysis.elasticity.toFixed(2)}
                  </p>
                </div>
              )}
              {analysis.lag_months !== undefined && (
                <div className="rounded-lg border border-purple-500/20 bg-purple-500/10 p-3">
                  <p className="text-muted-foreground text-xs">Lag Effect</p>
                  <p className="text-lg font-bold text-purple-600">
                    {analysis.lag_months} months
                  </p>
                </div>
              )}
              {analysis.category && (
                <div className="rounded-lg border border-green-500/20 bg-green-500/10 p-3">
                  <p className="text-muted-foreground text-xs">Category</p>
                  <p className="text-lg font-bold text-green-600 capitalize">
                    {analysis.category}
                  </p>
                </div>
              )}
              {analysis.income_group && (
                <div className="rounded-lg border border-orange-500/20 bg-orange-500/10 p-3">
                  <p className="text-muted-foreground text-xs">Income Group</p>
                  <p className="text-lg font-bold text-orange-600">
                    {analysis.income_group}
                  </p>
                </div>
              )}
            </div>
            {analysis.interpretation && (
              <div className="bg-muted mt-4 rounded-lg p-4">
                <p className="text-sm">{analysis.interpretation}</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {insights && insights.length > 0 && (
        <Card>
          <CardContent className="p-6">
            <h4 className="mb-4 font-semibold">Key Insights</h4>
            <div className="space-y-2">
              {insights.map((insight: string, index: number) => (
                <div
                  key={index}
                  className="hover:bg-muted/50 flex items-start gap-2 rounded-lg p-2 transition-colors"
                >
                  <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-green-500" />
                  <p className="text-sm">{insight}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
