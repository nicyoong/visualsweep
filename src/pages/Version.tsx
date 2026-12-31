import { CheckCircle2, Download, RefreshCw } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, Badge } from "@/components/ui/surface";
import { APP_NAME, APP_VERSION } from "@/lib/appInfo";

export function VersionPage() {
  return (
    <section>
      <PageHeader
        title="Version and updates"
        description="The version of VisualSweep you are running, and how updates work."
      />
      <div className="grid grid-cols-[1.4fr_1fr] gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <RefreshCw className="h-3.5 w-3.5 text-accent" />Current build
            </CardTitle>
            <CardDescription>The application build currently installed on this machine.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-3">
              <span className="font-mono text-2xl font-semibold">{APP_VERSION}</span>
              <Badge variant="success"><CheckCircle2 className="h-3 w-3" />Installed</Badge>
            </div>
            <p className="text-xs leading-relaxed text-muted-foreground">
              VisualSweep is a one-time purchase. The version you own keeps
              working even when newer versions ship. Free updates are available
              from the download page; the license key you activated is not
              tied to a specific version.
            </p>
            <dl className="grid grid-cols-[130px_1fr] gap-y-2 text-xs text-muted-foreground">
              <dt>Application</dt><dd className="font-mono text-foreground">{APP_NAME}</dd>
              <dt>Identifier</dt><dd className="font-mono text-foreground">com.visualsweep.app</dd>
              <dt>Platform</dt><dd className="font-mono text-foreground">Windows 10 / 11 (x64)</dd>
              <dt>Detection</dt><dd className="text-foreground">SHA-256 exact + 64-bit perceptual hash</dd>
              <dt>Update channel</dt><dd className="text-foreground">Manual download</dd>
            </dl>
          </CardContent>
        </Card>
        <div className="grid gap-5">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><Download className="h-3.5 w-3.5 text-accent" />Getting updates</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs leading-relaxed text-muted-foreground">
                To install a new version, download the latest installer from the
                download page. Run the installer: it will upgrade the existing
                install without touching your scan cache, thumbnail cache or
                quarantine folder.
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Changelog</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs leading-relaxed text-muted-foreground">
                The full list of changes in each release is on the Changelog
                page.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
}
