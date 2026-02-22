from src.mcp_app import mcp

# Import modules for decorator side effects that register tools on `mcp`.
from src.api import labels as _labels  # noqa: F401
from src.api import projects as _projects  # noqa: F401
from src.api import task_comments as _task_comments  # noqa: F401
from src.api import tasks as _tasks  # noqa: F401
