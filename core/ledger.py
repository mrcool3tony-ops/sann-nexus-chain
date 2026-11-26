import hashlib
import json
import time
from typing import Any, Dict, List


class NexusBlock:
    def __init__(
        self,
        index: int,
        timestamp: float,
        sector: str,
        payload: Dict[str, Any],
        previous_hash: str,
    ):
        self.index = index
        self.timestamp = timestamp
        self.sector = sector
        self.payload = payload
        self.previous_hash = previous_hash
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        block_data = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "sector": self.sector,
                "payload": self.payload,
                "previous_hash": self.previous_hash,
            },
            sort_keys=True,
        )
        return hashlib.sha256(block_data.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "sector": self.sector,
            "payload": self.payload,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }


class NexusLedger:
    def __init__(self, registry_code: str = "EARTH-SOL-ANT-SAG-0002"):
        self.registry_code = registry_code
        self.chain: List[NexusBlock] = []
        self.create_genesis_block()

    def create_genesis_block(self) -> None:
        genesis = NexusBlock(
            index=0,
            timestamp=time.time(),
            sector="ANTIPOLO-NEXUS-01",
            payload={
                "registry": self.registry_code,
                "architect": "Antonio Sagansay",
                "framework": "Local-to-Global Phase 0002",
                "status": "GENESIS_ACTIVE",
            },
            previous_hash="0" * 64,
        )
        self.chain.append(genesis)

    @property
    def latest_block(self) -> NexusBlock:
        return self.chain[-1]

    def append_state(self, sector: str, payload: Dict[str, Any]) -> NexusBlock:
        new_block = NexusBlock(
            index=len(self.chain),
            timestamp=time.time(),
            sector=sector,
            payload=payload,
            previous_hash=self.latest_block.hash,
        )
        self.chain.append(new_block)
        return new_block

    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]
            if curr.hash != curr.compute_hash():
                return False
            if curr.previous_hash != prev.hash:
                return False
        return True
