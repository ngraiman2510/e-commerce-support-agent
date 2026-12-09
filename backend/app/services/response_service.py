from time import perf_counter

from app.schemas.chat import ChatResponse, ChatResponseStatus
from app.schemas.orchestration import OrchestrationResult, TaskExecutionStatus
from app.schemas.routing import AgentType

AGENT_LABELS = {
    AgentType.ORDER: "Shopping and products",
    AgentType.SUPPORT: "Customer support",
}


def aggregate_response(result: OrchestrationResult) -> ChatResponse:

    start_time = perf_counter()

    def total_duration() -> float:

        return round(result.duration_ms + (perf_counter() - start_time) * 1000, 2)

    # Handle greetings, clarification and
    # out-of-scope requests.

    if result.direct_response is not None:
        return ChatResponse(
            status=ChatResponseStatus.COMPLETED,
            intent=result.intent,
            message=result.direct_response,
            duration_ms=total_duration(),
        )

    total_tasks = len(result.task_results)

    completed_tasks = sum(
        task.status == TaskExecutionStatus.COMPLETED for task in result.task_results
    )

    failed_tasks = total_tasks - completed_tasks

    # Determine overall execution status.

    if total_tasks == 0:
        status = ChatResponseStatus.ERROR

    elif failed_tasks == 0:
        status = ChatResponseStatus.COMPLETED

    elif completed_tasks == 0:
        status = ChatResponseStatus.ERROR

    else:
        status = ChatResponseStatus.PARTIAL

    response_sections = []

    for task in result.task_results:
        agent_label = AGENT_LABELS[task.agent]

        if task.status == TaskExecutionStatus.COMPLETED:
            section = task.response or ("No response was available.")

        else:
            section = (
                "I couldn't complete this part of "
                "your request. If an operation was "
                "attempted, its outcome may be uncertain. "
                "Please verify the current state "
                "before trying again."
            )

        # Add headings only when multiple
        # specialist tasks are involved.

        if total_tasks > 1:
            section = f"**{agent_label}**\n\n{section}"

        response_sections.append(section)

    if status == ChatResponseStatus.PARTIAL:
        response_sections.append("I could only complete part of your request.")

    final_message = "\n\n".join(response_sections)

    if not final_message:
        final_message = "I couldn't process your request."

    return ChatResponse(
        status=status,
        intent=result.intent,
        message=final_message,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        failed_tasks=failed_tasks,
        duration_ms=total_duration(),
    )
