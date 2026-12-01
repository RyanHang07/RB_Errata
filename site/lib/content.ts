// Explicit imports, one per page: the bundler sees every MDX file, and a
// page listed in lib/docs.ts without content fails the build (docs-page).
import type { ComponentType } from "react";

export const CONTENT: Record<string, () => Promise<{ default: ComponentType }>> = {
  "introduction": () => import("@/content/docs/introduction.mdx"),
  "installation": () => import("@/content/docs/installation.mdx"),
  "claude-desktop": () => import("@/content/docs/claude-desktop.mdx"),
  "local-app": () => import("@/content/docs/local-app.mdx"),
  "tools": () => import("@/content/docs/tools.mdx"),
  "how-it-works": () => import("@/content/docs/how-it-works.mdx"),
  "new-versions": () => import("@/content/docs/new-versions.mdx"),
  "changelog": () => import("@/content/docs/changelog.mdx"),
};
