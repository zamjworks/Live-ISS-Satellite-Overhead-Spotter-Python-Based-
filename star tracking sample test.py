from skyfield.api import Topos, load
from skyfield.starlib import Star
import pandas as pd
import ezdxf
import math
import json
import re

# Load data
ts = load.timescale()
planets = load('de421.bsp')
earth = planets['earth']

# Observer's location
observer_lat = '51.503 N'
observer_lon = '-0.119 W'
observer = earth + Topos(observer_lat, observer_lon)

# Time of observation
t = ts.now()
#t = ts.utc(2024,1,2,3,4)

# Load Yale Bright Star Catalog (v5 short JSON) as an alternative to Hipparcos
with load.open('https://brettonw.github.io/YaleBrightStarCatalog/bsc5-short.json') as f:
    raw_stars = json.load(f)

def parse_ra_hours(ra_str):
    if not ra_str:
        return None
    parts = [float(x) for x in re.findall(r'[-+]?\d+(?:\.\d+)?', ra_str)]
    h = parts[0] if len(parts) > 0 else 0.0
    m = parts[1] if len(parts) > 1 else 0.0
    s = parts[2] if len(parts) > 2 else 0.0
    return h + m / 60.0 + s / 3600.0

def parse_dec_degrees(dec_str):
    if not dec_str:
        return None
    sign = -1.0 if dec_str.strip().startswith('-') else 1.0
    parts = [abs(float(x)) for x in re.findall(r'\d+(?:\.\d+)?', dec_str)]
    d = parts[0] if len(parts) > 0 else 0.0
    m = parts[1] if len(parts) > 1 else 0.0
    s = parts[2] if len(parts) > 2 else 0.0
    return sign * (d + m / 60.0 + s / 3600.0)

rows = []
for idx, entry in enumerate(raw_stars, start=1):
    ra_h = parse_ra_hours(entry.get('RA'))
    dec_d = parse_dec_degrees(entry.get('Dec'))
    mag_raw = entry.get('V')
    if ra_h is not None and dec_d is not None and mag_raw is not None:
        try:
            mag_val = float(mag_raw)
        except (TypeError, ValueError):
            continue
        rows.append({
            'Index': idx,
            'ra_hours': ra_h,
            'dec_degrees': dec_d,
            'magnitude': mag_val,
        })

df = pd.DataFrame(rows).set_index('Index')

# Filter stars visible to the naked eye
#larger = more stars
magnitude = 7
visible_stars = df[df['magnitude'] < magnitude]


# Create a new DXF document
doc = ezdxf.new('R2010')  # Use the DXF R2010 format for compatibility
msp = doc.modelspace()

print(f"Number of stars: {(visible_stars)}")

def stereographic_projection(lon, lat, lon_0=0, lat_0=90):
    # Convert degrees to radians for calculation
    lon = math.radians(lon)
    lat = math.radians(lat)
    lon_0 = math.radians(lon_0)
    lat_0 = math.radians(lat_0)

    # Compute the stereographic projection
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
    # Define a gradient of DXF colors from bright to dim stars
    if value <= (magnitude * 0.166):
        return 7 
    elif value <= (magnitude * 0.333):
        return 254
    elif value <= (magnitude * 0.5):
        return 253
    elif value <= (magnitude * 0.666):
        return 252
    elif value <= (magnitude * 0.833):
        return 251
    else:
        return 250

count = 0
# Calculate positions for visible stars
for hip in visible_stars.itertuples():
    star = Star(ra_hours=hip.ra_hours, dec_degrees=hip.dec_degrees)
    astrometric = observer.at(t).observe(star)
    alt, az, distance = astrometric.apparent().altaz()

    if alt.degrees > 0:  # Check if the star is above the horizon
        count += 1
        # Using azimuth and altitude as longitude and latitude for the projection
        x, y = stereographic_projection(az.degrees, alt.degrees)

        # Scale coordinates for better visualization in DXF
        x_scaled = (x * 1000)+2000  # Scale factor for x
        y_scaled = (y * 1000)+2000  # Scale factor for y

        # Get color based on magnitude
        color_code = get_dxf_color(hip.magnitude)

        # Add point to DXF
        msp.add_point((x_scaled, y_scaled), dxfattribs={'color': color_code})

        # Calculate text height based on magnitude
        # Brighter stars (smaller magnitude) get larger text
        text_height = (max(5, 10 - hip.magnitude))/10  # Example scaling factor, adjust as needed
        
        # Add text label for the star name or HIP number
        msp.add_text(f"HIP {hip.Index}", dxfattribs={'height': text_height, 'color': color_code}).set_placement((x_scaled, y_scaled))

msp.add_circle((2000,2000),2000)
# Format a text string with the desired information
texts = [
    f"Observation date: {t.utc_datetime().date()}",
    f"Observation time: {t.utc_datetime().time()}",
    f"Latitude: {observer_lat}",
    f"Longitude: {observer_lon}",
    f"Magnitude: < {magnitude}",
    f"Number of stars: {count}"
]

# Define the initial position for the first line of text
start_x, start_y = 50, 450  # Top-left corner of the text block
line_height = 25  # Height of each line

# Add the information text to the DXF file
for i, text in enumerate(texts):
    y_position = start_y - (i * line_height)  # Move down for each new line
    msp.add_text(text, dxfattribs={'height': 20, 'layer': 'TEXT'}).set_placement((start_x, y_position))

# Save the DXF file
print(f"Number of plotted stars: {len(count)}")
doc.saveas('visible_stars.dxf')
