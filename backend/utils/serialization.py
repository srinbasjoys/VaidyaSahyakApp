"""
Utility functions for serializing MongoDB ObjectId to JSON-compatible formats.
"""
from bson import ObjectId
from typing import Any, Dict, List, Union
from datetime import datetime


def serialize_objectid(obj: Any) -> Any:
    """
    Recursively convert all ObjectId instances to strings in a nested structure.
    
    Args:
        obj: Any Python object (dict, list, ObjectId, etc.)
        
    Returns:
        The same structure with all ObjectId instances converted to strings
    """
    if isinstance(obj, ObjectId):
        return str(obj)
    elif isinstance(obj, dict):
        return {key: serialize_objectid(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [serialize_objectid(item) for item in obj]
    elif isinstance(obj, datetime):
        return obj
    else:
        return obj


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Serialize a MongoDB document for JSON response.
    Converts _id to id and all ObjectId fields to strings.
    
    Args:
        doc: MongoDB document dictionary
        
    Returns:
        Serialized dictionary with _id renamed to id
    """
    if not doc:
        return doc
    
    # Convert _id to id
    if "_id" in doc:
        doc["id"] = str(doc.pop("_id"))
    
    # Recursively serialize all ObjectId fields
    return serialize_objectid(doc)


def serialize_docs(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Serialize a list of MongoDB documents for JSON response.
    
    Args:
        docs: List of MongoDB document dictionaries
        
    Returns:
        List of serialized dictionaries
    """
    return [serialize_doc(doc) for doc in docs]
