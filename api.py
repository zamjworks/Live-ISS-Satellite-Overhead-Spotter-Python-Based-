import requests
import json

norad="positions/25544/41.702/-76.014/0/2/"

url=f"https://api.n2yo.com/rest/v1/satellite/{norad}&apiKey=ADJ2WU-R4VHNE-2ATGDE-5W7E"
response = requests.get(url)
print(response.status_code)

if response.status_code == 200:
    new_data = response.json()

    try:
        with open("data.json", "r") as json_file:
            existing_data = json.load(json_file)
    except (FileNotFoundError, json.decoder.JSONDecodeError):
        existing_data = []

    existing_data.append(new_data)

    with open("data.json", "w") as json_file:
        json.dump(existing_data, json_file, indent=4)
        print("Data appended to data.json file.")
else:
    print("Failed to retrieve data from the API. Status code:", response.status_code)
