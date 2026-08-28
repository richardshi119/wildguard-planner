import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "WildGuard Planner",
  description: "Paper-faithful wildlife protection resource-allocation reconstruction.",
};

export default function Layout({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
