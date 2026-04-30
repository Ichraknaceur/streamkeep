"use client";

import { AppSidebar } from "@/components/app-sidebar";
import { SectionCards } from "@/components/section-cards";
import { ChurnAreaChart } from "@/components/chart-area-interactive";
import { SiteHeader } from "@/components/site-header";
import { Chatbot } from "@/components/chatbot";

export default function DashboardPage() {
  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title="Dashboard" />
        <main className="flex-1 p-6 space-y-6">
          <SectionCards />
          <ChurnAreaChart />
        </main>
      </div>
      <Chatbot />
    </div>
  );
}
