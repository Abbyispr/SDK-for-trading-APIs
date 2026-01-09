class BajajClientException(Exception):
    """Parent class for client-side issues"""
    pass

class RequestValidationError(BajajClientException):
    """Triggered by invalid input prior to dispatch"""
    pass

class RemoteServiceError(BajajClientException):
    """Triggered by remote endpoint failure"""
    def __init__(self, details, code=None):
        super().__init__(details)
        self.code = code
