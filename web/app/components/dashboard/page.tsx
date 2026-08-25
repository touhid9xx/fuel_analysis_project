/* eslint-disable react-hooks/set-state-in-effect */
/* eslint-disable @typescript-eslint/no-explicit-any */
// src/app/dashboard/page.tsx
"use client"

import { useState, useEffect } from "react"
import { Header } from "@/app/components/layout/header"
import { QueryBar } from "@/app/components/dashboard/query-bar"
import { KPICards } from "@/app/components/dashboard/kpi-cards"
import { PriceChart } from "@/app/components/dashboard/price-chart"
import { SensitivityChart } from "@/app/components/dashboard/sensitivity-chart"
import { InsightsPanel } from "@/app/components/dashboard/insights-panel"
import { QueryResponse } from "@/app/components/dashboard/query-response"
import { ForecastChart } from "@/app/components/dashboard/forecast-chart"
import { ExampleQueries } from "@/app/components/examples/example-queries"
import { Card, CardContent } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { useHealthCheck } from "@/lib/api/queries"
import { Activity, BarChart3, TrendingUp, PieChart } from "lucide-react"

export default function DashboardPage() {
  const [queryResult, setQueryResult] = useState<any>(null)
  const [isQueryLoading, setIsQueryLoading] = useState(false)
  const [mounted, setMounted] = useState(false)
  const [activeTab, setActiveTab] = useState("dashboard")
  // Add a key to force re-render when switching tabs programmatically
  const [tabsKey, setTabsKey] = useState(0)
  const {
    data: health,
    isLoading: healthLoading,
    error,
    refetch,
  } = useHealthCheck()

  useEffect(() => {
    setMounted(true)
  }, [])

  // Manual refetch when component mounts
  useEffect(() => {
    if (mounted) {
      refetch()
    }
  }, [mounted, refetch])

  const handleQueryResult = (data: any, isLoading: boolean) => {
    setQueryResult(data)
    setIsQueryLoading(isLoading)
  }

  // Handle query submission - switches to analysis tab
  const handleQuerySubmit = (query: string) => {
    console.log("🔄 Switching to analysis tab...")
    setActiveTab("analysis")
    // Force tabs to re-render with new active tab
    setTabsKey((prev) => prev + 1)
  }

  // Handle example click - switches to analysis tab
  const handleExampleClick = (query: string) => {
    console.log("🔄 Example clicked, switching to analysis tab...")
    setActiveTab("analysis")
    // Force tabs to re-render with new active tab
    setTabsKey((prev) => prev + 1)
  }

  // Handle manual tab click - update state
  const handleTabChange = (value: string) => {
    console.log("📊 Tab changed to:", value)
    setActiveTab(value)
  }

  // Determine connection status
  const isConnected = health?.status === "healthy"
  const isError = health?.error || error || health?.success === false

  // Prevent hydration mismatch
  if (!mounted) {
    return null
  }

  console.log("📊 Current active tab:", activeTab)

  return (
    <div className="bg-background min-h-screen">
      <Header />

      <main className="container mx-auto max-w-7xl px-4 py-6">
        <div className="space-y-6">
          <QueryBar
            onResult={handleQueryResult}
            onQuerySubmit={handleQuerySubmit}
          />
          <ExampleQueries onExampleClick={handleExampleClick} />

          {/* Use key to force re-render when activeTab changes programmatically */}
          <Tabs
            key={tabsKey}
            defaultValue={activeTab}
            onValueChange={handleTabChange}
          >
            <TabsList className="bg-muted w-full justify-start rounded-lg p-1">
              <TabsTrigger
                value="dashboard"
                className="data-[state=active]:bg-background flex items-center gap-2"
              >
                <Activity className="h-4 w-4" />
                Dashboard
              </TabsTrigger>
              <TabsTrigger
                value="analysis"
                className="data-[state=active]:bg-background flex items-center gap-2"
              >
                <BarChart3 className="h-4 w-4" />
                Analysis
              </TabsTrigger>
              <TabsTrigger
                value="forecast"
                className="data-[state=active]:bg-background flex items-center gap-2"
              >
                <TrendingUp className="h-4 w-4" />
                Forecast
              </TabsTrigger>
              <TabsTrigger
                value="sensitivity"
                className="data-[state=active]:bg-background flex items-center gap-2"
              >
                <PieChart className="h-4 w-4" />
                Sensitivity
              </TabsTrigger>
            </TabsList>

            <TabsContent value="dashboard" className="mt-6 space-y-6">
              <KPICards />

              <Card>
                <CardContent className="p-4 md:p-6">
                  <PriceChart />
                </CardContent>
              </Card>

              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <Card>
                  <CardContent className="p-4 md:p-6">
                    <SensitivityChart />
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="p-4 md:p-6">
                    <InsightsPanel />
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="analysis" className="mt-6">
              <QueryResponse
                data={queryResult}
                isLoading={isQueryLoading}
                isError={false}
              />
            </TabsContent>

            <TabsContent value="forecast" className="mt-6">
              <Card>
                <CardContent className="p-4 md:p-6">
                  <ForecastChart />
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="sensitivity" className="mt-6">
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <Card>
                  <CardContent className="p-4 md:p-6">
                    <h3 className="mb-4 text-lg font-semibold">
                      Category Sensitivity
                    </h3>
                    <SensitivityChart />
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="p-4 md:p-6">
                    <h3 className="mb-4 text-lg font-semibold">
                      Income Group Impact
                    </h3>
                    <div className="space-y-4">
                      <div className="border-destructive/20 bg-destructive/10 rounded-lg border p-4">
                        <p className="text-destructive text-sm font-medium">
                          High Sensitivity
                        </p>
                        <p className="text-muted-foreground text-xs">
                          Fuel, Transport, Utilities
                        </p>
                      </div>
                      <div className="rounded-lg border border-yellow-500/20 bg-yellow-500/10 p-4">
                        <p className="text-sm font-medium text-yellow-600">
                          Medium Sensitivity
                        </p>
                        <p className="text-muted-foreground text-xs">Housing</p>
                      </div>
                      <div className="rounded-lg border border-green-500/20 bg-green-500/10 p-4">
                        <p className="text-sm font-medium text-green-600">
                          Low Sensitivity
                        </p>
                        <p className="text-muted-foreground text-xs">Food</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>
          </Tabs>

          <div className="text-muted-foreground border-t py-4 text-center text-sm">
            <p>Data sourced from UK CPIH, ONS, and Crude Oil Price indices</p>
            <p
              className={`mt-1 text-xs font-medium ${
                healthLoading
                  ? "text-yellow-500"
                  : isConnected
                    ? "text-green-500"
                    : "text-red-500"
              }`}
            >
              {healthLoading
                ? "⏳ Checking connection..."
                : isConnected
                  ? "✅ API Connected"
                  : "❌ API Disconnected"}
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
