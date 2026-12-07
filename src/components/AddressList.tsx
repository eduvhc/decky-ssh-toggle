import { PanelSectionRow } from "@decky/ui";
import { memo } from "react";
import type { Address } from "../backend";
import { sameAddresses } from "../server";

type Props = { addresses: Address[] };

function AddressList({ addresses }: Props) {
  return (
    <>
      {addresses.map((a) => (
        <PanelSectionRow key={`${a.interface}-${a.address}`}>
          <div>
            {a.address} <span style={{ opacity: 0.6 }}>({a.interface})</span>
          </div>
        </PanelSectionRow>
      ))}
    </>
  );
}

export default memo(AddressList, (prev, next) => sameAddresses(prev.addresses, next.addresses));
