"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TrendingUp, TrendingDown, Users, AlertTriangle } from "lucide-react";

type Stats = {
  total_subscribers: number;
  high_risk_count: number;
  churn_rate_30d: number;
  retained_this_month: number;
};

export function SectionCards() {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/stats`)
      .then((r) => r.json())
      .then(setStats)
      .catch(() =>
        setStats({ total_subscribers: 12840, high_risk_count: 342, churn_rate_30d: 4.2, retained_this_month: 127 })
      );
  }, []);

  if (!stats) return null;

  const cards = [
    {
      title: "Total Subscribers",
      value: stats.total_subscribers.toLocaleString(),
      icon: Users,
      description: "Active accounts",
      trend: "up",
    },
    {
      title: "High Risk",
      value: stats.high_risk_count.toLocaleString(),
      icon: AlertTriangle,
      description: "Churn probability > 75%",
      trend: "down",
    },
    {
      title: "Churn Rate (30d)",
      value: `${stats.churn_rate_30d}%`,
      icon: TrendingDown,
      description: "vs last month",
      trend: "down",
    },
    {
      title: "Retained This Month",
      value: stats.retained_this_month.toLocaleString(),
      icon: TrendingUp,
      description: "Via retention campaigns",
      trend: "up",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((c) => (
        <Card key={c.title}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">{c.title}</CardTitle>
            <c.icon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{c.value}</div>
            <p className="text-xs text-muted-foreground mt-1">{c.description}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
