/** Shared by the public forms and the reset handler. No address lookup. */
export function isWorkEmail(value: string): boolean {
  const address = value.trim();
  const [local, domain, extra] = address.split("@");
  if (
    !local ||
    !domain ||
    extra !== undefined ||
    address.length > 254 ||
    local.length > 64
  )
    return false;
  if (
    !/^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+$/i.test(local) ||
    local.startsWith(".") ||
    local.endsWith(".") ||
    local.includes("..")
  )
    return false;
  const labels = domain.split(".");
  return (
    labels.length >= 2 &&
    labels.every((label) =>
      /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(label),
    )
  );
}
