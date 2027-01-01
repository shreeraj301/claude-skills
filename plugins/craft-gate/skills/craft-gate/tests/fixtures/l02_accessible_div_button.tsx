export function CustomTile({ onOpen }: any) {
  return <div role="button" tabIndex={0} onClick={onOpen} onKeyDown={(e) => e.key === "Enter" && onOpen()}>Open</div>;
}
