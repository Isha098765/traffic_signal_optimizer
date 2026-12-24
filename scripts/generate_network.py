"""
Build the SUMO road network and the route file for each traffic scenario.

    python scripts/generate_network.py
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NETWORKS_DIR = ROOT / "simulation" / "networks"
ROUTES_DIR = ROOT / "simulation" / "routes"


def build_network():
    beside_python = Path(sys.executable).parent / "netconvert"
    netconvert = shutil.which("netconvert") or shutil.which(str(beside_python))
    if not netconvert:
        raise SystemExit("SUMO was not found. Install it with: pip install -r simulation/requirements.txt")
    subprocess.run([
        netconvert,
        "-n", str(NETWORKS_DIR / "source/crossroads.nod.xml"),
        "-e", str(NETWORKS_DIR / "source/crossroads.edg.xml"),
        "-o", str(NETWORKS_DIR / "crossroads.net.xml"),
        "--no-turnarounds",
        "--tls.green.time", "45", "--tls.yellow.time", "3",
        "--tls.allred.time", "2", "--tls.left-green.time", "0",
    ], check=True)


def write_routes():
    """Write all 7 traffic demand (route) files."""
    ROUTES_DIR.mkdir(parents=True, exist_ok=True)

    scenarios = {
        "low": {
            "description": "Low traffic - 200 veh/hour total",
            "flows": [
                ("north_in", "south_out", 35),
                ("south_in", "north_out", 35),
                ("east_in",  "west_out",  35),
                ("west_in",  "east_out",  35),
                ("north_in", "east_out",  15),
                ("east_in",  "north_out", 15),
                ("south_in", "west_out",  15),
                ("west_in",  "south_out", 15),
            ],
        },
        "balanced": {
            "description": "Balanced traffic - 800 veh/hour total",
            "flows": [
                ("north_in", "south_out", 140),
                ("south_in", "north_out", 140),
                ("east_in",  "west_out",  140),
                ("west_in",  "east_out",  140),
                ("north_in", "east_out",  60),
                ("east_in",  "north_out", 60),
                ("south_in", "west_out",  60),
                ("west_in",  "south_out", 60),
            ],
        },
        "north_heavy": {
            "description": "North-heavy traffic - 60% from North",
            "flows": [
                ("north_in", "south_out", 300),
                ("north_in", "east_out",  100),
                ("north_in", "west_out",  100),
                ("south_in", "north_out", 100),
                ("east_in",  "west_out",   80),
                ("west_in",  "east_out",   80),
                ("south_in", "west_out",   40),
                ("west_in",  "south_out",  40),
            ],
        },
        "east_heavy": {
            "description": "East-heavy traffic - 60% from East",
            "flows": [
                ("east_in",  "west_out",  300),
                ("east_in",  "north_out", 100),
                ("east_in",  "south_out", 100),
                ("west_in",  "east_out",  100),
                ("north_in", "south_out",  80),
                ("south_in", "north_out",  80),
                ("north_in", "east_out",   40),
                ("south_in", "west_out",   40),
            ],
        },
        "peak_hour": {
            "description": "Peak hour - 1600 veh/hour all directions",
            "flows": [
                ("north_in", "south_out", 280),
                ("south_in", "north_out", 280),
                ("east_in",  "west_out",  280),
                ("west_in",  "east_out",  280),
                ("north_in", "east_out",  120),
                ("east_in",  "north_out", 120),
                ("south_in", "west_out",  120),
                ("west_in",  "south_out", 120),
            ],
        },
        "surge": {
            "description": "Surge: starts balanced, triples at t=300s",
            "flows_early": [
                ("north_in", "south_out", 140),
                ("south_in", "north_out", 140),
                ("east_in",  "west_out",  140),
                ("west_in",  "east_out",  140),
            ],
            "flows_surge": [
                ("north_in", "south_out", 420),
                ("north_in", "east_out",  120),
                ("south_in", "north_out", 150),
                ("east_in",  "west_out",  150),
                ("west_in",  "east_out",  150),
            ],
        },
        "uneven": {
            "description": "Uneven traffic distribution",
            "flows": [
                ("north_in", "south_out", 220),
                ("south_in", "north_out",  60),
                ("east_in",  "west_out",  180),
                ("west_in",  "east_out",   40),
                ("north_in", "east_out",   80),
                ("east_in",  "north_out",  30),
                ("south_in", "west_out",   90),
                ("west_in",  "south_out",  50),
            ],
        },
    }

    # Vehicle type distribution: 70% car, 15% motorcycle, 5% bus, 10% truck
    vtypes_xml = """\
    <vType id="car"        accel="2.6" decel="4.5" length="4.5"  maxSpeed="13.89" color="0.2,0.6,1.0"/>
    <vType id="motorcycle" accel="3.5" decel="5.0" length="2.0"  maxSpeed="16.67" color="1.0,0.5,0.0"/>
    <vType id="bus"        accel="1.2" decel="3.5" length="12.0" maxSpeed="11.11" color="0.8,0.2,0.2"/>
    <vType id="truck"      accel="1.0" decel="3.0" length="8.0"  maxSpeed="11.11" color="0.4,0.3,0.2"/>
"""

    # Vehicle type probabilities
    vtypes = [
        ("car", 0.70),
        ("motorcycle", 0.15),
        ("bus", 0.05),
        ("truck", 0.10),
    ]

    def make_flows(flows_list, begin=0, end=3600, prefix="f", type_split=True):
        lines = []
        flow_id = 0
        for from_edge, to_edge, veh_per_hour in flows_list:
            if type_split:
                for vtype, ratio in vtypes:
                    rate = max(1, int(veh_per_hour * ratio))
                    lines.append(
                        f'    <flow id="{prefix}_{flow_id}" type="{vtype}" '
                        f'from="{from_edge}" to="{to_edge}" '
                        f'begin="{begin}" end="{end}" vehsPerHour="{rate}"/>'
                    )
                    flow_id += 1
            else:
                lines.append(
                    f'    <flow id="{prefix}_{flow_id}" type="car" '
                    f'from="{from_edge}" to="{to_edge}" '
                    f'begin="{begin}" end="{end}" vehsPerHour="{veh_per_hour}"/>'
                )
                flow_id += 1
        return "\n".join(lines)

    for name, cfg in scenarios.items():
        if name == "surge":
            body = make_flows(cfg["flows_early"], begin=0, end=300, prefix="early")
            body += "\n"
            body += make_flows(cfg["flows_surge"], begin=300, end=3600, prefix="surge")
        else:
            body = make_flows(cfg["flows"], begin=0, end=3600)

        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f"<!-- {cfg['description']} -->\n"
            "<routes>\n"
            f"{vtypes_xml}\n"
            f"{body}\n"
            "</routes>\n"
        )
        out = ROUTES_DIR / f"{name}.rou.xml"
        out.write_text(xml, encoding="utf-8")
        print(f"  [OK] Written: {out.name}")


if __name__ == "__main__":
    build_network()
    write_routes()
