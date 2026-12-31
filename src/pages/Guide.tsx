import { Clock3, FileSearch, FolderOpen, Layers, Play, ShieldCheck, Square } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

export function GuidePage() {
  return (
    <section>
      <PageHeader
        title="User guide"
        description="How to use VisualSweep to find, review and clean up duplicate photos."
      />
      <div className="grid grid-cols-2 gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><FolderOpen className="h-3.5 w-3.5 text-accent" />Start a scan</CardTitle>
            <CardDescription>Choose where to look, how strictly to compare.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs leading-relaxed text-muted-foreground">
            <p>On the Scan page, click Browse to pick a folder. Tick Include subfolders to scan everything under it. Pick Exact only if you just want byte-identical copies, or Visual similarity to also find near duplicates (resized photos, slight crops, JPEG re-encodes).</p>
            <p>The similarity threshold controls how loose Visual similarity is. The default of 90 is a good starting point. Press Start Scan.</p>
            <p>You can cancel a scan at any time; the engine writes progress to disk so you can pick up where you left off.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Layers className="h-3.5 w-3.5 text-accent" />Review results</CardTitle>
            <CardDescription>Each group is a set of images that look the same.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs leading-relaxed text-muted-foreground">
            <p>On the Results page, each group shows a suggested keeper: the highest resolution copy. The other copies are the duplicates. The "Recoverable storage" number is the total size of the non-keeper files.</p>
            <p>Tick the duplicates you want to move out of your library. Use the keyboard shortcuts to jump between groups.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><ShieldCheck className="h-3.5 w-3.5 text-success" />Quarantine, not delete</CardTitle>
            <CardDescription>VisualSweep never deletes your photos.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs leading-relaxed text-muted-foreground">
            <p>Press "Quarantine selected" to move the ticked files into the VisualSweep quarantine folder. Each move records the original path in a local manifest.</p>
            <p>On the Quarantine page you can restore a single file, or restore all. A restore moves the file back to its recorded original path, and refuses to overwrite anything that has reappeared in the meantime.</p>
            <p>The quarantine folder lives in your Pictures directory by default, so it follows OneDrive and renamed profiles.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Clock3 className="h-3.5 w-3.5 text-accent" />Settings</CardTitle>
            <CardDescription>Thread count, thumbnail cache, theme, quarantine folder.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs leading-relaxed text-muted-foreground">
            <p>Threads: how many worker threads the scan uses. The default is the number of logical processors on this machine.</p>
            <p>Thumbnail cache: cached previews keep the Results page fast. The cache size limit controls how much disk they may use.</p>
            <p>Quarantine location: change it if you want the held files in a different folder.</p>
            <p>Theme: System, Dark or Light.</p>
          </CardContent>
        </Card>
      </div>
      <div className="mt-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Play className="h-3.5 w-3.5 text-accent" />A typical cleanup session</CardTitle>
            <CardDescription>The whole flow in six steps.</CardDescription>
          </CardHeader>
          <CardContent>
            <ol className="grid grid-cols-6 gap-2 text-xs text-muted-foreground">
              <li className="rounded-lg border border-border bg-surface p-3"><FileSearch className="mb-2 h-4 w-4 text-accent" /><strong>1. Scan.</strong> Pick a folder.</li>
              <li className="rounded-lg border border-border bg-surface p-3"><Layers className="mb-2 h-4 w-4 text-accent" /><strong>2. Group.</strong> Review the duplicates.</li>
              <li className="rounded-lg border border-border bg-surface p-3"><ShieldCheck className="mb-2 h-4 w-4 text-success" /><strong>3. Quarantine.</strong> Move the chosen copies.</li>
              <li className="rounded-lg border border-border bg-surface p-3"><Square className="mb-2 h-4 w-4 text-accent" /><strong>4. Restore.</strong> Undo any mistake.</li>
              <li className="rounded-lg border border-border bg-surface p-3"><FileSearch className="mb-2 h-4 w-4 text-accent" /><strong>5. Verify.</strong> Re-scan after a few days.</li>
              <li className="rounded-lg border border-border bg-surface p-3"><Clock3 className="mb-2 h-4 w-4 text-accent" /><strong>6. Repeat.</strong> When a new batch of photos lands.</li>
            </ol>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
