import json
import threading
import time
import uuid
from core.ledger import NexusLedger
from mesh.discovery import MeshNodeDiscovery
from harvester.resource_monitor import IdleResourceHarvester


class SannNexusNode:
    def __init__(self, node_id: str = None, port: int = 49152, state_file: str = "ledger_state.json"):
        self.node_id = node_id or f"ANT-NODE-{uuid.uuid4().hex[:8].upper()}"
        self.ledger = NexusLedger()
        self.mesh = MeshNodeDiscovery(node_id=self.node_id, port=port)
        self.harvester = IdleResourceHarvester()
        self.state_file = state_file

    def save_ledger(self) -> None:
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.ledger.chain], f, indent=2)

    def run_cycles(self, cycles: int = 3, interval: float = 1.5) -> None:
        print(f"=== SANN NEXUS NODE ONLINE :: {self.node_id} ===")
        print(f"Registry : {self.ledger.registry_code}")
        print(f"Genesis  : {self.ledger.latest_block.hash[:24]}...\n")

        listener = threading.Thread(target=self.mesh.listen_beacons, args=(cycles * interval + 2.0,))
        listener.start()
        time.sleep(0.3)

        for step in range(1, cycles + 1):
            telemetry = self.harvester.sample_telemetry()
            block = self.ledger.append_state(
                sector="EARTH-SOL-ANT-SAG",
                payload={
                    "node_id": self.node_id,
                    "step": step,
                    "telemetry": telemetry,
                    "peers_known": len(self.mesh.peers),
                },
            )
            self.mesh.broadcast_beacon(latest_hash=block.hash, block_height=block.index)
            self.save_ledger()
            print(
                f"[STEP {step:02d}] Block #{block.index} | Free Storage: {telemetry['storage_free_gb']} GB | "
                f"Hash: {block.hash[:16]}... | Valid: {self.ledger.is_valid()}"
            )
            time.sleep(interval)

        listener.join()
        print(f"\n[SAVED] Ledger snapshot written to {self.state_file} ({len(self.ledger.chain)} blocks).")


if __name__ == "__main__":
    node = SannNexusNode()
    node.run_cycles(cycles=3, interval=1.5)
