# SDN Linear Auto Setup

## Overview
This project sets up a linear Mininet topology connected to OpenDaylight Titanium-SR1.  
It creates L2 flows, QoS, and queues for voice, video, and data traffic.

## Usage

1. Make sure Titanium-SR1 is running.
2. Make the Python script executable:

```bash
chmod +x sdn_linear_setup.py

sudo python3 sdn_auto_setup.py