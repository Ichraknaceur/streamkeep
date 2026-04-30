import { Bell } from "lucide-react";
import { Button } from "@/components/ui/button";

export function SiteHeader({ title }: { title: string }) {
  return (
    <header className="border-b px-6 py-4 flex items-center justify-between bg-background shrink-0">
      <h2 className="text-lg font-semibold">{title}</h2>
      <div className="flex items-center gap-2">
        <Button variant="ghost" size="icon">
          <Bell className="h-5 w-5" />
        </Button>
      </div>
    </header>
  );
}
