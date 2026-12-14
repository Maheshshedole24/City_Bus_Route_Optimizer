import pandas as pd
from pathlib import Path


def _load_demo_data():
    stops = pd.DataFrame([
        {'stop_id': 1, 'stop_name': 'Central Station', 'stop_lat': 12.9719, 'stop_lon': 77.5946},
        {'stop_id': 2, 'stop_name': 'Museum', 'stop_lat': 12.9740, 'stop_lon': 77.5910},
        {'stop_id': 3, 'stop_name': 'City Center', 'stop_lat': 12.9765, 'stop_lon': 77.5895},
        {'stop_id': 4, 'stop_name': 'University', 'stop_lat': 12.9800, 'stop_lon': 77.5850},
        {'stop_id': 5, 'stop_name': 'Airport Road', 'stop_lat': 12.9840, 'stop_lon': 77.5810},
    ])
    trips = pd.DataFrame([
        {'trip_id': 101, 'route_id': 10},
        {'trip_id': 102, 'route_id': 20},
    ])
    routes = pd.DataFrame([
        {'route_id': 10, 'route_short_name': 'RED'},
        {'route_id': 20, 'route_short_name': 'BLUE'},
    ])
    stop_times = pd.DataFrame([
        {'trip_id': 101, 'arrival_time': '08:00:00', 'departure_time': '08:00:00', 'stop_id': 1, 'stop_sequence': 1},
        {'trip_id': 101, 'arrival_time': '08:05:00', 'departure_time': '08:05:00', 'stop_id': 2, 'stop_sequence': 2},
        {'trip_id': 101, 'arrival_time': '08:12:00', 'departure_time': '08:12:00', 'stop_id': 3, 'stop_sequence': 3},
        {'trip_id': 101, 'arrival_time': '08:20:00', 'departure_time': '08:20:00', 'stop_id': 4, 'stop_sequence': 4},
        {'trip_id': 101, 'arrival_time': '08:30:00', 'departure_time': '08:30:00', 'stop_id': 5, 'stop_sequence': 5},
        {'trip_id': 102, 'arrival_time': '08:00:00', 'departure_time': '08:00:00', 'stop_id': 1, 'stop_sequence': 1},
        {'trip_id': 102, 'arrival_time': '08:08:00', 'departure_time': '08:08:00', 'stop_id': 3, 'stop_sequence': 2},
        {'trip_id': 102, 'arrival_time': '08:18:00', 'departure_time': '08:18:00', 'stop_id': 5, 'stop_sequence': 3},
    ])
    return stops, stop_times, trips, routes

def load_data():
    required_files = ['stops.txt', 'stop_times.txt', 'trips.txt', 'routes.txt']
    project_dir = Path(__file__).resolve().parent
    data_dir = project_dir / 'bengaluru'
    if not all((data_dir / filename).is_file() for filename in required_files):
        data_dir = project_dir / 'data'

    if not all((data_dir / filename).is_file() for filename in required_files):
        print("  Demo mode: BMTC GTFS data was not found.")
        print("  Loading a small built-in transit network.\n")
        return _load_demo_data()

    stops = pd.read_csv(data_dir / 'stops.txt')
    stop_times = pd.read_csv(data_dir / 'stop_times.txt')
    trips = pd.read_csv(data_dir / 'trips.txt')
    routes = pd.read_csv(data_dir / 'routes.txt')
    return stops, stop_times, trips, routes

def parse_time(t):
    h,m,s = map(int, t.split(':'))
    return h * 3600 + m * 60 + s

def build_edges(stop_times, trips):
    stop_times = stop_times.merge(trips[['trip_id', 'route_id']], on='trip_id')

    stop_times['arr_sec'] = stop_times['arrival_time'].apply(parse_time)
    stop_times['dep_sec'] = stop_times['departure_time'].apply(parse_time)

    stop_times = stop_times.sort_values(by=['trip_id', 'stop_sequence'])
    by_trip = stop_times.groupby('trip_id', sort=False)
    stop_times['to_stop'] = by_trip['stop_id'].shift(-1)
    stop_times['arrive'] = by_trip['arr_sec'].shift(-1)
    stop_times = stop_times[stop_times['to_stop'].notna()]

    return [
        (u, v, int(arrive - depart), int(depart), int(arrive), trip_id, route)
        for u, v, depart, arrive, trip_id, route in zip(
            stop_times['stop_id'],
            stop_times['to_stop'],
            stop_times['dep_sec'],
            stop_times['arrive'],
            stop_times['trip_id'],
            stop_times['route_id'],
        )
    ]

if __name__ == "__main__":
    stops, stop_times, trips = load_data()
    print("Building edges...")
    edges = build_edges(stop_times, trips)
    print(f"Number of edges: {len(edges)}")
    print("Sample edge:", edges[0])
    