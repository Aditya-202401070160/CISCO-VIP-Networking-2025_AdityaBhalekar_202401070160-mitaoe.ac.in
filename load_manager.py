import os

CONFIG_DIR = "Conf"

# Default bandwidths for router-to-router links (in Mbps)
LINK_CAPACITY = {
    ("R1", "R2"): 100,
    ("R2", "R3"): 50,
    ("R1", "R3"): 20
}

# Endpoint traffic demand (in Mbps)
TRAFFIC_DEMAND = {
    "PC0": {"peak": 10, "normal": 2},
    "PC1": {"peak": 30, "normal": 10},
    "Laptop0": {"peak": 15, "normal": 5},
    "Server0": {"peak": 40, "normal": 15}
}

def load_device_names():
    """Scan Conf/ directory for device configs."""
    devices = []
    for fname in os.listdir(CONFIG_DIR):
        if fname.endswith(".txt"):
            devices.append(fname[:-4])
    return devices

def evaluate_load():
    print("\n=== Load Evaluation Report ===")
    devices = load_device_names()

    for (src, dst), capacity in LINK_CAPACITY.items():
        # For simplicity: total peak demand across all endpoints
        total_demand = sum(TRAFFIC_DEMAND.get(dev, {}).get("peak", 0) for dev in devices)
        print(f"Link {src} <-> {dst}: Capacity {capacity} Mbps, Demand {total_demand} Mbps")
        if total_demand > capacity:
            print(f"  ⚠ Overloaded! Recommend alternate path or load balancing.")
        else:
            print(f"  ✅ Sufficient capacity.")

if __name__ == "__main__":
    evaluate_load()
