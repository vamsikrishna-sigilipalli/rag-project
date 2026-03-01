from typing import Dict, Any, List


class ResponseUtils:
    """Utility functions for API responses"""

    @staticmethod
    def success_response(data: Any = None, message: str = "Success", status_code: int = 200) -> Dict[str, Any]:
        """Create success response"""
        response = {
            "status": "success",
            "message": message,
            "status_code": status_code
        }
        if data is not None:
            response["data"] = data
        return response

    @staticmethod
    def error_response(message: str = "Error", status_code: int = 400, details: Any = None) -> Dict[str, Any]:
        """Create error response"""
        response = {
            "status": "error",
            "message": message,
            "status_code": status_code
        }
        if details is not None:
            response["details"] = details
        return response

    @staticmethod
    def paginated_response(data: List[Any], total: int, page: int, per_page: int, message: str = "Success") -> Dict[
        str, Any]:
        """Create paginated response"""
        return {
            "status": "success",
            "message": message,
            "data": data,
            "pagination": {
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page
            }
        }