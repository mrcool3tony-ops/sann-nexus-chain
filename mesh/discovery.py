import json
import socket
import threading
import time
from typing import Dict


class MeshNodeDiscovery:
    def __init__(self, node_id: str, port: int = 49152):
        self.node_id = node_id
        self.port = port
        self.peers: Dict[str, dict] = {}
        self.running = False

    def broadcast_beacon(self, latest_hash: str, block_height: int) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        beacon = json.dumps({
            "registry": "EARTH-SOL-ANT-SAG-0002",
            "node_id": self.node_id,
            "height": block_height,
            "latest_hash": latest_hash,
            "ts": time.time(),
        }).encode("utf-8")
        sock.sendto(beacon, ("255.255.255.255", self.port))
        sock.close()

    def listen_beacons(self, duration_sec: float = 5.0) -> None:
        self.running = True
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(1.0)
        sock.bind(("", self.port))

        end_time = time.time() + duration_sec
        print(f"[MESH] Listening for peer beacons on UDP :{self.port}...")
        while self.running and time.time() < end_time:
            try:
                data, addr = sock.recvfrom(4096)
                msg = json.loads(data.decode("utf-8"))
                if msg.get("registry") == "EARTH-SOL-ANT-SAG-0002":
                    peer_id = msg["node_id"]
                    self.peers[peer_id] = {"ip": addr[0], "height": msg["height"], "hash": msg["latest_hash"][:16]}
                    print(f"[MESH PEER] {peer_id} @ {addr[0]} | Height: #{msg['height']} | Hash: {msg['latest_hash'][:16]}...")
            except socket.timeout:
                continue
        sock.close()


if __name__ == "__main__":
    mesh = MeshNodeDiscovery(node_id="ANT-NODE-MESH-01")
    listener = threading.Thread(target=mesh.listen_beacons, args=(3.0,))
    listener.start()
    time.sleep(0.5)
    mesh.broadcast_beacon(latest_hash="38c29d534c2b742a1b2c3d4e", block_height=5)
    listener.join()
    print(f"[MESH SUMMARY] Discovered {len(mesh.peers)} active node(s).")
