/* eslint-disable @typescript-eslint/no-explicit-any */
// src/components/dashboard/forecast-chart.tsx
"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Area,
  ComposedChart,
} from "recharts";
import { TrendingUp } from "lucide-react";

const data = [
  { year: "2020", actual: 35, forecast: null },
  { year: "2021", actual: 38, forecast: null },
  { year: "2022", actual: 42, forecast: null },
  { year: "2023", actual: 45, forecast: null },
  { year: "2024", actual: 48, forecast: null },
  { year: "2025", actual: 52, forecast: null },
  { year: "2026", actual: null, forecast: 55 },
  { year: "2027", actual: null, forecast: 57 },
  { year: "2028", actual: null, forecast: 59 },
  { year: "2029", actual: null, forecast: 62 },
  { year: "2030", actual: null, forecast: 65 },
];

export function ForecastChart() {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-semibold">Spending Forecast</h3>
          <p className="text-sm text-muted-foreground">
            Predicted household spending based on oil trends
          </p>
        </div>
        <div className="flex items-center gap-2 text-sm">
          <TrendingUp className="h-4 w-4 text-green-500" />
          <span className="text-green-500 font-medium">+3.2% YoY</span>
        </div>
      </div>

      <div className="h-[300px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data}>
            <defs>
              <linearGradient id="forecastGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3} />
                <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis dataKey="year" className="text-xs" />
            <YAxis className="text-xs" />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(var(--background))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "8px",
              }}
              formatter={(value: any) => [value ? `£${value.toFixed(1)}` : "N/A", "Spending"]}
            />
            <Legend />
            <Area
              type="monotone"
              dataKey="forecast"
              stroke="hsl(var(--primary))"
              strokeWidth={2}
              fill="url(#forecastGradient)"
              name="Forecast"
              strokeDasharray="5 5"
            />
            <Line
              type="monotone"
              dataKey="actual"
              stroke="#22c55e"
              strokeWidth={2}
              name="Historical"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-5 gap-2 text-sm">
        <div className="p-3 rounded-lg bg-primary/10 text-center">
          <p className="text-xs text-muted-foreground">2026</p>
          <p className="font-bold text-primary">£55.1</p>
        </div>
        <div className="p-3 rounded-lg bg-primary/10 text-center">
          <p className="text-xs text-muted-foreground">2027</p>
          <p className="font-bold text-primary">£57.2</p>
        </div>
        <div className="p-3 rounded-lg bg-primary/10 text-center">
          <p className="text-xs text-muted-foreground">2028</p>
          <p className="font-bold text-primary">£59.4</p>
        </div>
        <div className="p-3 rounded-lg bg-primary/10 text-center">
          <p className="text-xs text-muted-foreground">2029</p>
          <p className="font-bold text-primary">£61.8</p>
        </div>
        <div className="p-3 rounded-lg bg-primary/10 text-center">
          <p className="text-xs text-muted-foreground">2030</p>
          <p className="font-bold text-primary">£64.3</p>
        </div>
      </div>
    </div>
  );
}