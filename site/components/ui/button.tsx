// A link styled as a button. Two variants: "magic" is the primary (ink)
// action, "gold" the secondary (outlined); the names are kept from the
// first build so call sites didn't change. No class-merging library: one
// component with two variants doesn't need one (A60).
import Link from "next/link";

type Props = { href: string; variant?: "magic" | "gold"; children: React.ReactNode };

export function Button({ href, variant = "gold", children }: Props) {
  const className = `btn ${variant === "magic" ? "btn-primary" : "btn-ghost"}`;
  return href.startsWith("http") ? (
    <a href={href} className={className}>{children}</a>
  ) : (
    <Link href={href} className={className}>{children}</Link>
  );
}
