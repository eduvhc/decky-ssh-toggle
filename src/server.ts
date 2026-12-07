import type { Address, Server } from "./backend";

export function sameAddresses(a: Address[], b: Address[]): boolean {
  return (
    a.length === b.length &&
    a.every((x, i) => x.interface === b[i].interface && x.address === b[i].address)
  );
}

export function sameServer(a: Server | null, b: Server): boolean {
  return (
    a !== null &&
    a.available === b.available &&
    a.active === b.active &&
    a.enabled === b.enabled &&
    sameAddresses(a.addresses, b.addresses)
  );
}

export function describeServer(server: Server | null, error: string | null, pending: boolean): string {
  if (error) return error;
  if (!server) return "Reading status…";
  if (!server.available) return "No SSH server found on this system";
  if (pending) return server.active ? "Starting…" : "Stopping…";
  if (!server.active) return "Off";
  return server.addresses.length ? "On" : "On · no network";
}

export function errorMessage(err: unknown): string {
  return `Backend error: ${err instanceof Error ? err.message : String(err)}`;
}
