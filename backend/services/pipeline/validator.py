def validate(output: dict, config: dict) -> tuple[bool, list[dict]]:
    warnings = []
    is_valid = True
    
    for field_config in config.get("fields", []):
        path = field_config["path"]
        is_required = field_config.get("required", False)
        expected_type = field_config.get("type")
        
        value = output.get(path)
        
        if value is None:
            if is_required:
                warnings.append({
                    "field": path,
                    "issue": "Required field is missing",
                    "action": "error"
                })
                is_valid = False
            else:
                warnings.append({
                    "field": path,
                    "issue": "Optional field is missing",
                    "action": "warn"
                })
        else:
            if expected_type == "string" and not isinstance(value, str):
                warnings.append({
                    "field": path,
                    "issue": f"Expected string, got {type(value).__name__}",
                    "action": "error"
                })
                is_valid = False
            elif expected_type == "string[]" and not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
                warnings.append({
                    "field": path,
                    "issue": f"Expected list of strings, got {type(value).__name__}",
                    "action": "error"
                })
                is_valid = False

    overall_confidence = output.get("overall_confidence", 0.0)
    if overall_confidence < 0.5:
        warnings.append({
            "field": "overall_confidence",
            "issue": f"Confidence score is too low: {overall_confidence}",
            "action": "warn"
        })

    return is_valid, warnings
