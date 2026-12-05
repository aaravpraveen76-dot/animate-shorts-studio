"""Talks to Roblox Studio's built-in MCP server (StudioMCP) straight from Python, so the render loop runs as
one background script instead of hundreds of tool calls.

    from studio import Studio
    s = Studio(place_id)          # refuses anything but the one filming place
    s.luau('return 1+1')          # runs in the Edit data model
    s.shot('x,y,z,lx,ly,lz', 'frame.jpg')

Safety: it attaches only to a Studio window whose place id matches, and only if that place has 0 scripts
and nobody else in the session. Point it at a separate, unpublished filming place, never at a game.
"""
import base64
import json
import os
import platform
import subprocess
import time

DEFAULT_BIN = {
    "Darwin": "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP",
}
COUNT = """local n=0 for _,v in {"Workspace","ReplicatedStorage","ServerScriptService","ServerStorage","StarterGui","StarterPlayer"} do
for _,d in game:GetService(v):GetDescendants() do if d:IsA("LuaSourceContainer") then n+=1 end end end
return game.PlaceId.."/"..n.."/"..#game:GetService("Players"):GetPlayers()"""


def place_id(arg=None) -> int:
    v = arg or os.environ.get("ROBLOX_FILM_PLACE")
    if not v:
        raise SystemExit("Set ROBLOX_FILM_PLACE to the filming place's id (or pass --place).")
    return int(v)


class Studio:
    def __init__(s, place):
        s.place = int(place)
        binary = os.environ.get("STUDIO_MCP_BIN") or DEFAULT_BIN.get(platform.system())
        if not binary or not os.path.exists(binary):
            raise SystemExit("StudioMCP not found; set STUDIO_MCP_BIN to Studio's StudioMCP executable.")
        s.p = subprocess.Popen([binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, text=True)
        s.n = 0
        s.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                             "clientInfo": {"name": "roblox-stories", "version": "1"}})
        s.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        found, txt = [], ""
        for _ in range(20):
            txt = s.tool("list_roblox_studios", {})[0]["text"]
            try:
                found = [x for x in json.loads(txt)["studios"]
                         if str(x.get("placeId")) == str(s.place) or f"placeId: {s.place})" in x.get("name", "")]
            except Exception:
                found = []
            if found:
                break
            time.sleep(.5)
        if len(found) != 1:
            raise SystemExit(f"need exactly one Studio open on place {s.place}: {txt}")
        s.id = found[0]["id"]
        chk = s.luau(COUNT).strip().strip('"')
        if chk not in (f"{s.place}/0/1", f"{s.place}/0/0"):
            raise SystemExit("refusing this place (placeId/scripts/players): " + chk)

    def send(s, m):
        s.p.stdin.write(json.dumps(m) + "\n")
        s.p.stdin.flush()

    def rpc(s, method, params):
        s.n += 1
        s.send({"jsonrpc": "2.0", "id": s.n, "method": method, "params": params})
        while True:
            line = s.p.stdout.readline()
            if not line:
                raise RuntimeError("StudioMCP closed")
            r = json.loads(line)
            if r.get("id") == s.n:
                if "error" in r:
                    raise RuntimeError(r["error"])
                return r["result"]

    def tool(s, name, args):
        r = s.rpc("tools/call", {"name": name, "arguments": args})
        if r.get("isError"):
            raise RuntimeError(r["content"])
        return r["content"]

    def luau(s, code):
        return s.tool("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": s.id})[0]["text"]

    def shot(s, cam, path):
        """cam = 'x,y,z,lookX,lookY,lookZ' as returned by the scene's frame function."""
        v = [float(x) for x in cam.replace('"', "").split(",")]
        err = None
        for _ in range(5):
            try:
                for c in s.tool("screen_capture", {"studio_id": s.id, "capture_id": "ScreenCapture_9",
                                                   "camera_position": v[:3], "look_at_position": v[3:]}):
                    if c["type"] == "image":
                        with open(path, "wb") as f:
                            f.write(base64.b64decode(c["data"]))
                        return
            except RuntimeError as e:
                err = e
        raise RuntimeError(f"capture failed: {err}")

    def close(s):
        s.p.stdin.close()
        s.p.terminate()
