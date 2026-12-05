from datetime import datetime
import requests, csv
from pathlib import Path
import time

#url of the public Stadtrad Innsbruck API
URL = "https://api.nextbike.net/maps/nextbike-live.json?city=199"

for attempt in range(1, 3):
    response = requests.get(URL, timeout=40)
    if response.status_code != 429:
        break
    print("Too many requests, attempt", attempt, "- waiting 70 seconds")
    time.sleep(70)

response.raise_for_status()
data = response.json()

#get the current time
currentTime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#selection of data from Innsbruck
city = data["countries"][0]["cities"][0]

#retrieving the data
rows = []
for place in city["places"]:
    row = {
        "timestamp": currentTime,
        "stationId": place["uid"],
        #if a bike is not parked at a station
        "fixedStation": place.get("spot"),
        "bikes": place.get("bikes"),
        "bikesAvailableToRent": place.get("bikes_available_to_rent"),
        "bikeRacks": place.get("bike_racks"),
        "freeRacks": place.get("free_racks"),
        "maintenance": place.get("maintenance"),
        "bikeNumbers": ";".join(place.get("bike_numbers", [])),
    }
    rows.append(row)

folder = Path("data")
folder.mkdir(exist_ok=True)

file = folder / (currentTime.replace(" ","_").replace(":","_") + ".csv")

with open(file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
