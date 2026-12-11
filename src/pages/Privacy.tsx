import { FileText } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

export function PrivacyPage() {
  return (
    <section>
      <PageHeader
        title="Privacy policy"
        description="What VisualSweep stores on your device and when it contacts the network."
      />
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-3.5 w-3.5 text-accent" />
            VisualSweep privacy policy
          </CardTitle>
          <CardDescription>Version 1.0, first release, December 2026.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4 text-sm leading-relaxed text-muted-foreground">
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">What VisualSweep never does</h3>
              <ul className="list-disc space-y-1 pl-5">
                <li>VisualSweep does not sell, rent or transmit your photographs.</li>
                <li>VisualSweep does not upload scan results, file paths, file names, image content or any byte of your media to a server.</li>
                <li>VisualSweep does not collect advertising or analytics identifiers.</li>
                <li>VisualSweep does not use the Microsoft advertising identifier.</li>
              </ul>
            </section>
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">What VisualSweep stores on your machine</h3>
              <p>All data lives in two locations on the machine you install VisualSweep:</p>
              <ol className="mt-2 list-decimal space-y-2 pl-5">
                <li>
                  <strong>Application data</strong> (`%APPDATA%\com.visualsweep.app\`):
                  <ul className="mt-1 list-disc space-y-1 pl-5 text-xs">
                    <li><code className="font-mono">cache.db</code>: a local SQLite index of scanned images.</li>
                    <li><code className="font-mono">thumbnails\</code>: cached preview images.</li>
                    <li><code className="font-mono">license.json</code>: the local license state.</li>
                    <li><code className="font-mono">license.lic</code>: an optional offline license file you imported.</li>
                  </ul>
                </li>
                <li>
                  <strong>Quarantine folder</strong> (<code className="font-mono">%USERPROFILE%\Pictures\VisualSweep Quarantine\</code>):
                  copies of the files you explicitly chose to move out of your library, with the original path recorded so they can be restored.
                </li>
              </ol>
              <p className="mt-2">
                You can delete the application data directory at any time. VisualSweep will rebuild its cache on the next scan. You can move the quarantine folder from Settings.
              </p>
            </section>
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">What VisualSweep sends to the network</h3>
              <p>
                VisualSweep makes exactly one kind of network call: it validates the license key on first
                activation and on app startup, against the Keygen licensing service at
                <code className="ml-1 font-mono">https://api.keygen.sh</code>. That call sends the license key
                you entered, a coarse machine fingerprint, and a nonce. It does not send any information
                about the files you scan, any photograph, file name or file path, or any telemetry.
              </p>
              <p className="mt-2">
                If you are offline, the previously validated license keeps working for up to 30 days.
              </p>
            </section>
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">Deleting all your data</h3>
              <ol className="list-decimal space-y-1 pl-5">
                <li>Run the VisualSweep uninstaller.</li>
                <li>Delete the application data directory `%APPDATA%\com.visualsweep.app`.</li>
                <li>Delete the quarantine folder `%USERPROFILE%\Pictures\VisualSweep Quarantine`.</li>
              </ol>
            </section>
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">Children's data</h3>
              <p>
                VisualSweep is not directed at children under 13 and does not knowingly process the data
                of children under 13.
              </p>
            </section>
            <section>
              <h3 className="mb-2 text-base font-semibold text-foreground">Contact</h3>
              <p>
                For privacy questions, or to request a copy or deletion of stored data, open a support
                ticket from the app.
              </p>
            </section>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}
