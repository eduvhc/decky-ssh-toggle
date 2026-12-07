import { PanelSection, PanelSectionRow, staticClasses } from "@decky/ui";
import { definePlugin } from "@decky/api";
import { useCallback, useEffect, useState } from "react";
import { FaTerminal } from "react-icons/fa";
import { type Server, type ToggleResult, getStatus } from "./backend";
import { errorMessage, sameServer } from "./server";
import AddressList from "./components/AddressList";
import EndSessionsToggle from "./components/EndSessionsToggle";
import SshServerToggle from "./components/SshServerToggle";

function Content() {
  const [server, setServer] = useState<Server | null>(null);
  const [endSessions, setEndSessions] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getStatus().then(
      ({ end_sessions, error, ...next }) => {
        setServer(next);
        setEndSessions(end_sessions);
        setError(error);
      },
      (err) => setError(errorMessage(err)),
    );
  }, []);

  const onResult = useCallback((result: ToggleResult | null, nextError: string | null) => {
    setError(nextError);
    if (!result) return;
    const { error: _ignored, ...next } = result;
    setServer((prev) => (sameServer(prev, next) ? prev : next));
  }, []);

  return (
    <PanelSection>
      <SshServerToggle server={server} error={error} onResult={onResult} />
      {server?.active && <AddressList addresses={server.addresses} />}
      <EndSessionsToggle initial={endSessions} disabled={!server?.available} />
      {server?.enabled && (
        <PanelSectionRow>
          <div style={{ opacity: 0.6 }}>Also starts at boot</div>
        </PanelSectionRow>
      )}
    </PanelSection>
  );
}

export default definePlugin(() => ({
  name: "SSH Toggle",
  titleView: <div className={staticClasses.Title}>SSH Toggle</div>,
  content: <Content />,
  icon: <FaTerminal />,
}));
