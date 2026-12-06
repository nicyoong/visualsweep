import { useState } from "react";
import { Play, Square } from "lucide-react";
import { FolderPicker } from "@/components/scan/FolderPicker";
import { ScanProgress } from "@/components/scan/ScanProgress";
import { Button } from "@/components/ui/button";
import { CheckboxField, SliderField } from "@/components/ui/controls";
import { PageHeader, SegmentedControl } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";
import { useApp } from "@/state/AppContext";
import type { DuplicateKind } from "@/types";

const modes = [
  { value: "exact", label: "Exact only" },
  { value: "similar", label: "Visual similarity" },
] as const;

export function ScanPage() {
  const { state, startScan, cancelScan, pickFolder } = useApp();
  const [folder, setFolder] = useState("C:/Users/Admin/Pictures");
  const [includeSubfolders, setIncludeSubfolders] = useState(true);
  const [mode, setMode] = useState<DuplicateKind>("similar");
  const [threshold, setThreshold] = useState(state.settings.threshold);
  const running = state.scan.status === "running";

  const browse = async () => {
    const picked = await pickFolder();
    if (picked) setFolder(picked);
  };

  return (
    <section>
      <PageHeader
        title="Scan"
        description="Choose where to look and how strictly to compare images."
        actions={
          running ? (
            <Button variant="destructive" onClick={cancelScan}><Square className="h-3.5 w-3.5" />Cancel</Button>
          ) : (
            <Button disabled={!folder} onClick={() => startScan({ folder, includeSubfolders, threads: state.settings.threads, mode, threshold })}>
              <Play className="h-3.5 w-3.5" />Start Scan
            </Button>
          )
        }
      />
      <div className="grid grid-cols-[1.15fr_1fr] gap-5">
        <Card>
          <CardHeader>
            <CardTitle>Scan configuration</CardTitle>
            <CardDescription>Nothing is deleted. Results are grouped for review.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <FolderPicker value={folder} onChange={setFolder} onBrowse={() => { void browse(); }} />
            <CheckboxField label="Include subfolders" checked={includeSubfolders} onChange={setIncludeSubfolders} />
            <div>
              <p className="mb-2 text-sm">Detection mode</p>
              <SegmentedControl label="Detection mode" options={modes} value={mode} onChange={setMode} />
              <p className="mt-2 text-[11px] leading-relaxed text-muted-foreground">
                Exact matches share the same file content. Visual similarity finds near duplicates.
              </p>
            </div>
            <SliderField label="Similarity threshold" value={threshold} min={50} max={100} step={5} onChange={setThreshold} />
            <p className="text-[11px] text-muted-foreground">Scores are rounded to the nearest 5 percent.</p>
          </CardContent>
        </Card>
        <ScanProgress scan={state.scan} error={state.error} />
      </div>
    </section>
  );
}
