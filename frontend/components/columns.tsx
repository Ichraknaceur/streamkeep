"use client";

import type { ColumnDef } from "@tanstack/react-table";
import Link from "next/link";
import { ArrowUpDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export type Subscriber = {
  subscriber_id: string;
  plan_type: string;
  watch_hours_30d: number;
  inactivity_days: number;
  churn_probability: number | null;
  risk_level: "low" | "medium" | "high" | null;
};

const riskVariant: Record<string, "destructive" | "secondary" | "outline"> = {
  high: "destructive",
  medium: "secondary",
  low: "outline",
};

export const columns: ColumnDef<Subscriber>[] = [
  {
    accessorKey: "subscriber_id",
    header: "Subscriber ID",
    cell: ({ row }) => (
      <Link href={`/customers/${row.original.subscriber_id}`} className="font-medium underline underline-offset-2">
        {row.original.subscriber_id}
      </Link>
    ),
  },
  {
    accessorKey: "plan_type",
    header: "Plan",
    cell: ({ row }) => <span className="capitalize">{row.original.plan_type}</span>,
  },
  {
    accessorKey: "watch_hours_30d",
    header: ({ column }) => (
      <Button variant="ghost" onClick={() => column.toggleSorting()}>
        Watch Hours (30d) <ArrowUpDown className="ml-2 h-4 w-4" />
      </Button>
    ),
    cell: ({ row }) => `${row.original.watch_hours_30d}h`,
  },
  {
    accessorKey: "inactivity_days",
    header: ({ column }) => (
      <Button variant="ghost" onClick={() => column.toggleSorting()}>
        Inactivity <ArrowUpDown className="ml-2 h-4 w-4" />
      </Button>
    ),
    cell: ({ row }) => `${row.original.inactivity_days}d`,
  },
  {
    accessorKey: "churn_probability",
    header: ({ column }) => (
      <Button variant="ghost" onClick={() => column.toggleSorting()}>
        Churn Score <ArrowUpDown className="ml-2 h-4 w-4" />
      </Button>
    ),
    cell: ({ row }) =>
      row.original.churn_probability != null
        ? `${(row.original.churn_probability * 100).toFixed(1)}%`
        : "—",
  },
  {
    accessorKey: "risk_level",
    header: "Risk",
    cell: ({ row }) =>
      row.original.risk_level ? (
        <Badge variant={riskVariant[row.original.risk_level]}>
          {row.original.risk_level.toUpperCase()}
        </Badge>
      ) : (
        <span className="text-muted-foreground text-xs">Not scored</span>
      ),
  },
];
