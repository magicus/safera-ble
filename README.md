# The Safera Stove Guard BTE Protocol

This repo contains documentation of the Bluetooth Low Energy (BLE) protocol
used by the Safera Stove Guard and Cooker Hood devices. This documentation has
been reverse engineered using packet captures of the communication between the
Safera app and the Safera Stove Guard BTE device, and was additionally enhanced
with data retrieved by decompiling the Safera Android app.

The actual documentation is available [here](safera-ble-protocol.md).

There is also a Python implementation [here](safera-ble-dump.py), which reads
and subscribes to all available characteristics and decodes their data,
printing it on stdout.
