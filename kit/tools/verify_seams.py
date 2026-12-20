"""Mathematical sector bounds, reciprocal socket, and doorway validator.

    python tools/verify_seams.py

Reads world/master_plan.json. It checks numbers in the plan, not geometry: corners
are the job of audit_joints.py, placement the job of audit_props.py.
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "world" / "master_plan.json"
MIN_DOOR_WIDTH = 1.30
MIN_DOOR_HEIGHT = 2.15
TOL_M = 0.002


def require(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def main() -> int:
    errors: list[str] = []
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    datums = plan.get("global_datums", {})
    require(datums.get("min_segment_overlap_m", 0) >= 0.04, "min_segment_overlap_m must be >= 0.04 m", errors)

    sectors = {s["id"]: s for s in plan["sectors"]}
    mainland = [s for s in plan["sectors"] if s.get("status") != "planned_separate_scene"]

    # 1. Verify non-overlapping mainland sector footprints
    for i, a in enumerate(mainland):
        ba = a["bounds_xz"]
        require(ba["min_x"] < ba["max_x"] and ba["min_z"] < ba["max_z"], f"Invalid bounds on {a['id']}", errors)
        for b in mainland[i + 1 :]:
            bb = b["bounds_xz"]
            ox = min(ba["max_x"], bb["max_x"]) - max(ba["min_x"], bb["min_x"])
            oz = min(ba["max_z"], bb["max_z"]) - max(ba["min_z"], bb["min_z"])
            if ox > TOL_M and oz > TOL_M:
                errors.append(f"Mainland sectors overlap: {a['id']} vs {b['id']} ({ox:.2f}m x {oz:.2f}m)")

    # 2. Verify reciprocal sockets & doorway clearances
    socket_count = 0
    interior_count = 0
    for sid, sec in sectors.items():
        for sock in sec.get("sockets", []):
            socket_count += 1
            n = sock["normal"]
            nlen = math.sqrt(sum(c * c for c in n))
            require(abs(nlen - 1.0) <= 0.001, f"{sid}:{sock['id']} normal must be unit length", errors)
            require(sock["width"] >= 2.0, f"{sid}:{sock['id']} width too narrow ({sock['width']}m)", errors)

            tsec_id, tsock_id = sock.get("target_sector"), sock.get("target_socket")
            require(tsec_id in sectors, f"{sid}:{sock['id']} missing target_sector '{tsec_id}'", errors)
            if tsec_id in sectors:
                tsec = sectors[tsec_id]
                peer = next((p for p in tsec.get("sockets", []) if p["id"] == tsock_id), None)
                require(peer is not None, f"{sid}:{sock['id']} missing peer socket '{tsock_id}'", errors)
                if peer is not None:
                    require(
                        peer.get("target_sector") == sid and peer.get("target_socket") == sock["id"],
                        f"{sid}:{sock['id']} socket link not reciprocal with {tsec_id}:{tsock_id}",
                        errors,
                    )
                    require(
                        abs(peer["width"] - sock["width"]) <= TOL_M,
                        f"{sid}:{sock['id']} width mismatch ({sock['width']} vs {peer['width']})",
                        errors,
                    )
                    if sec.get("status") != "planned_separate_scene" and tsec.get("status") != "planned_separate_scene":
                        gap = math.dist(sock["pos"], peer["pos"])
                        require(gap <= TOL_M, f"{sid}:{sock['id']} gap to {tsec_id}:{tsock_id}: {gap:.4f}m", errors)
                        dot_n = sum(a * b for a, b in zip(sock["normal"], peer["normal"]))
                        require(dot_n <= -0.999, f"{sid}:{sock['id']} normals must oppose peer (dot={dot_n:.3f})", errors)

        for intr in sec.get("interiors", []):
            interior_count += 1
            require(
                intr["door_clear_width"] >= MIN_DOOR_WIDTH and intr["door_clear_height"] >= MIN_DOOR_HEIGHT,
                f"{sid}:{intr['id']} doorway below {MIN_DOOR_WIDTH}x{MIN_DOOR_HEIGHT}m",
                errors,
            )

    if errors:
        print("SEAM VERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1

    print(json.dumps({"pass": True, "sectors": len(sectors), "sockets": socket_count, "interiors": interior_count}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
