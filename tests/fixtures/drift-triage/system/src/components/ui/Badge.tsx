export function Badge({ children }: { children: React.ReactNode }) {
  return <span className="rounded-[var(--radius-md)] px-2">{children}</span>;
}
