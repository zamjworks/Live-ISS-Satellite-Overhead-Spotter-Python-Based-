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

#create a text file and write the data into it
#extracting the number of ppl boarded
file = open("iss.txt", "w") 
file.write(
  "There are currently " + str(result["number"]) + 
  " astronauts on the ISS: \n\n")

#extract required data
people = result["people"]
for p in people:
    file.write(p['name'] + " - on board" + "\n")

#print longitude and latitude
g=geocoder.ip('me')
file.write("\nYour current latitude and longitude is: " + str(g.latlng))
file.close()
webbrowser.open("iss.txt")

#setting up GUI screen
screen=turtle.Screen()
screen.setup(1280,720)
screen.setworldcoordinates(-180,-90,180,90)

#loading world map image downloaded from the same website
screen.bgpic("images/map.gif")
screen.register_shape("images/iss.gif")
iss=turtle.Turtle()
iss.shape("images/iss.gif")
iss.setheading(45)
iss.penup()

while True:
    #current status of ISS
    url="http://api.open-notify.org/iss-now.json"
    response=urllib.request.urlopen(url)
    result=json.loads(response.read())

    #extract required data
    location=result["iss_position"]
    lat=location['latitude']
    lon=location['longitude']

    #wtf is happening
    lat=float(lat)
    lon=float(lon)
    print("\nLatitude: "+str(lat))
    print("\nLongitude: "+str(lon))

    #update ISS location
    iss.goto(lon,lat)
    #refresh each 5 seconds
    time.sleep(5)
