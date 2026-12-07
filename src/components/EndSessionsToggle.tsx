import { PanelSectionRow, ToggleField } from "@decky/ui";
import { memo, useCallback, useEffect, useState } from "react";
import { setEndSessions } from "../backend";

type Props = { initial: boolean; disabled: boolean };

function EndSessionsToggle({ initial, disabled }: Props) {
  const [value, setValue] = useState(initial);

  useEffect(() => setValue(initial), [initial]);

  const toggle = useCallback(async (next: boolean) => {
    setValue(next);
    try {
      setValue(await setEndSessions(next));
    } catch {
      setValue(!next);
    }
  }, []);

  return (
    <PanelSectionRow>
      <ToggleField
        label="End open sessions"
        description="When switching off, also disconnect anyone already logged in"
        checked={value}
        disabled={disabled}
        onChange={toggle}
      />
    </PanelSectionRow>
  );
}

export default memo(EndSessionsToggle);
