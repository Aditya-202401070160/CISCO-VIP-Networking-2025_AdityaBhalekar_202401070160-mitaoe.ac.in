import os
import re
import ipaddress
from collections import defaultdict

CONFIG_DIR = "Conf"

# Step 1: Parse raw CLI-style config files
def parse_config(file_path):
    with open(file_path) as f:
        lines = [line.strip() for line in f if line.strip()]

    parsed = {
        "ips": [],
        "gateways": [],
        "protocols": [],
        "mtus": [],
        "raw": "\n".join(lines)
    }

    for line in lines:
        # IP addresses
        if line.startswith("ip address"):
            parts = line.split()
            if len(parts) >= 4:
                ip, mask = parts[2], parts[3]
                parsed["ips"].append((ip, mask))

        # Default gateway
        elif line.startswith("ip default-gateway"):
            parts = line.split()
            if len(parts) >= 2:
                parsed["gateways"].append(parts[-1])

        # Protocols
        elif line.startswith("router ospf"):
            parsed["protocols"].append("ospf")
        elif line.startswith("router bgp"):
            parsed["protocols"].append("bgp")

        # MTU
        elif "mtu" in line:
            parts = line.split()
            for i, part in enumerate(parts):
                if part == "mtu" and i + 1 < len(parts):
                    try:
                        parsed["mtus"].append(int(parts[i + 1]))
                    except ValueError:
                        pass

    return parsed

def load_all_configs():
    configs = {}
    for fname in os.listdir(CONFIG_DIR):
        if fname.endswith('.txt'):
            path = os.path.join(CONFIG_DIR, fname)
            configs[fname[:-4]] = parse_config(path)
    return configs

# Step 2: Detect duplicate IPs
def detect_duplicate_ips(configs):
    ip_map = defaultdict(list)
    for device, cfg in configs.items():
        for ip, _ in cfg.get('ips', []):
            ip_map[ip].append(device)
    print("Duplicate IPs:")
    for ip, devices in ip_map.items():
        if len(devices) > 1:
            print(f"  {ip} found in: {devices}")

# Step 3: Detect gateway mismatches
def detect_gateway_mismatches(configs):
    print("\nGateway Mismatches:")
    all_ips = {ip for cfg in configs.values() for ip, _ in cfg.get('ips', [])}
    for device, cfg in configs.items():
        for gw in cfg.get('gateways', []):
            if gw not in all_ips:
                print(f"  {device} has unreachable gateway: {gw}")

# Step 4: Detect missing switches
def detect_missing_switches(configs):
    print("\nMissing Switches:")
    for device, cfg in configs.items():
        if device.startswith("PC"):
            ip_entries = cfg.get('ips', [])
            if not ip_entries:
                print(f"  {device} has no IP defined")
                continue
            ip = ip_entries[0][0]
            subnet = ip.rsplit('.', 1)[0]
            expected_switch = f"S{subnet.split('.')[-1]}"
            if expected_switch not in configs:
                print(f"  {device} missing switch: {expected_switch}")

# Step 5: Detect subnet overlaps
def detect_subnet_overlaps(configs):
    print("\nSubnet Overlaps:")
    subnets = []
    for device, cfg in configs.items():
        for ip, mask in cfg.get('ips', []):
            try:
                net = ipaddress.IPv4Network(f"{ip}/{mask}", strict=False)
                subnets.append((device, net))
            except Exception:
                continue
    for i in range(len(subnets)):
        for j in range(i + 1, len(subnets)):
            dev1, net1 = subnets[i]
            dev2, net2 = subnets[j]
            if net1.overlaps(net2) and dev1 != dev2:
                print(f"  {dev1} and {dev2} have overlapping subnets: {net1} & {net2}")

# Step 6: Detect VLAN label issues
def extract_vlans_from_text(config_text):
    vlan_set = set()
    vlan_set.update(re.findall(r'\bvlan (\d+)', config_text))
    vlan_set.update(re.findall(r'interface Vlan(\d+)', config_text))
    vlan_set.update(re.findall(r'switchport access vlan (\d+)', config_text))
    trunk_matches = re.findall(r'switchport trunk allowed vlan ([\d,]+)', config_text)
    for match in trunk_matches:
        vlan_set.update(match.split(','))
    return sorted(vlan_set)

def detect_vlan_issues(configs):
    print("\nVLAN Label Issues:")
    for device, cfg in configs.items():
        if device.startswith("S") or device.startswith("Server"):
            raw_text = cfg.get('raw', '')
            vlans = extract_vlans_from_text(raw_text)
            if not vlans:
                print(f"  {device} missing VLAN configuration")

# Step 7: Detect MTU mismatches
def detect_mtu_mismatches(configs):
    print("\nMTU Mismatches:")
    mtu_map = defaultdict(list)
    for device, cfg in configs.items():
        for mtu in cfg.get('mtus', []):
            mtu_map[mtu].append(device)
    if len(mtu_map) > 1:
        for mtu, devices in mtu_map.items():
            print(f"  MTU {mtu} used by: {devices}")

# Step 8: Suggest protocol optimizations
def suggest_protocol_optimizations(configs):
    print("\nProtocol Optimization Suggestions:")
    for device, cfg in configs.items():
        if 'ospf' in cfg.get('protocols', []) and 'bgp' not in cfg.get('protocols', []):
            print(f"  {device} could consider BGP for inter-AS routing")

# Step 9: Suggest node aggregation
def suggest_node_aggregation(configs):
    print("\nNode Aggregation Opportunities:")
    for device in configs:
        if device.startswith("R") and len(configs[device].get('ips', [])) <= 2:
            print(f"  {device} may be a candidate for aggregation")

# Step 10: Run all validations
def run_all_validations():
    configs = load_all_configs()
    detect_duplicate_ips(configs)
    detect_gateway_mismatches(configs)
    detect_missing_switches(configs)
    detect_subnet_overlaps(configs)
    detect_vlan_issues(configs)
    detect_mtu_mismatches(configs)
    suggest_protocol_optimizations(configs)
    suggest_node_aggregation(configs)

if __name__ == "__main__":
    run_all_validations()
