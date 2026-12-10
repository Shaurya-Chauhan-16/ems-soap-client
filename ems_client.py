import logging
import sqlite3
import requests
import time
from zeep import Client
from zeep.exceptions import Fault, TransportError
from zeep.transports import Transport

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("ems_client.log"),logging.StreamHandler(),],
    )

log = logging.getLogger("ems")


def fetch_devices(wsdl="ems.wsdl"):
    """Return a list of devices, or None if the fetch failed."""
    try:
        transport = Transport(timeout=10, operation_timeout=10)
        client = Client(wsdl, transport=transport)
        devices = client.service.GetDevices()
        log.info("Fetched %d devices", len(devices))
        return devices
    except Fault as e:
        log.error("SOAP Fault: %s", e.message)
    except requests.exceptions.Timeout:
        log.error("Timed out talking to the server")
    except requests.exceptions.ConnectionError:
        log.error("Server unreachable (nothing listening)")
    except TransportError as e:
        log.error("Server answered but not with SOAP (HTTP %s)", e.status_code)
    return None


def store_devices(devices, db="ems.db"):
    """Save devices and ports in ONE transaction. Return True if stored."""
    conn = sqlite3.connect(db)
    try:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS devices (
            id TEXT PRIMARY KEY, type TEXT, name TEXT, status TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS ports (
            device_id TEXT, number INTEGER, state TEXT,
            PRIMARY KEY (device_id, number))""")
        for dev in devices:
            cur.execute("INSERT OR REPLACE INTO devices VALUES (?, ?, ?, ?)",
                        (dev.id, dev.type, dev.Name, dev.Status))
            for p in dev.Ports.Port:
                cur.execute("INSERT OR REPLACE INTO ports VALUES (?, ?, ?)",
                            (dev.id, p.number, p._value_1))
        conn.commit()
        log.info("Stored %d devices", len(devices))
        return True
    except sqlite3.Error as e:
        conn.rollback()
        log.error("Database error, rolled back: %s", e)
        return False
    finally:
        conn.close()

def fetch_with_retry(attempts=3, delay=2):
    for n in range(1, attempts + 1):
        devices = fetch_devices()
        if devices is not None:
            return devices
        if n < attempts:
            log.warning("Attempt %d/%d failed, retrying in %ds", n, attempts, delay)
            time.sleep(delay)
    return None


def main():
    devices = fetch_with_retry()
    if devices is None:
        log.error("Fetch failed")
        return 1
    if len(devices) == 0:
        log.warning("Server returned 0 devices")
        return 1
    return 0 if store_devices(devices) else 1


if __name__ == "__main__":
    raise SystemExit(main())