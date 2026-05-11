"use client";

import { useEffect, useState } from "react";
import { AppSidebar } from "@/components/app-sidebar";
import { SiteHeader } from "@/components/site-header";
import { DataTable } from "@/components/data-table";
import { columns, type Subscriber } from "@/components/columns";
import { Button } from "@/components/ui/button";
import { BrainCircuit } from "lucide-react";
import { cn } from "@/lib/utils";

type RiskFilter = "all" | "high" | "medium" | "low";

const RISK_FILTERS: { value: RiskFilter; label: string; className: string }[] = [
  { value: "all",    label: "All",    className: "" },
  { value: "high",   label: "🔴 High",   className: "border-red-500 text-red-500 hover:bg-red-50" },
  { value: "medium", label: "🟡 Medium", className: "border-yellow-500 text-yellow-600 hover:bg-yellow-50" },
  { value: "low",    label: "🟢 Low",    className: "border-green-500 text-green-600 hover:bg-green-50" },
];

export default function CustomersPage() {
  const [data, setData] = useState<Subscriber[]>([]);
  const [riskFilter, setRiskFilter] = useState<RiskFilter>("all");
  const [scoring, setScoring] = useState(false);
  const [scoreResult, setScoreResult] = useState<string | null>(null);

  const fetchSubscribers = (risk: RiskFilter = riskFilter) => {
    const params = new URLSearchParams({ page_size: "100" });
    if (risk !== "all") params.set("risk_level", risk);
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/subscribers?${params}`)
      .then((r) => r.json())
      .then((res) => setData(res.subscribers ?? []))
      .catch(console.error);
  };

  useEffect(() => { fetchSubscribers(riskFilter); }, [riskFilter]);

  const handleScoreAll = async () => {
    setScoring(true);
    setScoreResult(null);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/predict/all`, { method: "POST" });
      const result = await res.json();
      setScoreResult(`✅ ${result.scored} scored — High: ${result.high_risk} · Medium: ${result.medium_risk} · Low: ${result.low_risk}`);
      fetchSubscribers(riskFilter);
    } catch {
      setScoreResult("❌ Scoring failed. Is the model deployed?");
    } finally {
      setScoring(false);
    }
  };

  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title="Subscribers" />
        <main className="flex-1 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              {RISK_FILTERS.map(({ value, label, className }) => (
                <Button
                  key={value}
                  variant="outline"
                  size="sm"
                  onClick={() => setRiskFilter(value)}
                  className={cn(className, riskFilter === value && "font-bold bg-accent")}
                >
                  {label}
                </Button>
              ))}
            </div>
            <div className="flex items-center gap-3">
              {scoreResult && <span className="text-sm text-muted-foreground">{scoreResult}</span>}
              <Button onClick={handleScoreAll} disabled={scoring} size="sm">
                <BrainCircuit className="h-4 w-4 mr-2" />
                {scoring ? "Scoring..." : "Score All"}
              </Button>
            </div>
          </div>
          <DataTable columns={columns} data={data} />
        </main>
      </div>
    </div>
  );
}
