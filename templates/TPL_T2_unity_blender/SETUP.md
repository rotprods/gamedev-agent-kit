# Setup

You need a Unity 6 Editor (the project was created with 6000.0.80f1) and
[uv](https://docs.astral.sh/uv/). Run `git submodule update --init mcp-unity` first: the Unity
package is loaded from that submodule.

1. Open `UnityProject` from Unity Hub.
2. Open **Window > MCP for Unity**, start the server and keep it on `127.0.0.1`.
3. Connect your client to the address shown in that window (by default `http://localhost:8080/mcp`).
4. Copy your `SM_*.glb` files into `Assets/Content/Props/`. Unity needs a glTF importer such as
   `com.unity.cloud.gltfast` to read `.glb`; `.fbx` works without one.
5. Run **Tools > GameDev Hub > Bootstrap Design Kit Scene** to rebuild the test scene.
