class TradingSDKError(Exception):
    """Base exception for Trading SDK"""
    pass

class ValidationError(TradingSDKError):
    """Raised when request validation fails"""
    pass

class APIError(TradingSDKError):
    """Raised when API returns an error"""
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code
