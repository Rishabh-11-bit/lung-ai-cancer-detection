import sys
print("Executable:", sys.executable)
try:
    import torch
    print("Torch Version:", torch.__version__)
    print("Torch File:", torch.__file__)
except ImportError as e:
    print("ImportError:", e)
except Exception as e:
    print("Error:", e)
