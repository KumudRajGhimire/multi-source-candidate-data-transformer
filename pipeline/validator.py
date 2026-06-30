def validate(output: dict, cfg: dict) -> tuple[bool, list[dict]]:
    warns = []
    is_v = True
    
    for f in cfg.get("fields", []):
        pth = f["path"]
        req = f.get("required", False)
        typ = f.get("type")
        v = output.get(pth)
        
        if v is None:
            if req:
                warns.append({"field": pth, "issue": "missing required field", "action": "error"})
                is_v = False
            else:
                warns.append({"field": pth, "issue": "missing optional field", "action": "warning"})
        else:
            if typ == "string" and not isinstance(v, str):
                warns.append({"field": pth, "issue": f"expected string, got {type(v).__name__}", "action": "error"})
                is_v = False
            elif typ == "string[]":
                if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                    warns.append({"field": pth, "issue": "expected list of strings", "action": "error"})
                    is_v = False
                    
    oc = output.get("overall_confidence", 1.0)
    if isinstance(oc, (int, float)) and oc < 0.5:
        warns.append({"field": "overall_confidence", "issue": "low confidence", "action": "warning"})
        
    return (is_v, warns)
