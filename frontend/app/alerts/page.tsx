"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppSidebar } from "@/components/app-sidebar";
import { SiteHeader } from "@/components/site-header";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { AlertTriangle } from "lucide-react";

type Subscriber = {
  subscriber_id: string;
  plan_type: string;
  watch_hours_30d: number;
  inactivity_days: number;
  churn_probability: number | null;
  risk_level: string | null;
};

export default function AlertsPage() {
  const [subscribers, setSubscribers] = useState<Subscriber[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/subscribers?risk_level=high&page_size=50`)
      .then((r) => r.json())
      .then((res) => setSubscribers(res.subscribers ?? []))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title="High Risk Alerts" />
        <main className="flex-1 p-6 space-y-4">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <AlertTriangle className="h-4 w-4 text-destructive" />
            <span>
              {loading ? "Loading..." : `${subscribers.length} subscribers with churn probability > 75%`}
            </span>
          </div>

          <div className="space-y-2">
            {subscribers.map((s) => (
              <Card key={s.subscriber_id}>
                <CardContent className="flex items-center justify-between py-3 px-4">
                  <div className="flex items-center gap-4">
                    <Link
                      href={`/customers/${s.subscriber_id}`}
                      className="font-mono text-sm font-medium underline underline-offset-2"
                    >
                      {s.subscriber_id}
                    </Link>
                    <span className="capitalize text-sm text-muted-foreground">{s.plan_type}</span>
                  </div>
                  <div className="flex items-center gap-6 text-sm">
                    <span className="text-muted-foreground">{s.watch_hours_30d}h watch</span>
                    <span className="text-muted-foreground">{s.inactivity_days}d inactive</span>
                    <Badge variant="destructive">
                      {s.churn_probability != null
                        ? `${(s.churn_probability * 100).toFixed(1)}%`
                        : "HIGH"}
                    </Badge>
                  </div>
                </CardContent>
              </Card>
            ))}

            {!loading && subscribers.length === 0 && (
              <p className="text-sm text-muted-foreground">
                No high-risk subscribers found. Run <code className="font-mono">/predict/batch</code> to score subscribers.
              </p>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
