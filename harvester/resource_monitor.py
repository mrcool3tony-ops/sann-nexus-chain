import os
import platform
import shutil
import time
from typing import Any, Dict


class IdleResourceHarvester:
    def __init__(self, target_path: str = "."):
        self.target_path = target_path
        self.cpu_cores = os.cpu_count() or 1
        self.arch = platform.machine()

    def sample_telemetry(self) -> Dict[str, Any]:
        total, used, free = shutil.disk_usage(self.target_path)
        free_gb = round(free / (1024 ** 3), 2)
        total_gb = round(total / (1024 ** 3), 2)
        utilization_pct = round((used / total) * 100, 2) if total > 0 else 0.0

        return {
            "timestamp": time.time(),
            "cpu_cores": self.cpu_cores,
            "arch": self.arch,
            "storage_free_gb": free_gb,
            "storage_total_gb": total_gb,
            "storage_used_pct": utilization_pct,
            "harvest_status": "OPTIMAL" if free_gb > 5.0 else "CONSTRAINED",
        }


if __name__ == "__main__":
    harvester = IdleResourceHarvester()
    print(harvester.sample_telemetry())
