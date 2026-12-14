import math
import ezdxf
from skyfield.api import Topos, load
from skyfield.data import hipparcos
from skyfield.starlib import Star
import geocoder

# Load data
ts = load.timescale()
planets = load('de421.bsp')
earth = planets['earth']

# Observer's location
g=geocoder.ip('me')
lat=g.lat
lon=g.lng
observer_lat = g.lat
observer_lon = g.lng
observer = earth + Topos(observer_lat, observer_lon)

# Time of observation
t = ts.now()
# t = ts.utc(2024, 1, 2, 3, 4)

# Temporary workaround while cdsarc.cds.unistra.fr is offline
url = 'https://web.archive.org/web/20250627160000if_/https://cdsarc.cds.unistra.fr/ftp/cats/I/239/hip_main.dat'

with load.open(url) as f:
    df = hipparcos.load_dataframe(f)

# Filter stars visible to the naked eye and drop missing coordinates
magnitude = 5
visible_stars = df[df['magnitude'] < magnitude].dropna(subset=['ra_hours', 'dec_degrees'])

# Create a new DXF document
doc = ezdxf.new('R2010')
msp = doc.modelspace()

print(f"Number of candidate stars: {len(visible_stars)}")


def stereographic_projection(lon, lat, lon_0=0, lat_0=90):
    lon = math.radians(lon)
    lat = math.radians(lat)
    lon_0 = math.radians(lon_0)
    lat_0 = math.radians(lat_0)

    sin_lat = math.sin(lat)
    cos_lat = math.cos(lat)
    sin_lat_0 = math.sin(lat_0)
    cos_lat_0 = math.cos(lat_0)
    cos_lon_diff = math.cos(lon - lon_0)

    k = 2 / (1 + sin_lat_0 * sin_lat + cos_lat_0 * cos_lat * cos_lon_diff)
    x = k * cos_lat * math.sin(lon - lon_0)
    y = k * (cos_lat_0 * sin_lat - sin_lat_0 * cos_lat * cos_lon_diff)
    return x, y


def get_dxf_color(value):
    if value <= (magnitude * 0.166):
        return 7
    elif value <= (magnitude * 0.333):
        return 7
    elif value <= (magnitude * 0.5):
        return 4
    elif value <= (magnitude * 0.666):
        return 5
    elif value <= (magnitude * 0.833):
        return 8
    else:
        return 250


count = 0
for hip in visible_stars.itertuples():
    star = Star(ra_hours=hip.ra_hours, dec_degrees=hip.dec_degrees)
    astrometric = observer.at(t).observe(star)
    alt, az, distance = astrometric.apparent().altaz()

    if alt.degrees > 0:
        count += 1
        x, y = stereographic_projection(az.degrees, alt.degrees)

        x_scaled = (x * 1000) + 2000
        y_scaled = (y * 1000) + 2000
        color_code = get_dxf_color(hip.magnitude)

        msp.add_point((x_scaled, y_scaled), dxfattribs={'color': color_code})

        text_height = (max(5, 10 - hip.magnitude)) / 10
        msp.add_text(
            f"HIP {hip.Index}",
            dxfattribs={'height': text_height, 'color': color_code}
        ).set_placement((x_scaled, y_scaled))

msp.add_circle((2000, 2000), 2000)

texts = [
    f"Observation date: {t.utc_datetime().date()}",
    f"Observation time: {t.utc_datetime().time()}",
    f"Latitude: {observer_lat}",
    f"Longitude: {observer_lon}",
    f"Magnitude: < {magnitude}",
    f"Number of stars: {count}",
]

start_x, start_y = 50, 450
line_height = 25

for i, text in enumerate(texts):
    y_position = start_y - (i * line_height)
    msp.add_text(text, dxfattribs={'height': 20, 'layer': 'TEXT'}).set_placement((start_x, y_position))

print(f"Number of plotted stars: {count}")
doc.saveas('visible_stars.dxf')
