from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AgentType(str, Enum):
    ORDER = "order"
    SUPPORT = "support"


class IntentType(str, Enum):
    SINGLE_INTENT = "single_intent"
    MULTI_INTENT = "multi_intent"
    GREETING = "greeting"
    OUT_OF_SCOPE = "out_of_scope"
    CLARIFICATION = "clarification"


class RoutedTask(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    agent: AgentType

    instruction: str = Field(min_length=3, max_length=2000)


class RoutingPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    intent: IntentType

    tasks: list[RoutedTask] = Field(default_factory=list, max_length=5)

    direct_response: str | None = Field(default=None, min_length=1, max_length=1000)

    @model_validator(mode="after")
    def validate_routing_plan(self):

        if self.intent == IntentType.SINGLE_INTENT:
            if len(self.tasks) != 1:
                raise ValueError("Single intent requires exactly one task.")

        elif self.intent == IntentType.MULTI_INTENT:
            if len(self.tasks) < 2:
                raise ValueError("Multi-intent requires at least two tasks.")

        else:
            if self.tasks:
                raise ValueError("Direct response intents cannot contain tasks.")

            if not self.direct_response:
                raise ValueError("A direct response is required.")

        if self.tasks and self.direct_response is not None:
            raise ValueError("A routed plan cannot contain a direct response.")

        return self
