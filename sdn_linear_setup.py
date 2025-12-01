#!/usr/bin/env python3

import os
from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.topo import LinearTopo
from mininet.cli import CLI
from mininet.link import TCLink
from time import sleep

# =========================
# Welcome message
# =========================
print("\n======================================")
print("Welcome Muhammad Al-Turhuni & Elias Al-Hneesh")
print("SDN Auto Setup with Mininet + Titanium-SR1")
print("======================================\n")

# =========================
# User inputs
# =========================
num_switches = int(input("Enter number of switches: "))
num_hosts = int(input("Enter number of hosts per switch: "))
controller_ip = input("Enter controller IP (example 192.168.174.129): ")
controller_port = int(input("Enter controller port (example 6653): "))

# =========================
# Start Mininet with linear topology
# =========================
topo = LinearTopo(k=num_switches, hosts=num_hosts)
net = Mininet(topo=topo,
              controller=lambda name: RemoteController(name, ip=controller_ip, port=controller_port),
              switch=OVSSwitch,
              link=TCLink,
              autoSetMacs=True,
              autoStaticArp=True)

net.start()
print(f"\n[INFO] Mininet linear topology with {num_switches} switches and {num_hosts} hosts per switch started.")
sleep(2)

# =========================
# Configure QoS/Queues
# =========================
print("[INFO] Setting up QoS and queues for each switch port...")
for sw in net.switches:
    for intf in sw.intfList():
        if 'lo' in intf.name:
            continue
        os.system(f"sudo ovs-vsctl -- --id=@q1 create queue other-config:min-rate=200000 \
                   -- --id=@q2 create queue other-config:min-rate=1000000 \
                   -- --id=@q3 create queue other-config:min-rate=5000000 \
                   -- --id=@newqos create qos type=linux-htb queues=1=@q1,2=@q2,3=@q3 \
                   -- set port {intf} qos=@newqos")

# =========================
# Add L2 flows
# =========================
print("[INFO] Adding L2 flows for each switch...")
for sw in net.switches:
    ports = [intf.name for intf in sw.intfList() if 'lo' not in intf.name]
    for in_port in ports:
        out_ports = [p for p in ports if p != in_port]
        out_str = ",".join(out_ports)
        os.system(f"sudo ovs-ofctl -O OpenFlow13 add-flow {sw.name} 'priority=100,in_port={in_port},actions=output:{out_str}'")

# =========================
# Add QoS flows for voice, video, data
# =========================
print("[INFO] Adding QoS flows (voice/video/data)...")
for sw in net.switches:
    os.system(f"sudo ovs-ofctl -O OpenFlow13 add-flow {sw.name} 'priority=400,udp,tp_dst=5060,actions=set_queue:1,normal'")
    os.system(f"sudo ovs-ofctl -O OpenFlow13 add-flow {sw.name} 'priority=300,udp,tp_dst=5004,actions=set_queue:2,normal'")
    os.system(f"sudo ovs-ofctl -O OpenFlow13 add-flow {sw.name} 'priority=100,actions=set_queue:3,normal'")

print("\n[INFO] SDN setup complete!")
print("You can now use Mininet CLI to test connectivity and QoS.\n")
CLI(net)
net.stop()
