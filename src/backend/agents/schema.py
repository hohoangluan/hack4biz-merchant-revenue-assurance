"""Check the JSON Schema subset used by business prompts and tools."""
from __future__ import annotations

import math

_KINDS = {'object': (dict,), 'array': (list,), 'string': (str,), 'integer': (int,),
          'number': (int, float), 'boolean': (bool,), 'null': (type(None),)}
_KEYWORDS = {'type', 'properties', 'required', 'additionalProperties', 'items', 'enum', 'const',
             'description', 'title', 'minimum', 'maximum', 'minItems', 'maxItems', 'minLength', 'maxLength'}


def check_schema(value: object, schema: dict) -> bool:
    if set(schema) - _KEYWORDS:
        raise ValueError('unsupported JSON Schema keyword')
    kind = schema.get('type')
    if kind and not any(type(value) in _KINDS[item] for item in (kind if isinstance(kind, list) else [kind])):
        return False
    if 'enum' in schema and not any(type(value) is type(item) and value == item for item in schema['enum']):
        return False
    if 'const' in schema and (type(value) is not type(schema['const']) or value != schema['const']):
        return False
    if isinstance(value, dict):
        if any(key not in value for key in schema.get('required', [])):
            return False
        properties = schema.get('properties', {})
        additional = schema.get('additionalProperties', True)
        return all(check_schema(item, properties[key]) if key in properties else
                   check_schema(item, additional) if isinstance(additional, dict) else additional
                   for key, item in value.items())
    if isinstance(value, list):
        return (schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', math.inf) and
                all(check_schema(item, schema.get('items', {})) for item in value))
    if isinstance(value, str):
        return schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', math.inf)
    if type(value) in (int, float):
        return schema.get('minimum', -math.inf) <= value <= schema.get('maximum', math.inf)
    return True
