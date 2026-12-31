import { FileText } from "lucide-react";
import { PageHeader } from "@/components/ui/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/surface";

export function EulaPage() {
  return (
    <section>
      <PageHeader
        title="End User License Agreement"
        description="The terms that apply to your copy of VisualSweep."
      />
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-3.5 w-3.5 text-accent" />
            VisualSweep EULA
          </CardTitle>
          <CardDescription>Version 1.0, first release, December 2026.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4 text-sm leading-relaxed text-muted-foreground">
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">1. License grant</h3>
              <p>
                Subject to the terms of this EULA, the vendor grants you a personal, non-exclusive,
                non-transferable, non-sublicensable license to install and use VisualSweep on one
                computer at a time, for as long as you own the copy you purchased. You may move the
                license between computers provided only one installation is active at any time. You
                must deactivate the license on a computer before you activate it on another.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">2. License activation</h3>
              <p>
                VisualSweep requires a one-time purchase. Each purchase comes with a license key. To
                use VisualSweep you must enter a valid license key issued by the vendor for your
                purchase. The license key binds to the machine on which you activate it. VisualSweep
                revalidates the license against the Keygen licensing service on first activation and
                on app startup. If you are offline, the previously validated license keeps working
                for 30 days.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">3. Restrictions</h3>
              <p>You may not, and you agree that you will not:</p>
              <ul className="list-disc space-y-1 pl-5">
                <li>copy, reverse engineer, decompile or disassemble VisualSweep except to the extent permitted by applicable law;</li>
                <li>remove, alter or obscure any copyright, trademark or other proprietary notices;</li>
                <li>circumvent, defeat or reverse the license validation mechanism;</li>
                <li>share, distribute, rent, lease or sublicense VisualSweep;</li>
                <li>use VisualSweep for any unlawful purpose.</li>
              </ul>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">4. Ownership</h3>
              <p>
                VisualSweep is and remains the exclusive property of the vendor. You do not acquire
                any right, title or interest in VisualSweep other than the limited license granted
                here. Your photographs, files and other data are and remain your property;
                VisualSweep never takes ownership of them, and VisualSweep never deletes them.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">5. No warranty</h3>
              <p>
                VisualSweep is provided "as is" without warranty of any kind, whether express,
                implied or statutory. The vendor does not warrant that VisualSweep will meet your
                requirements, that it will be uninterrupted, error-free or secure.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">6. Limitation of liability</h3>
              <p>
                To the maximum extent permitted by law, the vendor's total liability for any and all
                claims arising out of or related to VisualSweep is limited to the amount you paid
                for the copy you are using. The vendor is not liable for indirect, incidental,
                special, consequential or punitive damages, even if advised of the possibility.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">7. Termination</h3>
              <p>
                This EULA terminates automatically if you breach it, or if you stop using
                VisualSweep. On termination you must stop using VisualSweep and delete all copies
                you hold.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">8. Updates and upgrades</h3>
              <p>
                The vendor may release updated versions of VisualSweep. You may download and install
                updated versions subject to this EULA. The vendor is not obliged to release updates.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">9. Governing law</h3>
              <p>
                This EULA is governed by the laws of the vendor's jurisdiction. The exclusive
                jurisdiction for any dispute is the courts of that jurisdiction.
              </p>
            </section>
            <section>
              <h3 className="mb-1 text-base font-semibold text-foreground">10. Entire agreement</h3>
              <p>
                This EULA, together with any purchase receipt you hold, is the entire agreement
                between you and the vendor about VisualSweep.
              </p>
            </section>
          </div>
        </CardContent>
      </Card>
    </section>
  );
}
