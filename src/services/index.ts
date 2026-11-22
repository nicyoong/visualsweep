import type { DuplicateGroup } from "@/types";

export interface ScanService {
  listGroups(): Promise<DuplicateGroup[]>;
}

export const placeholderScanService: ScanService = {
  async listGroups() {
    return [];
  },
};
