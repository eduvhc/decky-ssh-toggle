import { PanelSectionRow, ToggleField } from "@decky/ui";
import { useCallback, useState } from "react";
import { type Server, type ToggleResult, setSsh } from "../backend";
import { describeServer, errorMessage } from "../server";

type Props = {
  server: Server | null;
  error: string | null;
  onResult: (result: ToggleResult | null, error: string | null) => void;
};

export default function SshServerToggle({ server, error, onResult }: Props) {
  const [pending, setPending] = useState(false);

  const toggle = useCallback(
    async (on: boolean) => {
      setPending(true);
      onResult(server && { ...server, active: on, error: null }, null);
      try {
        const result = await setSsh(on);
        onResult(result, result.error);
      } catch (err) {
        onResult(server && { ...server, error: null }, errorMessage(err));
      } finally {
        setPending(false);
      }
    },
    [server, onResult],
  );

  return (
    <PanelSectionRow>
      <ToggleField
        label="SSH server"
        description={describeServer(server, error, pending)}
        checked={server?.active ?? false}
        disabled={!server?.available || pending}
        onChange={toggle}
      />
    </PanelSectionRow>
  );
}
