from datetime import datetime, timedelta, timezone
from skyfield.api import load, wgs84
import geocoder
import math
from zoneinfo import ZoneInfo

# 1. Load time and ISS orbit data
ts = load.timescale()
url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle"
satellites = load.tle_file(url)
print(satellites)
satellite={sat.name: sat for sat in satellites}
print(satellite)
iss = satellite["ISS (ZARYA)"]
css=satellite["CSS (TIANHE)"]
print("The coordinates for iss are:",iss)
print("The coordinates for css are:",css)

# 2. Set your location (latitude, longitude in degrees)

g=geocoder.ip('me')
lat=math.radians(g.lat)
lon=math.radians(g.lng)

observer = wgs84.latlon(g.lat, g.lng)

# 3. Check the next 2 days for passes above 15 degrees
start = datetime.now(timezone.utc)
end = start + timedelta(days=2)

altitude_degrees=15.0

thing=iss

pkt=ZoneInfo("Asia/Karachi")

#start=ts.from_datetime(start)
#end=ts.from_datetime(end)

def find_sightings(observer, start, end, altitude_degrees, thing):

    global times, events
    times, events= thing.find_events(observer,start,end, altitude_degrees)
    print(times, events)
    names = ["Rise", "Highest", "Set"]
    for t, event in zip(times, events):
        pkt_dt = t.utc_datetime().astimezone(pkt)
        print(names[event], "at UTC:", pkt_dt.strftime("%Y-%m-%d %H:%M:%S"))
    
find_sightings(observer, ts.from_datetime(start), ts.from_datetime(end), altitude_degrees, iss)

print("MORBID FIXATION")
find_sightings(observer, ts.from_datetime(start), ts.from_datetime(end), altitude_degrees, css)
#times, events = iss.find_events(
 #   observer, ts.from_datetime(start), ts.from_datetime(end), altitude_degrees=15.0
#)

#print(times, events)



# 4. Print each event (0 = rise, 1 = highest point, 2 = set)
#names = ["Rise", "Highest", "Set"]
#for t, event in zip(times, events):
 #   pkt_dt = t.utc_datetime().astimezone(pkt)
  #  print(names[event], "at UTC:", pkt_dt.strftime("%Y-%m-%d %H:%M:%S"))

  

