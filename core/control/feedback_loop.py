import numpy as np

class DynamicController:
    def __init__(self, target_queue_size=5):
        self.target = target_queue_size

    def calculate_adjustment(self, current_queue):
        """Simple PID-inspired logic to slow/speed up machines."""
        error = current_queue - self.target
        # If queue is too big, slow down arrival rate (Exploitation)
        adjustment = -0.1 * error 
        return np.clip(adjustment, -2.0, 2.0)