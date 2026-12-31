import { AlertCircle, Wifi } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

const faqs = [
  {
    q: "The scan finds nothing in a folder that obviously has duplicates.",
    a: "Exact mode requires byte-identical files. Use Visual similarity instead. If the duplicates are heavily cropped, rotated, or different aspect ratios, they may not match; the detection is advisory, not a guarantee. Lower the similarity threshold to find looser matches.",
  },
  {
    q: "The scan is very slow.",
    a: "On first scan, VisualSweep computes a perceptual hash for every image and caches it. The second scan over the same folder is much faster because most hashes are reused. Try increasing the thread count in Settings, up to the number of logical processors on your machine.",
  },
  {
    q: "The license activation fails when I am offline.",
    a: "If a previously activated license is cached on this machine, the app will keep working for 30 days without the network. After that, you must reconnect to revalidate. To activate on a new machine without a network, import the offline license file from your purchase receipt via the License page.",
  },
  {
    q: "The license shows 'Invalid' or 'Suspended'.",
    a: "The license key you entered was not accepted by Keygen. Common causes: a typo, the key was revoked by the vendor, or the product policy was suspended. Check the key character by character. If the key is correct, open a support ticket from the app.",
  },
  {
    q: "I moved the quarantine folder, but the app still shows the old location.",
    a: "Change the quarantine location in Settings. Existing files are not moved automatically; only new quarantine operations use the new location. The old location keeps its files.",
  },
  {
    q: "A restored file did not go back where it was.",
    a: "If the original path now holds a different file, VisualSweep will not overwrite it. The file stays in the quarantine folder so you can move it back manually. Check the original path before re-scanning.",
  },
  {
    q: "The thumbnails do not match the images in my folder.",
    a: "Thumbnails are cached by file path, size and modification time. If a file is replaced in place with different content, the cache entry may be stale. The next scan re-hashes every image and the thumbnails regenerate. If you see a wrong thumbnail, open the file in your photo app to verify the source.",
  },
  {
    q: "I want to uninstall VisualSweep but keep my photos.",
    a: "Run the VisualSweep uninstaller from the Start menu. Your photos are not in the application directory; they stay where they were. The quarantine folder in your Pictures directory is not removed by the uninstaller, so review it before you delete it.",
  },
];

export function TroubleshootPage() {
  return (
    <section>
      <PageHeader
        title="Troubleshooting"
        description="Answers to common problems. If none of these help, open a support ticket from the app."
      />
      <div className="space-y-4">
        {faqs.map((item) => (
          <Card key={item.q}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertCircle className="h-3.5 w-3.5 text-warning" />
                {item.q}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs leading-relaxed text-muted-foreground">{item.a}</CardContent>
          </Card>
        ))}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Wifi className="h-3.5 w-3.5 text-accent" />Network problems</CardTitle>
            <CardDescription>When license activation says it cannot reach the network.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs leading-relaxed text-muted-foreground">
            <p>
              VisualSweep needs the internet only to activate the license and to revalidate the
              cached license every so often. The detection engine and the quarantine never need
              the network.
            </p>
            <p>If you cannot connect, import the offline license file you got with your purchase.
              The file is a signed, optionally encrypted blob. VisualSweep will verify it against
              the embedded public key and let the app run.</p>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
