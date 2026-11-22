import type { ComponentType } from "react";
import { AppLayout } from "@/components/layout/AppLayout";
import { Sidebar } from "@/components/layout/Sidebar";
import { useActivePage } from "@/hooks/useActivePage";
import { DashboardPage } from "@/pages/Dashboard";
import { ResultsPage } from "@/pages/Results";
import { ScanPage } from "@/pages/Scan";
import { SettingsPage } from "@/pages/Settings";

const pages: Record<string, ComponentType> = {
  Dashboard: DashboardPage,
  Scan: ScanPage,
  Results: ResultsPage,
  Settings: SettingsPage,
};

export default function App() {
  const active = useActivePage();
  const Page = pages[active] ?? DashboardPage;
  return (
    <AppLayout sidebar={<Sidebar active={active} />}>
      <Page />
    </AppLayout>
  );
}
