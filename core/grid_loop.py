import time
import uuid
from core.ledger import NexusLedger


class AutonomousGridLoop:
    def __init__(self, node_id: str = None, interval_sec: float = 2.0):
        self.node_id = node_id or f"ANT-NODE-{uuid.uuid4().hex[:8].upper()}"
        self.interval_sec = interval_sec
        self.ledger = NexusLedger()
        self.cycle_count = 0

    def execute_cycle(self) -> None:
        self.cycle_count += 1
        state_payload = {
            "node_id": self.node_id,
            "cycle": self.cycle_count,
            "grid_integrity": self.ledger.is_valid(),
            "mesh_status": "READY_FOR_PEER_SYNC",
        }
        block = self.ledger.append_state(
            sector="EARTH-SOL-ANT-SAG",
            payload=state_payload,
        )
        print(
            f"[CYCLE {self.cycle_count:04d}] Block #{block.index} | "
            f"Hash: {block.hash[:16]}... | Valid: {state_payload['grid_integrity']}"
        )

    def run(self, max_cycles: int = 5) -> None:
        print(f"=== SANN NEXUS CHAIN :: {self.ledger.registry_code} ===")
        print(f"Genesis Hash: {self.ledger.latest_block.hash}")
        print(f"Active Node : {self.node_id}\n")

        try:
            while max_cycles == 0 or self.cycle_count < max_cycles:
                self.execute_cycle()
                time.sleep(self.interval_sec)
        except KeyboardInterrupt:
            print("\n[SYSTEM] Autonomous Grid Loop paused safely.")


if __name__ == "__main__":
    grid = AutonomousGridLoop(interval_sec=1.5)
    grid.run(max_cycles=5)
