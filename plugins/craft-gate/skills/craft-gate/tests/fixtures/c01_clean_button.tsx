export function SaveBtn({ onSave }: { onSave: () => void }) {
  return <button type="button" onClick={onSave} className="px-4 py-2 transition-colors focus-visible:ring-2 outline-none">Save</button>;
}
