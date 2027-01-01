export function Form({ setLoading }: any) {
  const submit = () => { setLoading(true); setTimeout(() => setLoading(false), 1500); };
  return <button type="button" onClick={submit}>Send</button>;
}
