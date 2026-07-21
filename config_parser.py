import re
import os
from collections import defaultdict

def parse_config_files(config_text):
    parsed_data = defaultdict(list)

    # Define regex patterns
    ip_pattern = re.compile(r"ip address (\d+\.\d+\.\d+\.\d+) (\d+\.\d+\.\d+\.\d+)")
    vlan_pattern = re.compile(r"interface Vlan(\d+)")
    gateway_pattern = re.compile(r"ip default-gateway (\d+\.\d+\.\d+\.\d+)")
    mtu_pattern = re.compile(r"mtu (\d+)")
    protocol_pattern = re.compile(r"router (ospf|bgp)", re.IGNORECASE)

    # Apply regex to extract data
    parsed_data['ips'] = ip_pattern.findall(config_text)
    parsed_data['vlans'] = vlan_pattern.findall(config_text)
    parsed_data['gateways'] = gateway_pattern.findall(config_text)
    parsed_data['mtus'] = mtu_pattern.findall(config_text)
    parsed_data['protocols'] = protocol_pattern.findall(config_text)

    return dict(parsed_data)

# 🔍 Parse all .txt files in the folder
folder_path = "Conf"  # Change this to your folder name

if os.path.isdir(folder_path):
    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            file_path = os.path.join(folder_path, filename)
            with open(file_path, "r") as file:
                config_text = file.read()
                parsed_output = parse_config_files(config_text)
                print(f"\nParsed Configuration for {filename}:")
                for key, value in parsed_output.items():
                    print(f"{key}: {value}")
else:
    print(f"Folder '{folder_path}' not found. Please check the path.")
