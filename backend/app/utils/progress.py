import time
from app.utils.logger import get_logger

logger = get_logger("pipeline")


class PipelineTracker:
    """Tracks pipeline execution progress and timing."""

    def __init__(self, component_name: str):
        self.component_name = component_name
        self.steps          = []
        self.start_time     = time.time()
        self.current_step   = 0

    def start_step(self, step_num: int, module_name: str):
        self.current_step = step_num
        self.steps.append({
            "step":       step_num,
            "module":     module_name,
            "status":     "running",
            "start_time": time.time(),
            "duration":   None,
            "message":    None
        })
        logger.info(f"▶ Step {step_num}/5: {module_name}")

    def complete_step(self, message: str = None):
        step = self.steps[-1]
        step["status"]   = "✅ success"
        step["duration"] = round(time.time() - step["start_time"], 2)
        step["message"]  = message
        logger.info(
            f"✅ Step {step['step']}/5 done "
            f"({step['duration']}s)"
            + (f": {message}" if message else "")
        )

    def fail_step(self, error: str):
        step = self.steps[-1]
        step["status"]   = "❌ failed"
        step["duration"] = round(time.time() - step["start_time"], 2)
        step["message"]  = error
        logger.error(
            f"❌ Step {step['step']}/5 failed: {error}"
        )

    def get_summary(self) -> dict:
        total_time     = round(time.time() - self.start_time, 2)
        steps_done     = len([s for s in self.steps if "✅" in s["status"]])
        steps_failed   = len([s for s in self.steps if "❌" in s["status"]])

        return {
            "total_steps":     5,
            "steps_completed": steps_done,
            "steps_failed":    steps_failed,
            "total_time_sec":  total_time,
            "overall_status":  (
                "✅ Complete"
                if steps_failed == 0
                else f"⚠️ Partial ({steps_done}/5 complete)"
            )
        }

    def get_steps(self) -> list:
        return [{
            "step":     s["step"],
            "module":   s["module"],
            "status":   s["status"],
            "duration": f"{s['duration']}s" if s["duration"] else "—",
            "message":  s["message"]
        } for s in self.steps]