"""
Generate the SUMO four-way crossroads network XML files.
Run this script once to create the network before simulation.

Usage:
    python scripts/generate_network.py
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NETWORKS_DIR = ROOT / "simulation" / "networks"
ROUTES_DIR = ROOT / "simulation" / "routes"
CONFIGS_DIR = ROOT / "simulation" / "configs"


def get_sumo_home() -> Path:
    sumo_home = os.environ.get("SUMO_HOME")
    if sumo_home:
        return Path(sumo_home)
    # Common Windows locations
    candidates = [
        Path("C:/Program Files/Eclipse/Sumo"),
        Path("C:/sumo"),
        Path("C:/Program Files/SUMO"),
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def write_network_xml():
    """Write a minimal four-way intersection network XML directly."""
    net_xml = """\
<?xml version="1.0" encoding="UTF-8"?>
<net version="1.16" junctionCornerDetail="5" limitTurnSpeed="5.50"
     xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
     xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/net_file.xsd">

    <!-- Edges approach lengths 300m each, 2 lanes, 50km/h -->
    <!-- North approach (vehicles coming FROM north, heading south into intersection) -->
    <edge id="north_in"  from="north_node"  to="center" numLanes="2" speed="13.89" length="300"/>
    <edge id="north_out" from="center"      to="north_node" numLanes="2" speed="13.89" length="300"/>

    <!-- South approach -->
    <edge id="south_in"  from="south_node"  to="center" numLanes="2" speed="13.89" length="300"/>
    <edge id="south_out" from="center"      to="south_node" numLanes="2" speed="13.89" length="300"/>

    <!-- East approach -->
    <edge id="east_in"   from="east_node"   to="center" numLanes="2" speed="13.89" length="300"/>
    <edge id="east_out"  from="center"      to="east_node"  numLanes="2" speed="13.89" length="300"/>

    <!-- West approach -->
    <edge id="west_in"   from="west_node"   to="center" numLanes="2" speed="13.89" length="300"/>
    <edge id="west_out"  from="center"      to="west_node"  numLanes="2" speed="13.89" length="300"/>

</net>
"""
    print("[INFO] Network XML is written as a template.")
    print("[INFO] Use netgenerate (shipped with SUMO) for a full simulation-ready network.")
    print("[INFO] See scripts/generate_network.py for netgenerate command.")


def write_netgenerate_command():
    """Print the netgenerate command to run manually."""
    cmd = (
        'netgenerate --grid --grid.number=2 --grid.length=300 '
        '--default.lanenumber=2 --default.speed=13.89 '
        '--tls.set=0/1 '
        '-o simulation/networks/crossroads.net.xml'
    )
    print("\n[INFO] To generate a proper SUMO network, run this after installing SUMO:")
    print(f"  {cmd}\n")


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


def write_sumo_configs():
    """Write .sumocfg files for each scenario × controller combination."""
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    scenarios = ["low", "balanced", "north_heavy", "east_heavy", "peak_hour", "surge", "uneven"]
    controllers = ["fixed", "adaptive"]

    for scenario in scenarios:
        for ctrl in controllers:
            cfg_xml = f"""\
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <input>
        <net-file value="../networks/crossroads.net.xml"/>
        <route-files value="../routes/{scenario}.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="3600"/>
        <step-length value="1"/>
    </time>
    <processing>
        <collision.action value="warn"/>
        <time-to-teleport value="300"/>
    </processing>
    <output>
        <summary-output value="../../experiments/results/summary_{scenario}_{ctrl}.xml"/>
        <tripinfo-output value="../../experiments/results/tripinfo_{scenario}_{ctrl}.xml"/>
    </output>
</configuration>
"""
            out = CONFIGS_DIR / f"{scenario}_{ctrl}.sumocfg"
            out.write_text(cfg_xml, encoding="utf-8")
    print(f"  [OK] Written {len(scenarios)*len(controllers)} .sumocfg files")


def write_intersection_config():
    """Write the lane polygon configuration for video-mode lane assignment."""
    import json
    cfg = {
        "intersection_id": "main_crossroads",
        "description": "Four-way intersection - pixel coordinates for 1920x1080 video",
        "directions": {
            "NORTH": {
                "polygon": [[800, 0], [1120, 0], [1120, 400], [800, 400]],
                "centroid": [960, 200]
            },
            "SOUTH": {
                "polygon": [[800, 680], [1120, 680], [1120, 1080], [800, 1080]],
                "centroid": [960, 880]
            },
            "EAST": {
                "polygon": [[1280, 350], [1920, 350], [1920, 730], [1280, 730]],
                "centroid": [1600, 540]
            },
            "WEST": {
                "polygon": [[0, 350], [640, 350], [640, 730], [0, 730]],
                "centroid": [320, 540]
            }
        },
        "note": "Adjust polygon coordinates to match your actual video/camera view"
    }
    out = CONFIGS_DIR / "intersection.json"
    out.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"  [OK] Written: {out.name}")


def write_scenarios_yaml():
    import yaml
    cfg = {
        "scenarios": {
            "low":         {"description": "Low traffic ~200 veh/hr",    "expected_density": "low"},
            "balanced":    {"description": "Balanced ~800 veh/hr",       "expected_density": "moderate"},
            "north_heavy": {"description": "North-heavy ~1000 veh/hr",   "expected_density": "high"},
            "east_heavy":  {"description": "East-heavy ~1000 veh/hr",    "expected_density": "high"},
            "peak_hour":   {"description": "Peak hour ~1600 veh/hr",     "expected_density": "severe"},
            "surge":       {"description": "Surge from t=300s",          "expected_density": "variable"},
            "uneven":      {"description": "Uneven distribution",        "expected_density": "moderate"},
        }
    }
    out = CONFIGS_DIR / "scenarios.yaml"
    out.write_text(yaml.dump(cfg, default_flow_style=False), encoding="utf-8")
    print(f"  [OK] Written: {out.name}")


if __name__ == "__main__":
    print("=" * 60)
    print("AI Traffic Optimizer — Network & Config Generator")
    print("=" * 60)

    NETWORKS_DIR.mkdir(parents=True, exist_ok=True)
    ROUTES_DIR.mkdir(parents=True, exist_ok=True)
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "experiments" / "results").mkdir(parents=True, exist_ok=True)

    print("\n[Step 1] Checking SUMO installation...")
    sumo_home = get_sumo_home()
    if sumo_home:
        print(f"  SUMO found at: {sumo_home}")
    else:
        print("  SUMO not found. Install SUMO first (see SIMULATION.md).")
        print("  Route files and configs will still be generated.")

    print("\n[Step 2] Writing route files...")
    write_routes()

    print("\n[Step 3] Writing SUMO config files...")
    write_sumo_configs()

    print("\n[Step 4] Writing intersection config...")
    write_intersection_config()

    print("\n[Step 5] Writing scenarios.yaml...")
    try:
        write_scenarios_yaml()
    except ImportError:
        print("  [SKIP] PyYAML not installed yet. Run: pip install pyyaml")

    write_netgenerate_command()

    print("\n[DONE] All configuration files generated.")
    print("Next step: Install SUMO, then run netgenerate to create crossroads.net.xml")
    print("Then run: python simulation/run_simulation.py --help")
