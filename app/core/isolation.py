"""
Vendor isolation enforcement
Critical security component ensuring no cross-vendor data leakage
"""

from fastapi import HTTPException, status
from typing import Optional
from app.config import settings


class VendorIsolationError(HTTPException):
    """Custom exception for vendor isolation violations"""
    
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Vendor isolation violation: {detail}"
        )


def validate_vendor_id(vendor_id: Optional[str]) -> str:
    """
    Validates vendor_id according to isolation policies
    
    Args:
        vendor_id: The vendor identifier to validate
        
    Returns:
        str: The validated vendor_id
        
    Raises:
        VendorIsolationError: If vendor_id is invalid
    """
    
    # Check if vendor_id is provided
    if vendor_id is None:
        raise VendorIsolationError("vendor_id is required")
    
    # Check if vendor_id is a string
    if not isinstance(vendor_id, str):
        raise VendorIsolationError("vendor_id must be a string")
    
    # Check if vendor_id is non-empty
    if not vendor_id or vendor_id.strip() == "":
        raise VendorIsolationError("vendor_id cannot be empty")
    
    # Check length constraints
    if len(vendor_id) < settings.vendor_id_min_length:
        raise VendorIsolationError(
            f"vendor_id must be at least {settings.vendor_id_min_length} characters"
        )
    
    if len(vendor_id) > settings.vendor_id_max_length:
        raise VendorIsolationError(
            f"vendor_id cannot exceed {settings.vendor_id_max_length} characters"
        )
    
    # Additional security checks (no path traversal, SQL injection attempts, etc.)
    dangerous_chars = ["../", "\\", ";", "--", "/*", "*/"]
    for char in dangerous_chars:
        if char in vendor_id:
            raise VendorIsolationError(
                f"vendor_id contains dangerous characters: {char}"
            )
    
    return vendor_id.strip()


def get_vendor_collection_name(vendor_id: str, modality: str) -> str:
    """
    Generate isolated collection name for a vendor
    
    Args:
        vendor_id: Validated vendor identifier
        modality: Data modality ('text' or 'image')
        
    Returns:
        str: Collection name with vendor isolation
    """
    # Will be used in Phase 3 for Qdrant collections
    return f"{vendor_id}_{modality}"


def enforce_vendor_scope(vendor_id: str, data_vendor_id: str) -> None:
    """
    Ensures data belongs to the requesting vendor
    
    Args:
        vendor_id: Requesting vendor
        data_vendor_id: Vendor ID from retrieved data
        
    Raises:
        VendorIsolationError: If vendors don't match
    """
    if vendor_id != data_vendor_id:
        raise VendorIsolationError(
            f"Data leakage detected: attempted access to vendor '{data_vendor_id}' "
            f"data by vendor '{vendor_id}'"
        )

