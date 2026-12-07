import { callable } from "@decky/api";

export type Address = { interface: string; address: string };

export type Server = {
  available: boolean;
  active: boolean;
  enabled: boolean;
  addresses: Address[];
};

export type Status = Server & { end_sessions: boolean; error: string | null };

export type ToggleResult = Server & { error: string | null };

export const getStatus = callable<[], Status>("status");
export const setSsh = callable<[on: boolean], ToggleResult>("set_ssh");
export const setEndSessions = callable<[value: boolean], boolean>("set_end_sessions");
