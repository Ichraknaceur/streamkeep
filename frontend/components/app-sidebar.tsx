"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Users, BrainCircuit, Bell, Settings } from "lucide-react";
import { cn } from "@/lib/utils";

const nav = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/customers", label: "Subscribers", icon: Users },
  { href: "/models", label: "ML Models", icon: BrainCircuit },
  { href: "/alerts", label: "Alerts", icon: Bell },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppSidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-60 border-r bg-muted/30 flex flex-col py-4 gap-1 px-2 shrink-0">
      <div className="px-4 py-3 mb-4">
        <h1 className="text-lg font-bold tracking-tight">StreamKeep</h1>
        <p className="text-xs text-muted-foreground">Retention Platform</p>
      </div>

      {nav.map(({ href, label, icon: Icon }) => (
        <Link
          key={href}
          href={href}
          className={cn(
            "flex items-center gap-3 rounded-md px-4 py-2 text-sm font-medium transition-colors hover:bg-accent",
            pathname === href && "bg-accent text-accent-foreground"
          )}
        >
          <Icon className="h-4 w-4" />
          {label}
        </Link>
      ))}
    </aside>
  );
}
