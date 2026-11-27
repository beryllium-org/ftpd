import wifi
from socketpool import SocketPool
from supervisor import reload
from time import monotonic

from sys import path as syspath

syspath.append("/Beryllium/lib")

from ftp_server import ftp


if not wifi.radio.connected:
    print("No wifi. Trying to connect via settings.toml")

    from cptoml import keys, fetch

    stored_networks = keys("IWD")
    available_networks = []
    for i in wifi.radio.start_scanning_networks():
        available_networks.append(i.ssid)
    wifi.radio.stop_scanning_networks()
    for i in stored_networks:
        if i in available_networks:
            try:
                wifi.radio.connect(i, fetch(i, "IWD"))
                if wifi.radio.connected:
                    print("Successfully connected to " + i)
                    break
            except:
                pass

if not wifi.radio.connected:
    print("Could not connect to wifi!")
    reload()

pool = SocketPool(wifi.radio)
ftps = ftp(pool, str(wifi.radio.ipv4_address), verbose=True)
print("Starting Beryllium OS ftp server..")
try:
    # Exit only after 3s of no client. gvfs (Nautilus) drops its connection
    # while showing the credential dialog and reconnects right after: without
    # this grace window the reload would land on top of that reconnect.
    last_disconnect = None
    while True:
        if ftps.poll():
            last_disconnect = monotonic()
        if (
            last_disconnect is not None
            and not ftps.connected
            and monotonic() - last_disconnect > 3
        ):
            break
except KeyboardInterrupt:
    pass
finally:
    ftps.deinit()
print("Reloading Beryllium OS..")
reload()
