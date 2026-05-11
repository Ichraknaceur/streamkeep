"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TrendingUp, TrendingDown, Users, AlertTriangle } from "lucide-react";

type Stats = {
  total_subscribers: number;
  high_risk: number;
  medium_risk: number;
  churn_rate: number;
  predicted_count: number;
};

export function SectionCards() {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/stats`)
      .then((r) => r.json())
      .then(setStats)
      .catch(() =>
        setStats({ total_subscribers: 0, high_risk: 0, medium_risk: 0, churn_rate: 0, predicted_count: 0 })
      );
  }, []);

  if (!stats) return null;

  const cards = [
    {
      title: "Total Subscribers",
      value: stats.total_subscribers.toLocaleString(),
      icon: Users,
      description: "Subscribers in the platform",
      trend: "up",
    },
    {
      title: "High Risk",
      value: stats.high_risk.toLocaleString(),
      icon: AlertTriangle,
      description: "Churn probability > 75%",
      trend: "down",
    },
    {
      title: "Churn Rate",
      value: `${(stats.churn_rate * 100).toFixed(1)}%`,
      icon: TrendingDown,
      description: "Based on labelled data",
      trend: "down",
    },
    {
      title: "Predictions Made",
      value: stats.predicted_count.toLocaleString(),
      icon: TrendingUp,
      description: "Subscribers scored by model",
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
