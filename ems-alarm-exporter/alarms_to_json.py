import json
from zeep.helpers import serialize_object
from alarms_client import fetch_alarms

SUMMARY_FIELDS = ["Severity", "SystemName", "Component", "Description", "RaiseTime"]


def alarms_to_dicts(alarms):
    """Turn zeep objects into plain dictionaries."""
    return [dict(serialize_object(a)) for a in alarms]


def summarise(data):
    """Keep only the fields a manager usually needs."""
    return [{key: alarm[key] for key in SUMMARY_FIELDS} for alarm in data]


def write_json(data, path="alarms.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    alarms = fetch_alarms()
    data = alarms_to_dicts(alarms)
    write_json(data)
    print("Alarms written to alarms.json:", len(data))

    write_json(summarise(data), "alarms_summary.json")
    print("Summary written to alarms_summary.json")