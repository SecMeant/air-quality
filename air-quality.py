#!/bin/env python3

# curl 'https://api.waqi.info/feed/geo:51.063130;17.039819/?token=$TOKEN'
# curl 'https://data.sensor.community/airrohr/v1/filter/box=51.07,17.01,51.05,17.06'

from urllib.request import urlopen, HTTPError
import json
import statistics
import os

def parse_community_sensors(data):
    pm25_values = []
    pm10_values = []
    temperature_values = []
    humidity_values = []
    for entry in data:
        sensor_data = entry.get('sensordatavalues', [])
        for measurement in sensor_data:

            try:
                value_type = measurement.get('value_type')
                value = float(measurement.get('value'))

                if value_type == 'P1':
                    pm25_values.append(value)
                elif value_type == 'P2':
                    pm10_values.append(value)
                elif value_type == 'temperature':
                    temperature_values.append(value)
                elif value_type == 'humidity':
                    humidity_values.append(value)
            except (ValueError, TypeError):
                continue

    results = {}

    for name, values in [('PM2.5', pm25_values), ('PM10', pm10_values), 
                         ('Temperature', temperature_values), ('Humidity', humidity_values)]:
        results[name] = {
            'count': len(values),
            'average': statistics.mean(values),
            'stdev': statistics.stdev(values) if len(values) > 1 else 0.0,
            'min': min(values),
            'max': max(values)
        }

    return results

# Community sensors
try:
    URL_COMMUNITY = 'https://data.sensor.community/airrohr/v1/filter/box=51.07,17.01,51.05,17.06'

    print(f'Reading community sensors from:\n\t{URL_COMMUNITY}')

    with urlopen(URL_COMMUNITY) as response:
        community_sensors_data = json.loads(response.read())

    print(f'Received {len(community_sensors_data)} sensor readings')

    stats = parse_community_sensors(community_sensors_data)
    for sensor_type, data in stats.items():
        print(f'{sensor_type}:')
        print(f'  Count:      {data["count"]}')
        print(f'  Average:    {data["average"]:.2f}')
        print(f'  Std Dev:    {data["stdev"]:.2f}')
        print(f'  Min:        {data["min"]:.2f}')
        print(f'  Max:        {data["max"]:.2f}')

except HTTPError as e:
    print(f'Failed to read community sensors: {e}')
except Exception as e:
    print(f'Error processing community sensors: {e}')

# AQCI sensors
# TODO: Extract more data from AQCI sensors
def read_aqci_sensors():
    aqci_token = os.environ.get('AQCI_TOKEN')
    if not aqci_token:
        print('AQCI_TOKEN environment variable not set, skipping AQCI sensors')
        return None

    if aqci_token:
        try:
            URL_AQCI = 'https://api.waqi.info/feed/geo:51.063130;17.039819/'
            print(f'Reading AQCI sensors from:\n\t{URL_AQCI}')

            with urlopen(f'{URL_AQCI}?token={aqci_token}') as response:
                aqci_sensors_data = json.loads(response.read())

            if aqci_sensors_data.get('status') != 'ok':
                print(f'AQCI non-ok status: {aqci_sensors_data.get("status")}')
                return None

            if 'data' not in aqci_sensors_data:
                print('No AQI data found')
                return None

            sensor_data = aqci_sensors_data['data']

            aqi = sensor_data.get('aqi')
            dominant_pol = sensor_data.get('dominentpol')
            iaqi = sensor_data.get('iaqi')
            dominant_pol_value = iaqi[dominant_pol]['v']

            print(f'AQI: {aqi}')
            print(f'Dominant pollutant: {dominant_pol} = {dominant_pol_value}')

        except HTTPError as e:
            print(f'Failed to read AQCI sensors: {e}')

read_aqci_sensors()
