import pandas as pd
from xml.sax.saxutils import escape

df = pd.read_excel("dwdm_synth.xlsx")


NAMES = {
    "Severity": "Severity",
    "Raise-time": "RaiseTime",
    "Clear time": "ClearTime",
    "System type": "SystemType",
    "System name": "SystemName",
    "Impact": "Impact",
    "Component": "Component",
    "Add'l Info": "AdditionalInfo",
    "Description": "Description",
    "Alarm type": "AlarmType",
    "Probable Cause": "ProbableCause",
    "Equipment type": "EquipmentType",
    "Acknowledged": "Acknowledged",
    "Annotation": "Annotation",
    "Cleared by": "ClearedBy",
    "CLFI": "CLFI",
    "Suppression Flag": "SuppressionFlag",
}


def alarm_to_xml(row):
    lines = ["        <Alarm>"]
    for column, tag in NAMES.items():
        value = row[column]
        if pd.isna(value):
            continue                      # empty cell: leave the element out
        safe = escape(str(value))         # & < > become &amp; &lt; &gt;
        lines.append(f"          <{tag}>{safe}</{tag}>")
    lines.append("        </Alarm>")
    return "\n".join(lines)


def build_response(rows):
    """Wrap many alarms in the SOAP Envelope."""
    body = "\n".join(alarm_to_xml(r) for _, r in rows.iterrows())
    return (
        '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">\n'
        "  <soapenv:Body>\n"
        '    <GetAlarmsResponse xmlns="http://example.com/alarms">\n'
        "      <Alarms>\n"
        f"{body}\n"
        "      </Alarms>\n"
        "    </GetAlarmsResponse>\n"
        "  </soapenv:Body>\n"
        "</soapenv:Envelope>\n"
    )


if __name__ == "__main__":
    xml = build_response(df)
    with open("response_all.xml", "w") as f:
        f.write(xml)
    print("Alarms written:", xml.count("<Alarm>"))