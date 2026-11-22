export type PageName = "Dashboard" | "Scan" | "Results" | "Settings";

export type DuplicateGroup = {
  id: string;
  paths: string[];
  score: number;
};
