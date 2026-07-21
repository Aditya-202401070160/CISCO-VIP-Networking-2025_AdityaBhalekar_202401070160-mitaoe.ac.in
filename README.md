## CISCO VIP 2025 Network Simulation Project

## Contents
- `Conf/`: Raw CLI-style config files for all devices
- `validator.py`: Static validation engine (IP, VLAN, gateway, MTU, etc.)
- `day-1_sim.py`: Multithreaded Day-1 simulation (ARP, OSPF)
- `day-2_sim.py`: Fault injection engine (link failure, impact analysis)
- `Config_File_Network.pkt`: Cisco Packet Tracer topology
- `topology.py`: Optional link map and topology utilities

## How to Run
1. Place all config files in the `Conf/` folder.
2. Run `validator.py` to validate network setup.
3. Run `day-1_sim.py` to simulate initial boot-up behavior.
4. Run `day-2_sim.py` to simulate fault injection and recovery.

## Notes
- All scripts are modular and gradable.
- No config formatting changes required—raw CLI files are parsed directly.
