import apluggy

from cactus_client.model.context import ExecutionContext
from cactus_client.model.execution import StepExecution, ActionResult

from cactus_client_admin_envoy.admin import end_device

from typing import Any

project_name = "cactus_client.admin"
hookimpl = apluggy.HookimplMarker(project_name)


@hookimpl
async def admin_device_register(
    resolved_params: dict[str, Any], step: StepExecution, context: ExecutionContext
) -> ActionResult:
    await end_device.create_end_device(step, context)
    return ActionResult.done()

@hookimpl
async def admin_teardown(step: StepExecution, context: ExecutionContext) -> ActionResult:
    await end_device.delete_end_device(step, context)
    return ActionResult.done()
    
