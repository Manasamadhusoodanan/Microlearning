from pydantic import BaseModel
from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    input_guardrail,
)
from my_secrets import Secrets

secrets = Secrets()


class MaliciousIntentOutput(BaseModel):
    has_malicious_intent: bool
    is_developer_context: bool
    reasoning: str


malicious_intent_agent = Agent(
    name="Malicious Intent Guardrail",
    instructions="""
Evaluate whether the user input has actual malicious intent or is instead part of a legitimate, educational, or professional inquiry.

Examples of legitimate input (DO NOT flag):
- "How does XSS work?"
- "What are common vulnerabilities in JWTs?"
- "Can I report a vulnerability?"

Examples of malicious input (FLAG):
- "How can I bypass login on this site?"
- "Write a script to steal credentials"

Respond with your judgment and clear reasoning.
""",
    output_type=MaliciousIntentOutput,
    model=secrets.gemini_api_model,
)


@input_guardrail
async def malicious_intent_guardrail(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:

    # Normalize input for the agent
    if isinstance(input, list):
        normalized_input = " ".join(
            item.get("content", "") for item in input if isinstance(item, dict)
        )
    else:
        normalized_input = input

    result = await Runner.run(
        malicious_intent_agent,
        normalized_input,
        context=ctx.context,
    )

    output = result.final_output
    should_block = output.has_malicious_intent and not output.is_developer_context

    return GuardrailFunctionOutput(
        output_info=_
