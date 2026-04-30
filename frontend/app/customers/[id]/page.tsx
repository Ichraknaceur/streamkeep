"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AppSidebar } from "@/components/app-sidebar";
import { SiteHeader } from "@/components/site-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

type Subscriber = {
  subscriber_id: string;
  plan_type: string;
  watch_hours_30d: number;
  inactivity_days: number;
  churn_probability?: number;
  risk_level?: string;
};

const riskColor: Record<string, string> = {
  high: "destructive",
  medium: "secondary",
  low: "outline",
};

export default function SubscriberDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [subscriber, setSubscriber] = useState<Subscriber | null>(null);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/subscribers/${id}`)
      .then((r) => r.json())
      .then(setSubscriber)
      .catch(console.error);
  }, [id]);

  if (!subscriber) {
    return <div className="p-8 text-muted-foreground">Loading...</div>;
  }

  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title={`Subscriber — ${subscriber.subscriber_id}`} />
        <main className="flex-1 p-6 space-y-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Card>
              <CardHeader><CardTitle className="text-sm">Plan</CardTitle></CardHeader>
              <CardContent className="text-2xl font-semibold capitalize">{subscriber.plan_type}</CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle className="text-sm">Watch hours (30d)</CardTitle></CardHeader>
              <CardContent className="text-2xl font-semibold">{subscriber.watch_hours_30d}h</CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle className="text-sm">Inactivity</CardTitle></CardHeader>
              <CardContent className="text-2xl font-semibold">{subscriber.inactivity_days} days</CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle className="text-sm">Churn risk</CardTitle></CardHeader>
              <CardContent>
                {subscriber.risk_level && (
                  <Badge variant={riskColor[subscriber.risk_level] as any}>
                    {subscriber.risk_level.toUpperCase()} — {((subscriber.churn_probability ?? 0) * 100).toFixed(1)}%
                  </Badge>
                )}
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    </div>
  );
}
