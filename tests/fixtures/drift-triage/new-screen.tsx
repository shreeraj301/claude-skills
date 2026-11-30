// The "AI-built" screen under review. Each line is one known kind of drift.
export function StatusPill({ t }: { t: string }) {
  return <span style={{ background: "#2564eb", padding: "17px" }}>{t}</span>;
}
export const Divider = () => <hr style={{ borderTop: "1px solid #1f2938" }} />;
export const Halo = () => <div style={{ boxShadow: "0 0 24px rgba(37,99,235,.5)" }} />;
export const Chip = () => <span className="bg-blue-600 p-[17px] text-gray-600">x</span>;
export const Fine = () => <span style={{ color: "var(--color-ink)" }}>ok</span>;
export const Skipped = () => <span style={{ color: "#ff0000" }}>x</span>; // drift-triage-ignore
export const OldIgnore = () => <span style={{ color: "#00ff00" }}>x</span>; // drift-guard-ignore (pre-rename spelling)
