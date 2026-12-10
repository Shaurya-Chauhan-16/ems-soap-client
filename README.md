# EMS SOAP Client

## What it does
It fetches devices and their ports from a SOAP service and stores them in sqlite3.The SOAP server is simulated with SoapUI.

## How it works
SoapUI mock service (port 8089) -> `ems_client.py` (Python) -> `ems.db` (SQLite)

## Setup
Python 3.9 or higher and SoapUI (open source edition) are required.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## How to run
1.Open SoapUI
2.Choose File -> Import Project
3.Select `soapui/EMS-Mock-soapui-project.xml`
4. ```bash
python ems_client.py
```
5.4. Check the stored data:

```bash
sqlite3 ems.db "SELECT * FROM devices;"
sqlite3 ems.db "SELECT * FROM ports;"
```
Exit code is 0 on success and 1 on failure.

## Failure handling
- **Timeouts:** every request gives up after 10 seconds.
- **Server unreachable, non-SOAP reply, or SOAP Fault:** each is caught separately and logged with its own message. A stopped SoapUI mock answers with an HTML page and HTTP 200, so the client does not trust the status code alone.
- **Retries:** a failed fetch is retried up to 3 times, 2 seconds apart.
- **Safe database writes:** the database is only touched after a successful fetch. Inserts run in one transaction, so either all rows are saved or none (rollback on error).
- **Re-runs:** `INSERT OR REPLACE` updates existing rows instead of duplicating them.
- **Logging:** messages go to the screen and to `ems_client.log`.

## Known limitations
- A SOAP Fault is currently retried like a network error, although retrying a Fault is pointless.
- Python errors that are not database errors (for example a typo in a field name) are not caught and crash the script before anything is committed.

## Project layout
- `ems_client.py` - fetch, retry, store, logging
- `ems.wsdl` - service contract (operation `GetDevices`, endpoint `http://localhost:8089/mockEMS`)
- `soapui/EMS-Mock-soapui-project.xml` - SoapUI project with the mock service
- `requirements.txt` - pinned library versions (zeep, requests, lxml)
- `.gitignore` - excludes `.venv`, `ems.db`, `ems_client.log`


## Screenshots

**1. Mock server running in SoapUI**

![SoapUI mock running](docs/01-mock-running.png)

**2. Successful run**

![Successful run](docs/02-success-run.png)

**3. Stored data in SQLite**

![Database contents](docs/03-database.png)

**4. Server down: retries, then a safe failure**

![Server down](docs/04-server-down.png)
EOF
