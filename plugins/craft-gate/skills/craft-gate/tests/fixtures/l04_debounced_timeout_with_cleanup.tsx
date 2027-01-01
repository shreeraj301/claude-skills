export function Debounced({ setLoading }: any) {
  const id = setTimeout(() => setLoading(false), 200);
  clearTimeout(id);
  return <span>Ready</span>;
}
