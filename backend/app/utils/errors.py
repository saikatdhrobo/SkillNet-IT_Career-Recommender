class ValidationError(Exception):
    """Custom exception for validation errors."""
    def __init__(self, message, code=400):
        super().__init__()
        self.message = message
        self.code = code
        self.payload = None

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['error'] = {
            'code': 'VALIDATION_ERROR',
            'message': self.message
        }
        return rv

class InferenceError(Exception):
    """Custom exception for ML inference failures."""
    def __init__(self, message, code=500):
        super().__init__()
        self.message = message
        self.code = code
        self.payload = None

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['error'] = {
            'code': 'INFERENCE_ERROR',
            'message': self.message
        }
        return rv
