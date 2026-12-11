import type { ComponentType } from "react";
import { AppLayout } from "@/components/layout/AppLayout";
import { Sidebar } from "@/components/layout/Sidebar";
import { useActivePage } from "@/hooks/useActivePage";
import { AboutPage } from "@/pages/About";
import { ChangelogPage } from "@/pages/Changelog";
import { DashboardPage } from "@/pages/Dashboard";
import { EulaPage } from "@/pages/Eula";
import { GuidePage } from "@/pages/Guide";
import { InstallPage } from "@/pages/Install";
import { LicensePage } from "@/pages/License";
import { PrivacyPage } from "@/pages/Privacy";
import { QuarantinePage } from "@/pages/Quarantine";
import { ResultsPage } from "@/pages/Results";
import { ScanPage } from "@/pages/Scan";
import { SettingsPage } from "@/pages/Settings";
import { TroubleshootPage } from "@/pages/Troubleshoot";
import { VersionPage } from "@/pages/Version";
import { AppProvider } from "@/state/AppContext";

const pages: Record<string, ComponentType> = {
  Dashboard: DashboardPage,
  Scan: ScanPage,
  Results: ResultsPage,
  Quarantine: QuarantinePage,
  Settings: SettingsPage,
  License: LicensePage,
  About: AboutPage,
  Version: VersionPage,
  Privacy: PrivacyPage,
  Eula: EulaPage,
  Install: InstallPage,
  Guide: GuidePage,
  Troubleshoot: TroubleshootPage,
  Changelog: ChangelogPage,
};

export default function App() {
  const active = useActivePage();
  const Page = pages[active] ?? DashboardPage;
  return (
    <AppProvider>
      <AppLayout sidebar={<Sidebar active={active} />} title={active}>
        <Page />
      </AppLayout>
    </AppProvider>
  );
}
