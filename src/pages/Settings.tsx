import { useEffect, useState } from "react";
import { Database, Palette, ScanSearch, Settings2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { SliderField, SwitchField, TextField } from "@/components/ui/controls";
import { PageHeader, SegmentedControl } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";
import { defaultSettings } from "@/lib/mockData";
import { machineThreadCap } from "@/lib/threads";
import { themePreferences, type ThemePreference } from "@/lib/theme";
import { engine } from "@/services/tauri";
import { useApp } from "@/state/AppContext";

const themes = themePreferences.map((value) => ({ value, label: value })) as readonly { value: ThemePreference; label: string }[];

export function SettingsPage() {
  const { state, updateSettings } = useApp();
  const settings = state.settings;
  const [threadCap, setThreadCap] = useState(() => machineThreadCap(navigator.hardwareConcurrency));

  useEffect(() => {
    // The estimate above keeps the slider usable in the browser demo; inside the
    // desktop app the engine reports the cap it actually enforces.
    let active = true;
    void engine.cpuThreads().then((cap) => {
      if (active && cap) setThreadCap(cap);
    });
    return () => { active = false; };
  }, []);

  return (
    <section>
      <PageHeader
        title="Settings"
        description="Preferences for scanning, storage and appearance."
        actions={<Button variant="outline" onClick={() => updateSettings(defaultSettings)}>Reset defaults</Button>}
      />
      <div className="grid grid-cols-2 gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><ScanSearch className="h-3.5 w-3.5 text-accent" />Detection</CardTitle>
            <CardDescription>How VisualSweep compares images.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <SliderField label="Similarity threshold" value={settings.threshold} min={50} max={100} step={5} onChange={(threshold) => updateSettings({ threshold })} />
            <p className="text-[11px] text-muted-foreground">Scores are rounded to the nearest 5 percent.</p>
            <SliderField label="Maximum processing threads" value={Math.min(settings.threads, threadCap)} min={1} max={threadCap} step={1} suffix=" threads" onChange={(threads) => updateSettings({ threads })} />
            <p className="text-[11px] text-muted-foreground">Scans use at most {threadCap} threads on this computer.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Database className="h-3.5 w-3.5 text-accent" />Thumbnail cache</CardTitle>
            <CardDescription>Keep previews ready for faster browsing.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <SwitchField
              label="Cache thumbnails"
              description="Store previews in the application data folder."
              checked={settings.cacheThumbnails}
              onChange={(cacheThumbnails) => updateSettings({ cacheThumbnails })}
            />
            {settings.cacheThumbnails ? (
              <SliderField
                label="Cache size limit"
                value={settings.cacheLimitMb}
                min={100}
                max={2000}
                step={100}
                suffix=" MB"
                onChange={(cacheLimitMb) => updateSettings({ cacheLimitMb })}
              />
            ) : null}
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Settings2 className="h-3.5 w-3.5 text-accent" />Storage</CardTitle>
            <CardDescription>Where moved files are held.</CardDescription>
          </CardHeader>
          <CardContent>
            <TextField
              label="Quarantine location"
              value={settings.quarantinePath}
              onChange={(quarantinePath) => updateSettings({ quarantinePath })}
            />
            <p className="mt-3 text-[11px] text-muted-foreground">Files are moved here, never deleted.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Palette className="h-3.5 w-3.5 text-accent" />Appearance</CardTitle>
            <CardDescription>Choose how VisualSweep looks.</CardDescription>
          </CardHeader>
          <CardContent>
            <p className="mb-2 text-sm">Theme preference</p>
            <SegmentedControl label="Theme preference" options={themes} value={settings.theme} onChange={(theme) => updateSettings({ theme })} />
            <p className="mt-3 text-[11px] text-muted-foreground">Dark is tuned for desktop use.</p>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
