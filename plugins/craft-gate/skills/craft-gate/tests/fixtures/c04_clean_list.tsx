export function Items({ items, onDelete }: any) {
  return <ul>{items.map((it: any) => <li key={it.id}><button type="button" onClick={() => onDelete(it.id)}>{it.name}</button></li>)}</ul>;
}
