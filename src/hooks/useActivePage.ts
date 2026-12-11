import { useEffect, useState } from "react";
import { helpItems, navItems } from "@/components/layout/Sidebar";

const labels = [...navItems.map((item) => item.label), ...helpItems.map((item) => item.label)];

export function useActivePage(): string {
  const [active, setActive] = useState("Dashboard");

  useEffect(() => {
    const sync = () => {
      const hash = window.location.hash.replace("#", "").toLowerCase();
      const match = labels.find((label) => label.toLowerCase() === hash);
      setActive(match ?? "Dashboard");
    };
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);

  return active;
}
