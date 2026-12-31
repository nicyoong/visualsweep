import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Key, Loader2, RotateCw, ShieldCheck, WifiOff } from "lucide-react";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";
import { TextField } from "@/components/ui/controls";
import { license } from "@/services/license";
import type { ActivateLicenseResult, LicenseStatusKind } from "@/types";

const statusMeta: Record<LicenseStatusKind, { label: string; tone: "success" | "warning" | "danger" | "neutral" }> = {
  active: { label: "Active", tone: "success" },
  unactivated: { label: "Unactivated", tone: "neutral" },
  "grace-expired": { label: "Offline grace expired", tone: "warning" },
  invalid: { label: "Invalid", tone: "danger" },
  offline: { label: "Offline", tone: "warning" },
};

export function LicensePage() {
  const [result, setResult] = useState<ActivateLicenseResult | null>(null);
  const [key, setKey] = useState("");
  const [status, setStatus] = useState<LicenseStatusKind | null>(null);
  const [loading, setLoading] = useState(false);
  const [lastValidatedAt, setLastValidatedAt] = useState<number | null>(null);

  useEffect(() => {
    void license.status().then((view) => {
      if (!view) return;
      setStatus(view.status);
      setLastValidatedAt(view.lastValidatedAt);
      // Prefill the masked key so the user can see which key is bound.
      setKey(view.key ?? "");
    });
  }, []);

  const activate = async () => {
    if (key.trim().length === 0) return;
    setLoading(true);
    try {
      const res = await license.activate(key.trim());
      if (res) {
        setResult(res);
        setStatus(res.status);
      }
    } finally {
      setLoading(false);
    }
  };

  const deactivate = async () => {
    const res = await license.deactivate();
    if (res) {
      setResult(res);
      setStatus("unactivated");
      setLastValidatedAt(null);
      setKey("");
    }
  };

  const active = status === "active";
  const meta = status ? statusMeta[status] : null;

  return (
    <section>
      <PageHeader
        title="License"
        description="Activate VisualSweep on this machine and manage the license state."
        actions={
          <Button variant="outline" size="sm" onClick={() => void license.status().then((view) => view && (setStatus(view.status), setLastValidatedAt(view.lastValidatedAt)))}>
            <RotateCw className="h-3.5 w-3.5" />Refresh
          </Button>
        }
      />
      <div className="grid grid-cols-[1fr_1fr] gap-5">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Key className="h-3.5 w-3.5 text-accent" />
              {active ? "License active" : "Activate VisualSweep"}
            </CardTitle>
            <CardDescription>
              Enter the key from your receipt. Activation is validated against the
              Keygen licensing API; no key is stored on Keygen's side beyond the
              machine fingerprint.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <TextField label="License key" value={key} onChange={setKey} placeholder="XXXXXX-XXXXXX-XXXXXX-XXXXXX-V3" />
            <p className="text-[11px] text-muted-foreground">
              The key is one-time. Each purchase includes one machine. You can move
              the license between machines by deactivating first.
            </p>
            <div className="flex gap-2">
              <Button onClick={() => void activate()} disabled={key.trim().length === 0 || loading}>
                {loading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <CheckCircle2 className="h-3.5 w-3.5" />}
                Activate
              </Button>
              {key ? (
                <Button variant="outline" onClick={() => void deactivate()} disabled={loading}>
                  Deactivate on this machine
                </Button>
              ) : null}
            </div>
            {result ? (
              <div
                role={result.ok ? "status" : "alert"}
                className={
                  "rounded-lg border px-4 py-3 text-xs " +
                  (result.ok ? "border-success/40 bg-success/10 text-emerald-200" : "border-danger/40 bg-danger/10 text-red-200")
                }
              >
                <p className="font-medium">{result.detail}</p>
                {result.error ? (
                  <p className="mt-1 text-muted-foreground">
                    Code: {result.error.code}{result.error.retryable ? " (retryable)" : " (permanent)"}
                  </p>
                ) : null}
              </div>
            ) : null}
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              {active ? <ShieldCheck className="h-3.5 w-3.5 text-success" /> : status === "offline" ? <WifiOff className="h-3.5 w-3.5 text-warning" /> : <AlertTriangle className="h-3.5 w-3.5 text-warning" />}
              License status
            </CardTitle>
            <CardDescription>The current machine's state, as the app sees it.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {meta ? (
              <div className="flex items-center gap-2">
                <span className={
                  "inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-medium " +
                  (meta.tone === "success" ? "border-success/30 bg-success/10 text-emerald-300"
                    : meta.tone === "danger" ? "border-danger/30 bg-danger/10 text-red-300"
                    : meta.tone === "warning" ? "border-warning/30 bg-warning/10 text-amber-300"
                    : "border-border bg-surface-raised text-muted-foreground")
                }>
                  {meta.label}
                </span>
              </div>
            ) : null}
            <dl className="grid grid-cols-[110px_1fr] gap-y-2 text-xs text-muted-foreground">
              <dt>Machine id</dt>
              <dd className="font-mono text-foreground">{lastValidatedAt ? "known" : "pending"}</dd>
              <dt>Last validated</dt>
              <dd className="font-mono text-foreground">
                {lastValidatedAt ? new Date(lastValidatedAt * 1000).toLocaleString() : "never"}
              </dd>
              <dt>Offline grace</dt>
              <dd className="font-mono text-foreground">30 days</dd>
            </dl>
            <div className="rounded-lg border border-border bg-surface p-3 text-[11px] leading-relaxed text-muted-foreground">
              VisualSweep is a one-time purchase. Once activated on a machine, the
              license stays valid on that machine. If the network is unreachable,
              previously validated machines keep working for 30 days before
              revalidation is required.
            </div>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
