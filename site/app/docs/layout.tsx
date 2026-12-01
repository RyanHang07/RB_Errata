export default function DocsLayout({ children }: { children: React.ReactNode }) {
  return (
    <main>
      <div className="docs">{children}</div>
    </main>
  );
}
