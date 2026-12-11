import { Download, FolderOpen, Key, Play, Terminal } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

const steps = [
  {
    icon: Download,
    title: "Download the installer",
    body: "Run the VisualSweep_1.0.0_x64-setup.exe installer you downloaded. It will install VisualSweep to %LOCALAPPDATA%\\VisualSweep without requiring administrator privileges.",
  },
  {
    icon: Play,
    title: "Launch VisualSweep",
    body: "Start VisualSweep from the Start menu. On first launch, VisualSweep prepares its local engine. This can take up to a minute; do not close the window.",
  },
  {
    icon: Key,
    title: "Activate your license",
    body: "On the License page, enter the key from your purchase receipt and press Activate. The license binds to this machine. If you are offline, the activation will fall back to the cached validation, if one exists.",
  },
  {
    icon: FolderOpen,
    title: "Pick a folder to scan",
    body: "On the Scan page, choose a folder that contains photos. VisualSweep only scans the folders you pick. It never touches anything outside the folders you selected and the application data directory.",
  },
];

export function InstallPage() {
  return (
    <section>
      <PageHeader
        title="Installation"
        description="How to install, run and activate VisualSweep on Windows."
      />
      <div className="grid grid-cols-2 gap-5">
        {steps.map((step) => (
          <Card key={step.title}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <step.icon className="h-3.5 w-3.5 text-accent" />
                {step.title}
              </CardTitle>
              <CardDescription>{step.body}</CardDescription>
            </CardHeader>
          </Card>
        ))}
      </div>
      <div className="mt-5 grid grid-cols-2 gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Terminal className="h-3.5 w-3.5 text-accent" />Requirements</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="list-disc space-y-1 pl-5 text-xs text-muted-foreground">
              <li>Windows 10 or newer</li>
              <li>x64 architecture</li>
              <li>Microsoft Edge WebView2 Runtime (preinstalled on Windows 11; auto-installed on Windows 10 if missing)</li>
              <li>~950 MB free space for the application and the bundled engine</li>
            </ul>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Where files live</CardTitle>
          </CardHeader>
          <CardContent>
            <dl className="grid grid-cols-[160px_1fr] gap-y-1 text-xs text-muted-foreground">
              <dt>Application</dt><dd className="font-mono text-foreground">%LOCALAPPDATA%\VisualSweep</dd>
              <dt>Application data</dt><dd className="font-mono text-foreground">%APPDATA%\com.visualsweep.app</dd>
              <dt>Quarantine</dt><dd className="font-mono text-foreground">%USERPROFILE%\Pictures\VisualSweep Quarantine</dd>
            </dl>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
