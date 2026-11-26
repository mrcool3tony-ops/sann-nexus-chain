# SANN Nexus Chain
**Registry Code:** `EARTH-SOL-ANT-SAG-0002`  
**Origin:** Antipolo City, Rizal, Philippines  
**Lead Architect:** Antonio Sagansay

## Overview
**SANN Nexus Chain** is a decentralized, zero-datacenter node architecture built under a Local-to-Global framework. Phase `0002` implements autonomous grid loops, UDP peer-to-peer mesh discovery, and real-time idle resource harvesting using pure Python standard libraries.

## Repository Structure
```text
sann-nexus-chain/
├── core/
│   ├── ledger.py            # SHA-256 NexusBlock & NexusLedger validation
│   └── grid_loop.py         # Autonomous grid cycle heartbeat runner
├── mesh/
│   └── discovery.py         # Zero-server UDP broadcast & peer listener
├── harvester/
│   └── resource_monitor.py  # Local CPU & storage telemetry harvester
├── scripts/
│   └── run_node.py          # Unified node runner & JSON state persistence
└── README.md
```

## Quickstart (Zero Third-Party Dependencies)
Requires **Python 3.10+** (standard library only):

```bash
# Run the full unified node (Ledger + UDP Mesh + Harvester)
python -m scripts.run_node

# Run individual modules
python -m core.grid_loop
python -m mesh.discovery
python -m harvester.resource_monitor
```
