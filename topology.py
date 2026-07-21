import re
import os
from collections import defaultdict
from ipaddress import ip_network
import networkx as nx
import matplotlib.pyplot as plt

# 🔍 Step 1: Parse Config Files
def parse_config_files(folder_path="Conf"):
    all_configs = {}
    ip_pattern = re.compile(r"(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)")
    vlan_pattern = re.compile(r"Vlan(\d+)")
    gateway_pattern = re.compile(r"ip default-gateway (\d+\.\d+\.\d+\.\d+)")
    protocol_pattern = re.compile(r"router (ospf|bgp)", re.IGNORECASE)
    hostname_pattern = re.compile(r"hostname (\S+)")

    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            with open(os.path.join(folder_path, filename), "r") as file:
                text = file.read()
                parsed = defaultdict(list)
                parsed['ips'] = ip_pattern.findall(text)
                parsed['vlans'] = vlan_pattern.findall(text)
                parsed['gateways'] = gateway_pattern.findall(text)
                parsed['protocols'] = protocol_pattern.findall(text)
                hostname = hostname_pattern.search(text)
                parsed['hostname'] = hostname.group(1) if hostname else filename.replace(".txt", "")
                all_configs[parsed['hostname']] = dict(parsed)
    return all_configs

# 🧮 Step 2: Group Devices by Subnet
def group_by_subnet(configs):
    subnet_map = {}
    for device, data in configs.items():
        for ip, mask in data.get('ips', []):
            try:
                net = ip_network(f"{ip}/{mask}", strict=False)
                subnet_map.setdefault(str(net), []).append(device)
            except ValueError:
                continue
    return subnet_map

# 🔗 Step 3: Infer Links from Shared Subnets
def infer_links(subnet_map):
    links = []
    for subnet, devices in subnet_map.items():
        if len(devices) > 1:
            for i in range(len(devices)):
                for j in range(i + 1, len(devices)):
                    links.append((devices[i], devices[j], subnet))
    return links

# 🧱 Step 4: Build Network Graph
def build_graph(links):
    G = nx.Graph()
    for dev1, dev2, subnet in links:
        G.add_edge(dev1, dev2, label=subnet)
    return G

# 🎨 Step 5: Draw Topology Graph
def draw_graph(G):
    pos = nx.spring_layout(G, seed=42)
    labels = nx.get_edge_attributes(G, 'label')
    nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=1600, font_size=10, font_weight='bold')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_color='darkgreen')
    plt.title("Inferred Network Topology")
    plt.show()

# 🚀 Main Execution
if __name__ == "__main__":
    configs = parse_config_files("Conf")
    print(f"✅ Parsed {len(configs)} devices")

    subnet_map = group_by_subnet(configs)
    print(f"✅ Found {len(subnet_map)} subnets")

    links = infer_links(subnet_map)
    print(f"✅ Inferred {len(links)} links")

    graph = build_graph(links)
    draw_graph(graph)
