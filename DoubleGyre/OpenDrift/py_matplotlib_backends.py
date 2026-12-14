import matplotlib
from matplotlib.backends import backend_registry

# interactive backends
backend_registry.list_builtin(matplotlib.backends.BackendFilter.INTERACTIVE)

# noninteractive backends
backend_registry.list_builtin(matplotlib.backends.BackendFilter.NON_INTERACTIVE)

# all backends built into Matplotlib
backend_registry.list_builtin()

# all registered backends
backend_registry.list_all()
