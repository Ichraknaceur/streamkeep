"use client";

import { AppSidebar } from "@/components/app-sidebar";
import { SiteHeader } from "@/components/site-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const config = [
  { label: "API URL", value: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8080" },
  { label: "Chatbot URL", value: process.env.NEXT_PUBLIC_CHATBOT_URL ?? "http://localhost:8090" },
  { label: "Model Name", value: "churn-classifier" },
  { label: "AUC Threshold", value: "0.80" },
  { label: "High Risk Threshold", value: "75%" },
  { label: "Medium Risk Threshold", value: "45%" },
];

export default function SettingsPage() {
  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title="Settings" />
        <main className="flex-1 p-6 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Platform Configuration</CardTitle>
            </CardHeader>
            <CardContent>
              <dl className="divide-y">
                {config.map(({ label, value }) => (
                  <div key={label} className="flex justify-between py-3 text-sm">
                    <dt className="text-muted-foreground">{label}</dt>
                    <dd className="font-mono font-medium">{value}</dd>
                  </div>
                ))}
              </dl>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Risk Levels</CardTitle>
            </CardHeader>
            <CardContent>
              <dl className="divide-y">
                <div className="flex justify-between py-3 text-sm">
                  <dt className="text-red-500 font-medium">High</dt>
                  <dd className="text-muted-foreground">Churn probability ≥ 75%</dd>
                </div>
                <div className="flex justify-between py-3 text-sm">
                  <dt className="text-yellow-500 font-medium">Medium</dt>
                  <dd className="text-muted-foreground">Churn probability 45–74%</dd>
                </div>
                <div className="flex justify-between py-3 text-sm">
                  <dt className="text-green-500 font-medium">Low</dt>
                  <dd className="text-muted-foreground">Churn probability &lt; 45%</dd>
                </div>
              </dl>
            </CardContent>
          </Card>
        </main>
      </div>
    </div>
  );
}
