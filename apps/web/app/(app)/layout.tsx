import type { ReactNode } from "react";

import { Shell } from "../../components/Shell";

/** Layout for every authenticated screen: the DESIGN.md §6 app shell. */
export default function AppGroupLayout({ children }: { children: ReactNode }) {
  return <Shell>{children}</Shell>;
}
