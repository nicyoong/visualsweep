import { Info, Lock, Sparkles } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";
import { APP_NAME, APP_VERSION } from "@/lib/appInfo";

export function AboutPage() {
  return (
    <section>
      <PageHeader
        title="About"
        description={`${APP_NAME} is a Windows desktop tool for finding and reviewing duplicate photos on this device.`}
      />
      <div className="grid grid-cols-[1.4fr_1fr] gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Sparkles className="h-3.5 w-3.5 text-accent" />
              What VisualSweep does
            </CardTitle>
            <CardDescription>Find duplicate photos. Compare the versions. Keep the best. Reclaim your storage.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-sm leading-relaxed text-muted-foreground">
            <p>
              VisualSweep scans the folders you choose on this computer, builds
              a local index of image metadata and perceptual hashes, and groups
              images that are exact copies or visually near-identical. Nothing
              is uploaded. No photograph leaves this device.
            </p>
            <p>
              The detection engine is advisory: VisualSweep never deletes
              anything. To free up space you move the duplicates you choose into
              the VisualSweep quarantine folder, which records the original
              path and lets you restore any file back at any time.
            </p>
          </CardContent>
        </Card>
        <div className="grid gap-5">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><Info className="h-3.5 w-3.5 text-accent" />Version</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="font-mono text-sm">{APP_VERSION}</p>
              <p className="mt-1 text-[11px] text-muted-foreground">Built for Windows 10 / 11.</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><Lock className="h-3.5 w-3.5 text-success" />Privacy</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs leading-relaxed text-muted-foreground">
                VisualSweep stores the scan cache, thumbnails and the quarantine
                folder on this machine. No photographs, file paths or device
                identifiers are transmitted to the vendor. The only network
                call VisualSweep makes is to the Keygen licensing service,
                which validates the one-time purchase key on first launch and
                periodically revalidates the offline cache.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
}
