import json  
import turtle
import urllib.request 
import time 
import webbrowser 
import geocoder
import requests

#load astronaut data
url = "http://api.open-notify.org/astros.json"
response = urllib.request.urlopen(url) 
result = json.loads(response.read())
result

#print longitude and latitude
g=geocoder.ip('me')
file = open("iss.txt", "w")
file.write("\nYour current latitude and longitude is: " + str(g.latlng))
file.close()
webbrowser.open("iss.txt")
#current status of ISS
url="http://api.open-notify.org/iss-now.json"
response=urllib.request.urlopen(url)
result=json.loads(response.read())

#extract required data
location=result["iss_position"]
lat_iss=location['latitude']
lon_iss=location['longitude']

#wtf is happening
lat_iss=float(lat_iss)
lon_iss=float(lon_iss)
print("\nLatitude: "+str(lat_iss))
print("\nLongitude: "+str(lon_iss))

g=geocoder.ip('me')
lat=g.lat
lon=g.lng

API_key="06d497fa17ad61be6ffe4feb60bff562"
url=f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_key}"
response = requests.get(url)
print(response.status_code)

distance=float(lat_iss-lat)
print(distance)
distance_lon=float(lon_iss-lat)
print(distance_lon)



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

