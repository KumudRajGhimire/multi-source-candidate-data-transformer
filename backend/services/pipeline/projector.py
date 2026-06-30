import re
from .models import CandidateRecord

def _resolve_path(path: str, obj: dict):
    if not path: return obj
    tokens = [t for t in re.split(r'(\[\]|\[\d+\]|\.)', path) if t and t != '.']
    
    def _evaluate(tokens_list, current_obj):
        for idx, token in enumerate(tokens_list):
            if token == '[]':
                if not isinstance(current_obj, list): return None
                results = []
                for item in current_obj:
                    val = _evaluate(tokens_list[idx+1:], item)
                    if val is not None: results.append(val)
                return results
            elif token.startswith('[') and token.endswith(']'):
                list_idx = int(token[1:-1])
                if isinstance(current_obj, list) and len(current_obj) > list_idx:
                    current_obj = current_obj[list_idx]
                else: return None
            else:
                if isinstance(current_obj, dict) and token in current_obj:
                    current_obj = current_obj[token]
                else: return None
        return current_obj
    return _evaluate(tokens, obj)

def _calculate_confidence(obj):
    if isinstance(obj, dict):
        if "confidence" in obj:
            return obj["confidence"]
        if "parse_quality" in obj:
            tier = obj.get("tier", 3)
            tier_weight = {1: 1.0, 2: 0.9, 3: 0.75}.get(tier, 0.75)
            confidence = obj["parse_quality"] * tier_weight
            if "corroborated_by" in obj:
                confidence += 0.05 * len(obj["corroborated_by"])
            return min(1.0, confidence)
    return None

def project(record: CandidateRecord, derived_fields: dict, config: dict) -> dict:
    from dataclasses import asdict
    dict_record = asdict(record)
    projected_output = {}
    
    for field_config in config.get("fields", []):
        if field_config.get("enabled", True) is False:
            continue
            
        path = field_config["path"]
        from_path = field_config["from"]
        
        value = _resolve_path(from_path, dict_record)
        if value is None:
            value = _resolve_path(from_path, derived_fields)
            
        if value is None:
            missing_action = config.get("on_missing", "null")
            if missing_action == "omit": continue
            if missing_action == "error": raise ValueError(path)
            projected_output[path] = None
        else:
            if field_config.get("type") == "string[]" and not isinstance(value, list):
                value = [value]
            elif field_config.get("type") == "string" and isinstance(value, list) and len(value) > 0:
                value = value[0]
            projected_output[path] = value
            
        if config.get("include_confidence"):
            parent_path = from_path.rsplit('.', 1)[0] if '.' in from_path else from_path
            parent_obj = _resolve_path(parent_path, dict_record)
            if isinstance(parent_obj, list):
                confidences = [_calculate_confidence(x) for x in parent_obj if _calculate_confidence(x) is not None]
                if confidences:
                    projected_output[f"{path}_confidence"] = sum(confidences)/len(confidences)
            else:
                conf = _calculate_confidence(parent_obj)
                if conf is not None:
                    projected_output[f"{path}_confidence"] = conf
                    
        if config.get("include_provenance"):
            parent_field = from_path.split('[')[0].split('.')[0]
            provenances = [p for p in dict_record.get("provenance", []) if p["field"] == parent_field]
            if provenances:
                projected_output[f"{path}_provenance"] = provenances
                
    return projected_output
