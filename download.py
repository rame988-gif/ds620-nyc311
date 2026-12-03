"""Download January 2025 NYC heating and hot-water service requests."""
import csv
import io
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode

url = 'https://data.cityofnewyork.us/resource/erm2-nwe9.csv'
where = ("created_date >= '2025-01-01T00:00:00' AND "
         "created_date < '2025-02-01T00:00:00' AND complaint_type = 'HEAT/HOT WATER'")
params = {'$select':'unique_key,created_date,borough', '$where':where,
          '$order':'unique_key', '$limit':10000}
rows = []
while True:
    with urlopen(url + '?' + urlencode({**params, '$offset':len(rows)}), timeout=90) as response:
        batch = list(csv.DictReader(io.StringIO(response.read().decode('utf-8-sig'))))
    rows.extend(batch)
    if len(batch) < 10000:
        break
assert rows and len({r['unique_key'] for r in rows}) == len(rows)
with Path(__file__).with_name('requests.csv').open('w') as output:
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(len(rows))
