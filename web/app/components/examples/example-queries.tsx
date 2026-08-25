// src/components/examples/example-queries.tsx
"use client"

import { useExampleQueries } from "@/lib/api/queries"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Sparkles } from "lucide-react"
import { triggerExampleQuery } from "@/app/components/dashboard/query-bar"

interface ExampleQueriesProps {
  onExampleClick?: (query: string) => void
}

export function ExampleQueries({ onExampleClick }: ExampleQueriesProps) {
  const { data: examples, isLoading } = useExampleQueries()

  if (isLoading || !examples) {
    return null
  }

  const handleExampleClick = (example: string) => {
    console.log("📝 Example clicked:", example)

    // Trigger the query bar to update and submit
    triggerExampleQuery(example)

    // Also call the parent callback if provided
    if (onExampleClick) {
      console.log("🔄 Calling parent onExampleClick")
      onExampleClick(example)
    }
  }

  return (
    <Card>
      <CardContent className="p-4">
        <div className="mb-3 flex items-center gap-2">
          <Sparkles className="text-primary h-4 w-4" />
          <span className="text-sm font-medium">Quick Examples</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {examples.slice(0, 6).map((example: string, index: number) => (
            <Badge
              key={index}
              variant="outline"
              className="hover:bg-muted cursor-pointer px-3 py-1.5 text-xs transition-colors"
              onClick={() => handleExampleClick(example)}
            >
              {example.length > 40 ? example.slice(0, 40) + "..." : example}
            </Badge>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
