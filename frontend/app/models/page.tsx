"use client";

import { useEffect, useState } from "react";
import { AppSidebar } from "@/components/app-sidebar";
import { SiteHeader } from "@/components/site-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

type ModelVersion = {
  version: string;
  aliases: string[];
  run_id: string | null;
  auc: number | null;
  f1: number | null;
  created_at: string | null;
  is_production: boolean;
};

type ModelsResponse = {
  model_name: string;
  versions: ModelVersion[];
};

export default function ModelsPage() {
  const [data, setData] = useState<ModelsResponse | null>(null);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/models`)
      .then((r) => r.json())
      .then(setData)
      .catch(console.error);
  }, []);

  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex flex-col flex-1">
        <SiteHeader title="ML Models" />
        <main className="flex-1 p-6 space-y-4">
          {data && (
            <p className="text-sm text-muted-foreground">
              Registered model: <span className="font-medium text-foreground">{data.model_name}</span>
            </p>
          )}
          <div className="space-y-3">
            {data?.versions.map((v) => (
              <Card key={v.version}>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium">
                    Version {v.version}
                  </CardTitle>
                  <div className="flex gap-2">
                    {v.is_production && <Badge>Production</Badge>}
                    {v.aliases.filter((a) => a !== "production").map((a) => (
                      <Badge key={a} variant="secondary">{a}</Badge>
                    ))}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <p className="text-muted-foreground">AUC-ROC</p>
                      <p className="font-semibold text-lg">
                        {v.auc != null ? v.auc.toFixed(4) : "—"}
                      </p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">F1 Score</p>
                      <p className="font-semibold text-lg">
                        {v.f1 != null ? v.f1.toFixed(4) : "—"}
                      </p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Run ID</p>
                      <p className="font-mono text-xs truncate">{v.run_id ?? "—"}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Created</p>
                      <p>{v.created_at ? new Date(v.created_at).toLocaleDateString() : "—"}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
            {data?.versions.length === 0 && (
              <p className="text-muted-foreground text-sm">No model versions found. Run the training pipeline first.</p>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
