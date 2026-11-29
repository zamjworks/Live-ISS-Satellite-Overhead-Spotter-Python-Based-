import requests
import json
import geocoder

g=geocoder.ip('me')
lat=g.lat
lon=g.lng

API_key="06d497fa17ad61be6ffe4feb60bff562"
url=f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_key}"
response = requests.get(url)
print(response.status_code)



if response.status_code == 200:
    new_data = response.json()

    try:
        with open("weather.json", "r") as json_file:
            existing_data = json.load(json_file)
    except (FileNotFoundError, json.decoder.JSONDecodeError):
        existing_data = []

    existing_data.append(new_data)

    with open("weather.json", "w") as json_file:
        json.dump(existing_data, json_file, indent=4)
        print("Data appended to data.json file.")
else:
    print("Failed to retrieve data from the API. Status code:", response.status_code)
