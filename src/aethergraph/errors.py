class GraphError(ValueError):
    code = "validation_error"

class Unsupported(GraphError):
    code = "unsupported"

class Conflict(GraphError):
    code = "stale_revision"

class NumericError(ArithmeticError):
    code = "numeric_error"
