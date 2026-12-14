"""Unreal Editor Python only. Read-only sample of the active editor world.
Run this whole file. The final expression is for UE MCP. No level or asset loading.
"""
import json
import unreal

SELECTED_ONLY = False
PRINT_JSON = False
DETAIL_MATERIAL_PATH = ""  # Optional exact object path from a previous slot record
MAX_PARAMETERS_PER_TYPE = 16
MAX_SCAN = 400
MAX_ACTORS = 40
MAX_COMPONENTS = 6
MAX_MATERIAL_SLOTS = 12
MAX_DIRTY = 24


def call(obj, method, *args):
    try:
        return getattr(obj, method)(*args)
    except Exception:
        return None


def path(obj):
    return call(obj, "get_path_name")


def class_name(obj):
    return call(call(obj, "get_class"), "get_name") or "unknown"


def describe(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return path(value) or str(value)[:256]


def props(obj, names):
    record = {}
    for key in names.split():
        value = call(obj, "get_editor_property", key)
        if value is not None:
            record[key] = describe(value)
    return record


def inspect_material(mat):
    """Get bounded hints, not a shader graph evaluation or a runtime MID dump."""
    library = getattr(unreal, "MaterialEditingLibrary", None)
    info = {"path": path(mat), "class": class_name(mat),
            "scope": "Global MIC reads only. Layer parameters, missing values and duplicate "
                     "names need graph verification. No inference about live shader usage."}
    if library is None:
        info["error"] = "MaterialEditingLibrary unavailable"
        return info
    is_mic = isinstance(mat, getattr(unreal, "MaterialInstanceConstant", ()))
    for kind in ("scalar", "vector", "texture"):
        names = call(library, f"get_{kind}_parameter_names", mat)
        if names is None:
            info[kind] = None
            continue
        names = sorted(names, key=str)
        rows = []
        for name in names[:MAX_PARAMETERS_PER_TYPE]:
            rec = {"name": str(name)}
            if is_mic:
                value = call(library, f"get_material_instance_{kind}_parameter_value", mat, name)
                rec["global_readback"] = describe(value)
                rec["global_override"] = call(library, "is_material_instance_parameter_overridden",
                                              mat, name)
                if kind == "texture" and value is not None:
                    rec["texture_settings"] = props(value, "srgb compression_settings lod_group "
                                                    "virtual_texture_streaming never_stream")
            rows.append(rec)
        info[kind] = {"reported": rows, "count": len(names), "truncated": len(names) > len(rows)}
    return info


def material_record(mat, index, details):
    data = {"slot": index, "path": path(mat), "class": class_name(mat)}
    if mat is not None:
        if DETAIL_MATERIAL_PATH and data["path"] == DETAIL_MATERIAL_PATH and not details:
            details.update(inspect_material(mat))
        data.update(props(mat, "parent"))
        base = call(mat, "get_base_material")
        if base is None and class_name(mat) == "Material":
            base = mat
        if base is not None:
            data["base"] = path(base)
            data["base_defaults"] = props(base, "material_domain blend_mode shading_model two_sided")
    return data


def component_record(comp, details):
    kind = class_name(comp)
    c = {"class": kind, "path": path(comp)}
    c.update(props(comp, "mobility visible hidden_in_game cast_shadow"))
    families = {
        "mesh": "static_mesh skeletal_mesh_asset forced_lod_model disallow_nanite",
        "light": "intensity intensity_units light_color use_temperature temperature attenuation_radius "
                 "source_radius source_width source_height light_source_angle outer_cone_angle "
                 "volumetric_scattering_intensity cast_volumetric_shadow",
        "fog": "fog_density fog_height_falloff volumetric_fog",
        "camera": "current_focal_length current_aperture filmback focus_settings post_process_blend_weight",
        "decal": "decal_material decal_size sort_order",
        "niagara": "asset",
    }
    for pattern, fields in families.items():
        if pattern in kind.lower():
            c.update(props(comp, fields))
    for key, method in (("instances", "get_instance_count"),
                        ("collision_profile", "get_collision_profile_name"),
                        ("collision_enabled", "get_collision_enabled")):
        value = call(comp, method)
        if value is not None:
            c[key] = describe(value)
    n = call(comp, "get_num_materials")
    if isinstance(n, int) and n >= 0:
        c["material_slot_count"] = n
        c["slots_truncated"] = n > MAX_MATERIAL_SLOTS
        c["materials"] = [material_record(call(comp, "get_material", i), i, details)
                          for i in range(min(n, MAX_MATERIAL_SLOTS))]
    return c


def actor_record(actor, details):
    out = {"label": call(actor, "get_actor_label"), "path": path(actor),
           "class": class_name(actor), "location_cm": describe(call(actor, "get_actor_location")),
           "scale": describe(call(actor, "get_actor_scale3d"))}
    out.update(props(actor, "is_spatially_loaded runtime_grid"))
    if "postprocess" in out["class"].lower():
        out.update(props(actor, "priority blend_weight blend_radius unbound enabled"))
    components = call(actor, "get_components_by_class", getattr(unreal, "ActorComponent", None))
    if components is None:
        out["component_count"] = None
        return out
    kinds = ("mesh", "camera", "light", "fog", "decal", "niagara", "postprocess", "collision")
    items = list(components)
    items.sort(key=lambda c: (not any(k in class_name(c).lower() for k in kinds), path(c) or ""))
    out["component_count"] = len(items)
    out["components_truncated"] = len(items) > MAX_COMPONENTS
    out["components"] = [component_record(c, details) for c in items[:MAX_COMPONENTS]]
    return out


def inspect_scene():
    result = {"status": "PARTIAL", "read_only": True, "selected_only": SELECTED_ONLY,
              "engine_version": call(getattr(unreal, "SystemLibrary", None), "get_engine_version"),
              "warnings": ["Loaded editor sample only. Missing fields are unknown. No visibility, "
                           "compilation, runtime, full dependency or render checks."]}
    getter = getattr(unreal, "get_editor_subsystem", None)
    if not callable(getter):
        result.update(status="BLOCKED", reason="Editor subsystem lookup unavailable.")
        return result
    try:
        world = getter(unreal.UnrealEditorSubsystem).get_editor_world()
        result["editor_world"] = path(world)
    except Exception as exc:
        result["warnings"].append(f"World query failed: {exc}")
    utils = getattr(unreal, "EditorLoadingAndSavingUtils", None)
    for kind in ("map", "content"):
        dirty = call(utils, f"get_dirty_{kind}_packages")
        key = f"dirty_{kind}_packages"
        if dirty is None:
            result[key] = None
            result["warnings"].append(f"{key} unavailable")
        else:
            result[key] = {"count": len(dirty), "paths": [path(p) for p in list(dirty)[:MAX_DIRTY]]}
    try:
        actors = getter(unreal.EditorActorSubsystem)
        selected = list(actors.get_selected_level_actors())
        loaded = None if SELECTED_ONLY else actors.get_all_level_actors()
        if not SELECTED_ONLY and loaded is None:
            raise RuntimeError("No actor enumeration returned")
    except Exception as exc:
        result.update(status="BLOCKED", reason=f"Actor enumeration failed: {exc}")
        return result
    sample = []
    if loaded is not None:
        sample = [loaded[i] for i in range(min(len(loaded), MAX_SCAN))]
    priority = ("camera", "light", "fog", "sky", "postprocess", "sequence", "playerstart")
    sample.sort(key=lambda a: (not any(k in class_name(a).lower() for k in priority), path(a) or ""))
    seen = set()
    rows = []
    details = {}
    for actor in selected + sample:
        if len(rows) >= MAX_ACTORS:
            break
        key = path(actor) or id(actor)
        if key not in seen:
            seen.add(key)
            rows.append(actor_record(actor, details))
    if DETAIL_MATERIAL_PATH:
        result["material_detail"] = details or {"error": "Path not found among reported slots."}
    total = len(selected) if SELECTED_ONLY else len(loaded)
    result.update(loaded_actor_count=None if SELECTED_ONLY else total,
                  selected_actor_count=len(selected), scanned_loaded_count=len(sample),
                  reported_actor_count=len(rows), truncated=total > len(rows) or len(selected) > len(rows),
                  actors=rows)
    return result


report = inspect_scene()
if PRINT_JSON:
    print(json.dumps(report, ensure_ascii=False, indent=2))
report
