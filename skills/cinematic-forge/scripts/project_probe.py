"""Read selected project declarations only. No engine launch or writes."""
import argparse
import json
from pathlib import Path

SECTIONS = {
    "/Script/Engine.RendererSettings": (
        "r.ForwardShading", "r.Mobile.ShadingPath", "r.MobileHDR",
        "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod",
        "r.GenerateMeshDistanceFields", "r.RayTracing", "r.Lumen.HardwareRayTracing",
        "r.Shadow.Virtual.Enable", "r.Nanite.ProjectEnabled", "r.Substrate",
        "r.Substrate.GBufferFormat", "r.DefaultFeature.AutoExposure",
        "r.AntiAliasingMethod", "r.AllowStaticLighting", "r.VirtualTextures",
        "r.MegaLights.EnableForProject", "r.PathTracing", "r.DBuffer"),
    "/Script/EngineSettings.GameMapsSettings": (
        "GameDefaultMap", "EditorStartupMap", "ServerDefaultMap", "GlobalDefaultGameMode"),
    "/Script/UnrealEd.ProjectPackagingSettings": (
        "BuildConfiguration", "bCookAll", "bCookMapsOnly", "UsePakFile",
        "bUseIoStore", "bGenerateChunks", "MapsToCook"),
    "/Script/WindowsTargetPlatform.WindowsTargetSettings": (
        "DefaultGraphicsRHI", "D3D12TargetedShaderFormats", "D3D11TargetedShaderFormats"),
    "/Script/MacTargetPlatform.MacTargetSettings": ("TargetedRHIs",),
}
KEYS = {section.lower(): {k.lower() for k in keys} for section, keys in SECTIONS.items()}
KEYS["systemsettings"] = KEYS["/script/engine.renderersettings"]


def read_text(path):
    raw = path.read_bytes()
    return raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")


def declarations(source, text):
    section = ""
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
        elif line and not line.startswith((";", "#")) and "=" in line:
            key, value = line.split("=", 1)
            key = key.strip()
            if key.lstrip("+-.!").lower() in KEYS.get(section.lower(), ()):
                yield {"source": source, "line": line_no, "section": section,
                       "key": key, "declared": value.strip()}


def probe(project):
    if project.suffix.lower() != ".uproject" or not project.is_file():
        raise ValueError("provide one existing .uproject file")
    desc = json.loads(read_text(project))
    if not isinstance(desc, dict):
        raise ValueError("invalid .uproject descriptor")
    plugins = desc.get("Plugins", [])
    if not isinstance(plugins, list) or not all(isinstance(p, dict) for p in plugins):
        raise ValueError("invalid Plugins field")
    fields = ("Name", "Enabled", "Optional", "PlatformAllowList", "PlatformDenyList",
              "TargetAllowList", "TargetDenyList")
    result = {
        "status": "DECLARATIONS_ONLY",
        "project": project.name,
        "engine_association": desc.get("EngineAssociation"),
        "target_platforms_declared": desc.get("TargetPlatforms"),
        "plugin_entries": [{k: p[k] for k in fields if k in p} for p in plugins],
        "ini": [], "files_read": [], "warnings": [
            "No engine, binary assets, config merging, plugin resolution or runtime checks.",
            "Missing is unknown. Overrides, platform, profiles, scalability and code may differ."],
    }
    for name in ("DefaultEngine.ini", "DefaultGame.ini"):
        path = project.parent / "Config" / name
        try:
            content = read_text(path)
        except (OSError, UnicodeError) as exc:
            result["warnings"].append(f"{name}: {type(exc).__name__}")
            continue
        result["files_read"].append(name)
        result["ini"].extend(declarations(name, content))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(probe(args.project), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
