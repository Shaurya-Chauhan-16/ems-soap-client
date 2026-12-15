# Alarm SOAP Client

Simulates an EMS server with a SoapUI mock, fetches alarms over SOAP and saves them as JSON.

## Flow
Excel → Python → SoapUI mock (port 8090) → zeep client → JSON

## Files
- `alarms.wsdl`: service contract
- `build_xml.py`: builds the response with all alarms
- `build_filters.py`: builds one response per severity
- `alarms_client.py`: calls the `GetAlarms` operation
- `alarms_to_json.py`: writes `alarms.json` and `alarms_summary.json`

## Setup
    pip install zeep pandas openpyxl

## Run
1. Put `dwdm_synth.xlsx` in this folder (not included in the repository).
2. Run `python build_xml.py` and `python build_filters.py`.
3. In SoapUI, create a mock from `alarms.wsdl` on port 8090, path `/mockAlarms`.
4. Add responses `All`, `Critical`, `Major`, `Minor`, `Warning`, `Cleared` and `Fault`.
5. Set dispatch to `SCRIPT` to select a response by `Severity`.
6. Start the mock, then run `python alarms_to_json.py`.
