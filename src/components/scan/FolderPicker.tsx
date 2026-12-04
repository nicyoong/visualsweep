import { useState } from "react";
import { ChevronDown, FolderOpen } from "lucide-react";
import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/controls";

export const mockFolders = [
  "C:/Users/Admin/Pictures",
  "C:/Users/Admin/Downloads",
  "C:/Users/Admin/Desktop",
  "D:/Backup/Photos",
];

export function FolderPicker({
  value,
  onChange,
  onBrowse,
}: {
  value: string;
  onChange: (folder: string) => void;
  onBrowse?: () => void;
}) {
  const [open, setOpen] = useState(false);
  return (
    <div className="relative">
      <div className="flex gap-2">
        <div className="flex-1">
          <TextField label="Folder" value={value || "No folder selected"} readOnly />
        </div>
        <Button
          variant="secondary"
          className="mt-6"
          aria-expanded={open}
          onClick={() => {
            if (onBrowse) onBrowse();
            else setOpen(!open);
          }}
        >
          <FolderOpen className="h-3.5 w-3.5" />
          Browse
          <ChevronDown className="h-3 w-3" />
        </Button>
      </div>
      {open && !onBrowse ? (
        <div role="listbox" aria-label="Recent folders" className="absolute z-10 mt-2 w-full rounded-lg border border-border bg-surface-raised p-1 shadow-xl">
          {mockFolders.map((folder) => (
            <button
              key={folder}
              type="button"
              role="option"
              aria-selected={folder === value}
              onClick={() => {
                onChange(folder);
                setOpen(false);
              }}
              className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-left text-xs hover:bg-surface"
            >
              <FolderOpen className="h-3.5 w-3.5 text-muted-foreground" />
              {folder}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}
