import os
import threading
import time
import re
from collections import defaultdict

CONFIG_DIR = "Conf"

# Parse raw CLI-style config
def parse_config(file_path):
    with open(file_path) as f:
        lines = [line.strip() for line in f if line.strip()]

    parsed = {
        "ips": [],
        "gateways": [],
        "protocols": [],
        "raw": "\n".join(lines)
    }

    for line in lines:
        if line.startswith("ip address"):
            parts = line.split()
            if len(parts) >= 4:
                parsed["ips"].append((parts[2], parts[3]))
        elif line.startswith("ip default-gateway"):
            parts = line.split()
            if len(parts) >= 2:
                parsed["gateways"].append(parts[-1])
        elif line.startswith("router ospf"):
            parsed["protocols"].append("ospf")
        elif line.startswith("router bgp"):
            parsed["protocols"].append("bgp")

    return parsed

# Load all configs
def load_all_configs():
    configs = {}
    for fname in os.listdir(CONFIG_DIR):
        if fname.endswith(".txt"):
            path = os.path.join(CONFIG_DIR, fname)
            configs[fname[:-4]] = parse_config(path)
    return configs

# Device thread for simulation
class DeviceThread(threading.Thread):
    def __init__(self, name, config, shared_state):
        super().__init__()
        self.name = name
        self.config = config
        self.shared_state = shared_state

    def run(self):
        print(f"[{self.name}] Booting up...")

        # ARP simulation
        for gw in self.config.get("gateways", []):
            print(f"[{self.name}] ARP request for gateway {gw}")
            self.shared_state["arp"].append((self.name, gw))

        # OSPF simulation
        if "ospf" in self.config.get("protocols", []):
            print(f"[{self.name}] OSPF discovery started")
            self.shared_state["ospf"].append(self.name)

        time.sleep(0.5)
        print(f"[{self.name}] Initialization complete.")

# Launch simulation
def launch_day1_simulation(configs):
    shared_state = {
        "arp": [],
        "ospf": []
    }

    threads = []
    for name, cfg in configs.items():
        t = DeviceThread(name, cfg, shared_state)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print("\n📊 Simulation Summary:")
    print("ARP Requests:")
    for sender, target in shared_state["arp"]:
        print(f"  {sender} → {target}")

    print("\nOSPF Participants:")
    for router in shared_state["ospf"]:
        print(f"  {router}")

# Main entry
if __name__ == "__main__":
    configs = load_all_configs()
    print("🔁 Starting Day-1 Simulation...\n")
    launch_day1_simulation(configs)
