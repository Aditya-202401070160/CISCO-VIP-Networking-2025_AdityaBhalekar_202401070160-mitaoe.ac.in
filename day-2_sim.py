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
    def __init__(self, name, config, shared_state, link_map):
        super().__init__()
        self.name = name
        self.config = config
        self.shared_state = shared_state
        self.link_map = link_map

    def run(self):
        print(f"[{self.name}] Booting up...")

        # ARP simulation
        for gw in self.config.get("gateways", []):
            if self.is_gateway_reachable(gw):
                print(f"[{self.name}] ARP request for gateway {gw}")
                self.shared_state["arp"].append((self.name, gw))
            else:
                print(f"[{self.name}] ❌ Gateway unreachable: {gw}")
                self.shared_state["unreachable"].append((self.name, gw))

        # OSPF simulation
        if "ospf" in self.config.get("protocols", []):
            print(f"[{self.name}] OSPF discovery started")
            self.shared_state["ospf"].append(self.name)

        time.sleep(0.5)
        print(f"[{self.name}] Initialization complete.")

    def is_gateway_reachable(self, gw_ip):
    # Direct neighbors
        neighbors = self.link_map.get(self.name, [])
        for neighbor in neighbors:
            neighbor_cfg = self.shared_state["configs"].get(neighbor, {})
            for ip, _ in neighbor_cfg.get("ips", []):
                if ip == gw_ip:
                    return True
            # Check second-hop neighbors
            second_neighbors = self.link_map.get(neighbor, [])
            for second in second_neighbors:
                second_cfg = self.shared_state["configs"].get(second, {})
                for ip, _ in second_cfg.get("ips", []):
                    if ip == gw_ip:
                        return True
        return False


# Inject link failure
def inject_link_failure(link_map, failed_link):
    print(f"\n⚠️ Injecting link failure: {failed_link}")
    a, b = failed_link

    # Remove bidirectional link
    if a in link_map:
        link_map[a] = [n for n in link_map[a] if n != b]
    if b in link_map:
        link_map[b] = [n for n in link_map[b] if n != a]

# Launch simulation
def launch_day2_simulation(configs, link_map):
    shared_state = {
        "arp": [],
        "ospf": [],
        "unreachable": [],
        "configs": configs
    }

    # Inject fault before simulation
    inject_link_failure(link_map, ("R2", "R3"))

    threads = []
    for name, cfg in configs.items():
        t = DeviceThread(name, cfg, shared_state, link_map)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print("\n📊 Simulation Summary:")
    print("ARP Requests:")
    for sender, target in shared_state["arp"]:
        print(f"  {sender} → {target}")

    print("\n❌ Unreachable Gateways:")
    for sender, target in shared_state["unreachable"]:
        print(f"  {sender} → {target} (FAILED)")

    print("\nOSPF Participants:")
    for router in shared_state["ospf"]:
        print(f"  {router}")

# Main entry
if __name__ == "__main__":
    configs = load_all_configs()

    # Define link map (topology)
    link_map = {
        "R1": ["R2", "R3"],
        "R2": ["R1", "R3"],
        "R3": ["R1", "R2"],
        "S1": ["R1"],
        "S2": ["R3"],
        "PC0": ["S1"],
        "PC1": ["S1"],
        "Laptop0": ["S2"],
        "Server0": ["S2"]
    }

    print("🔁 Starting Day-2 Simulation...\n")
    launch_day2_simulation(configs, link_map)
