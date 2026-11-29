from skyfield.api import load, E, N, wgs84
import geocoder

g=geocoder.ip('me')
lat=g.lat
lon=g.lng

planets=load('de421.bsp')
earth=planets['earth']
mars=planets['mars']
ts=load.timescale()
t=ts.now()
observer=earth+wgs84.latlon(lat, lon, elevation_m=500)
astrometric=observer.at(t).observe(mars)
ra,dec,distance=astrometric.radec()
print("Mars Position:")
print("RA:",ra)
print("DEC",dec)
print("Distance:",distance)
