from collections import Counter
from zeep import Client
from zeep.transports import Transport


def fetch_alarms(severity=None, wsdl="alarms.wsdl"):
    transport = Transport(timeout=10, operation_timeout=10)
    client = Client(wsdl, transport=transport)
    return client.service.GetAlarms(Severity=severity)


if __name__ == "__main__":
    alarms = fetch_alarms()
    print("Alarms received:", len(alarms))

    print()
    print("First alarm:")
    first = alarms[0]
    print("  Severity:       ", first.Severity)
    print("  System name:    ", first.SystemName)
    print("  Component:      ", first.Component)
    print("  Additional info:", first.AdditionalInfo)
    print("  Cleared by:     ", first.ClearedBy)

    counts = Counter(a.Severity for a in alarms)
    print()
    print("Alarms per severity:")
    for severity, n in counts.items():
        print(f"  {severity}: {n}")