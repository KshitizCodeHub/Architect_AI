"""Execution helper for the Architect AI agent graph.

Keeps Streamlit out of this module so the run lifecycle can be tested directly.
"""

import os
import time
from typing import Callable, Optional


def _to_dict(value):
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    return value


def _plan_to_dict(plan):
    plan = _to_dict(plan)
    if not isinstance(plan, dict):
        return None

    files = []
    for item in plan.get("files") or []:
        item = _to_dict(item) or {}
        path = item.get("path")
        if path:
            files.append(
                {
                    "path": str(path),
                    "purpose": str(item.get("purpose") or ""),
                }
            )
    plan["files"] = files
    return plan


def _list_files(root):
    if not root or not os.path.isdir(root):
        return []
    files = []
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            full_path = os.path.join(dirpath, name)
            relative_path = os.path.relpath(full_path, root)
            files.append((relative_path, full_path))
    return files


def _is_within(root, path):
    root_abs = os.path.abspath(root)
    candidate = os.path.abspath(os.path.join(root_abs, path))
    try:
        return os.path.commonpath([root_abs, candidate]) == root_abs
    except ValueError:
        return False


def generate_project(
    agent,
    user_prompt: str,
    recursion_limit: int,
    on_update: Optional[Callable[[dict], None]] = None,
    timeout_seconds: int = 300,
):
    """Run the agent graph and return a UI-safe result summary.

    The function streams node updates so the UI can show real progress. It also
    verifies the planned files on disk so a graph that silently skips work is
    reported as partial rather than success.
    """

    on_update = on_update or (lambda _event: None)
    started = time.time()
    project_root = None
    final_state = {}
    error = None

    try:
        from .tools import init_project_root

        project_root = init_project_root(user_prompt)
        on_update({"stage": "start", "message": "Starting agent...", "progress": 0})

        stream = getattr(agent, "stream", None)
        if stream is None:
            raise RuntimeError("This agent does not support streaming.")

        for _ns, update in stream(
            {"user_prompt": user_prompt},
            {"recursion_limit": recursion_limit},
            stream_mode="updates",
        ):
            if time.time() - started > timeout_seconds:
                error = f"Generation timed out after {timeout_seconds} seconds."
                on_update({"stage": "error", "message": error, "progress": 0})
                break
            if not isinstance(update, dict):
                continue

            final_state.update(update)

            if "plan" in update:
                on_update(
                    {
                        "stage": "planner",
                        "message": "Planner: complete",
                        "progress": 12,
                    }
                )

            if "task_plan" in update:
                on_update(
                    {
                        "stage": "architect",
                        "message": "Architect: complete",
                        "progress": 30,
                    }
                )

            if "coder_state" in update:
                coder_state = _to_dict(update.get("coder_state")) or {}
                task_plan = _to_dict(coder_state.get("task_plan")) or {}
                steps = task_plan.get("implementation_steps") or []
                total = len(steps)
                current = int(coder_state.get("current_step_idx") or 0)
                done = update.get("status") == "DONE" or (
                    total > 0 and current >= total
                )

                if done:
                    on_update(
                        {
                            "stage": "coder",
                            "message": "Coder: complete",
                            "progress": 100,
                            "step": total,
                            "total": total,
                            "done": True,
                        }
                    )
                else:
                    shown = min(current, total) if total else current
                    progress = (
                        40 + int(50 * (shown / total)) if total else 50
                    )
                    on_update(
                        {
                            "stage": "coder",
                            "message": (
                                f"Coder: writing file {shown}/{total}"
                                if total
                                else "Coder: writing files"
                            ),
                            "progress": progress,
                            "step": shown,
                            "total": total,
                        }
                    )
    except Exception as exc:
        error = str(exc)
        on_update(
            {
                "stage": "error",
                "message": "Generation failed",
                "progress": 0,
                "error": error,
            }
        )

    plan = _plan_to_dict(final_state.get("plan"))
    actual_files = _list_files(project_root)
    actual_paths = [relative for relative, _ in actual_files]
    total_size = sum(
        os.path.getsize(full_path) for _, full_path in actual_files
    )

    if plan:
        planned_paths = [item["path"] for item in plan.get("files") or []]
        missing_files = [
            path
            for path in planned_paths
            if not (
                project_root
                and _is_within(project_root, path)
                and os.path.exists(os.path.join(project_root, path))
            )
        ]
        planned_count = len(planned_paths)
        present_count = planned_count - len(missing_files)
    else:
        planned_paths = []
        missing_files = []
        planned_count = 0
        present_count = len(actual_paths)

    if not actual_paths:
        status = "error"
        error = error or "No files were generated."
    elif error and actual_paths:
        status = "partial"
    elif plan and not plan.get("files") and actual_paths:
        status = "partial"
    elif plan and missing_files:
        status = "partial"
    elif plan and not missing_files:
        status = "success"
    elif actual_paths:
        status = "partial"
    else:
        status = "error"
        error = error or "No files were generated."

    return {
        "result": final_state,
        "plan": plan,
        "project_root": project_root,
        "status": status,
        "error": error,
        "missing_files": missing_files,
        "planned_count": planned_count,
        "present_count": present_count,
        "actual_files": actual_paths,
        "total_size": total_size,
        "elapsed_seconds": time.time() - started,
    }
