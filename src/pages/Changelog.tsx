import { GitBranch } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

const releases = [
  {
    version: "1.0.0",
    date: "2026-12-12",
    note: "First commercial release.",
    items: [
      "Windows 10 / 11 x64 NSIS installer.",
      "One-time purchase license activation via the Keygen licensing service.",
      "Offline license revalidation with a 30-day grace period.",
      "Local SQLite scan cache with SHA-256 exact and 64-bit perceptual hash detection.",
      "Visual similarity grouping with a configurable threshold.",
      "Quarantine: moves chosen duplicates into a Pictures folder and records the original path for restore.",
      "Restore a single file, or restore all, from the Quarantine page.",
      "Managed thumbnail cache with a configurable size limit.",
      "Settings: thread count, thumbnail cache, quarantine location, theme.",
      "About, Version, License, Privacy, EULA, Installation, Guide and Troubleshooting pages.",
    ],
  },
];

export function ChangelogPage() {
  return (
    <section>
      <PageHeader
        title="Changelog"
        description="Every change in each release of VisualSweep."
      />
      <div className="space-y-5">
        {releases.map((release) => (
          <Card key={release.version}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <GitBranch className="h-3.5 w-3.5 text-accent" />
                {release.version}
              </CardTitle>
              <CardDescription>{release.date} - {release.note}</CardDescription>
            </CardHeader>
            <CardContent>
              <ul className="list-disc space-y-1.5 pl-5 text-xs leading-relaxed text-muted-foreground">
                {release.items.map((line) => <li key={line}>{line}</li>)}
              </ul>
            </CardContent>
          </Card>
        ))}
      </div>
    </section>
  );
}
