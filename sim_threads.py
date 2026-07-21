# sim_threads.py
import os, threading, queue, time
CONFIG_DIR = "Conf"

print_lock = threading.Lock()
def log(msg):
    with print_lock:
        print(msg, flush=True)

message_queue = queue.Queue()

class DeviceThread(threading.Thread):
    def __init__(self, name, neighbors):
        super().__init__(daemon=True)
        self.name = name
        self.neighbors = neighbors
        self.msg_rx = 0
        self.msg_tx = 0
        self.neighbor_state = {n: "Init" for n in neighbors}
        self.running = True

    def send(self, target, data):
        message_queue.put({"source": self.name, "target": target, "data": data})
        self.msg_tx += 1

    def run(self):
        log(f"[{self.name}] started. Neighbors={self.neighbors}")
        idle_ticks = 0
        while self.running:
            try:
                msg = message_queue.get(timeout=0.5)
                if msg["target"] == self.name:
                    self.msg_rx += 1
                    self.handle_message(msg)
                else:
                    # not for me: requeue for others
                    message_queue.put(msg)
                    time.sleep(0.01)
                idle_ticks = 0
            except queue.Empty:
                idle_ticks += 1
                if idle_ticks > 6:  # ~3s idle → stop
                    self.running = False
        log(f"[{self.name}] stopping. RX={self.msg_rx}, TX={self.msg_tx}")

    def handle_message(self, msg):
        src, data = msg["source"], msg["data"]
        log(f"[{self.name}] received from {src}: {data}")
        # very simple OSPF-ish handshake
        if data == "OSPF Hello":
            self.neighbor_state[src] = "2-Way"
            self.send(src, "OSPF Hello Ack")
        elif data == "OSPF Hello Ack":
            self.neighbor_state[src] = "Full/Adj"
        # simple ARP
        elif data.startswith("ARP? "):
            ip = data.split(" ", 1)[1]
            # pretend every router owns .1 of its subnet
            if ip.endswith(".1"):
                self.send(src, f"ARP Reply {ip} is-at fa0/0")

def load_devices():
    devs = []
    if not os.path.isdir(CONFIG_DIR):
        return devs
    for fname in os.listdir(CONFIG_DIR):
        if fname.endswith(".txt"):
            devs.append(fname[:-4])
    return devs

if __name__ == "__main__":
    # fixed demo topology R1-R2-R3; extend as needed
    r1 = DeviceThread("R1", ["R2"])
    r2 = DeviceThread("R2", ["R1", "R3"])
    r3 = DeviceThread("R3", ["R2"])

    for r in (r1, r2, r3):
        r.start()

    # OSPF neighbor discovery
    r1.send("R2", "OSPF Hello")
    r2.send("R1", "OSPF Hello")
    r2.send("R3", "OSPF Hello")
    r3.send("R2", "OSPF Hello")

    # ARP example from an endpoint via R1
    message_queue.put({"source": "PC0", "target": "R1", "data": "ARP? 192.168.10.1"})

    # wait for threads to finish
    for r in (r1, r2, r3):
        r.join()

    # final summary
    log("\n=== Thread/IPC Summary ===")
    for r in (r1, r2, r3):
        log(f"{r.name}: RX={r.msg_rx}, TX={r.msg_tx}, Neighbors={r.neighbor_state}")
