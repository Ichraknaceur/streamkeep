"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const data = [
  { month: "Jan", churn: 5.1, retained: 94.9 },
  { month: "Feb", churn: 4.8, retained: 95.2 },
  { month: "Mar", churn: 5.4, retained: 94.6 },
  { month: "Apr", churn: 4.2, retained: 95.8 },
  { month: "May", churn: 3.9, retained: 96.1 },
  { month: "Jun", churn: 4.5, retained: 95.5 },
];

export function ChurnAreaChart() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Churn Rate Trend (6 months)</CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="colorChurn" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="colorRetained" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis dataKey="month" className="text-xs" />
            <YAxis className="text-xs" unit="%" />
            <Tooltip formatter={(v: number) => `${v}%`} />
            <Area type="monotone" dataKey="churn" stroke="#ef4444" fill="url(#colorChurn)" name="Churn" />
            <Area type="monotone" dataKey="retained" stroke="#3b82f6" fill="url(#colorRetained)" name="Retained" />
          </AreaChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
