"""API Nodes for Anthropic Claude (Messages API). See: https://docs.anthropic.com/en/api/messages"""

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

CLAUDE_MAX_IMAGES = 20

CLAUDE_MODELS: dict[str, str] = {
    "Opus 5.5": "claude-opus-5-5",
    "Opus 5": "claude-opus-5",
    "Opus 4.8": "claude-opus-4-8",
    "Fable 5.2": "claude-fable-5-2",
    "Fable 5.1": "claude-fable-5-1",
    "Fable 5": "claude-fable-5",
    "Sonnet 5.5": "claude-sonnet-5-5",
    "Sonnet 5": "claude-sonnet-5",
    "Opus 4.7": "claude-opus-4-7",
    "Opus 4.6": "claude-opus-4-6",
    "Sonnet 4.6": "claude-sonnet-4-6",
    "Haiku 4.5": "claude-haiku-4-5-20251001",
}

_THINKING_UNSUPPORTED = {"Haiku 4.5"}
_ALWAYS_THINKING_MODELS = {"Opus 5.5", "Opus 5", "Fable 5.2", "Fable 5.1", "Fable 5"}
_XHIGH_EFFORT_MODELS = {"Opus 5.5", "Opus 5", "Opus 4.8", "Fable 5.2", "Fable 5.1", "Fable 5", "Sonnet 5.5", "Sonnet 5", "Opus 4.7"}
_MAX_EFFORT_MODELS = _XHIGH_EFFORT_MODELS | {"Opus 4.6", "Sonnet 4.6"}
_NO_TEMPERATURE_MODELS = {"Opus 5.5", "Opus 5", "Opus 4.8", "Fable 5.2", "Fable 5.1", "Fable 5", "Sonnet 5.5", "Sonnet 5"}
_MAX_TOKENS_MIN = {"Opus 5.5": 1024, "Sonnet 5.5": 1024, "Fable 5.2": 8192}
_REASONING_EFFORTS = ["off", "low", "medium", "high"]


def _reasoning_effort_options(model_label: str) -> list[str]:
    options = list(_REASONING_EFFORTS)
    if model_label in _ALWAYS_THINKING_MODELS:
        options.remove("off")
    if model_label in _XHIGH_EFFORT_MODELS:
        options.append("xhigh")
    if model_label in _MAX_EFFORT_MODELS:
        options.append("max")
    return options


def _claude_model_inputs(model_label: str):
    inputs: list = [
        IO.Int.Input(
            "max_tokens",
            default=32768,
            min=_MAX_TOKENS_MIN.get(model_label, 4096),
            max=64000,
            tooltip="Maximum number of tokens to generate (includes reasoning tokens when enabled).",
            advanced=True,
        ),
    ]
    if model_label not in _NO_TEMPERATURE_MODELS:
        inputs.append(
            IO.Float.Input(
                "temperature",
                default=1.0,
                min=0.0,
                max=1.0,
                step=0.01,
                tooltip=(
                    "Controls randomness. 0.0 is deterministic, 1.0 is most random. "
                    "Ignored for Opus 4.7 and any model when reasoning_effort is set."
                ),
                advanced=True,
            )
        )
    if model_label in _ALWAYS_THINKING_MODELS:
        inputs.append(
            IO.Combo.Input(
                "reasoning_effort",
                options=_reasoning_effort_options(model_label),
                default="high",
                tooltip="Extended thinking effort. Reasoning is always enabled for this model.",
                advanced=True,
            )
        )
    elif model_label not in _THINKING_UNSUPPORTED:
        inputs.append(
            IO.Combo.Input(
                "reasoning_effort",
                options=_reasoning_effort_options(model_label),
                default="off",
                tooltip="Extended thinking effort. 'off' disables reasoning.",
                advanced=True,
            )
        )
    return inputs


class ClaudeNode(IO.ComfyNode):
    """Generate text responses from an Anthropic Claude model."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ClaudeNode",
            display_name="Anthropic Claude",
            category="partner/text/Anthropic",
            essentials_category="Text Generation",
            description="Generate text responses with Anthropic's Claude models. "
            "Provide a text prompt and optionally one or more images for multimodal context.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text input to the model.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(label, _claude_model_inputs(label))
                        for label in CLAUDE_MODELS
                    ],
                    tooltip="The Claude model used to generate the response.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("image"),
                        names=[f"image_{i}" for i in range(1, CLAUDE_MAX_IMAGES + 1)],
                        min=0,
                    ),
                    tooltip=f"Optional image(s) to use as context for the model. Up to {CLAUDE_MAX_IMAGES} images.",
                ),
                IO.String.Input(
                    "system_prompt",
                    multiline=True,
                    default="",
                    optional=True,
                    advanced=True,
                    tooltip="Foundational instructions that dictate the model's behavior.",
                ),
            ],
            outputs=[IO.String.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class AnthropicExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [ClaudeNode]


async def comfy_entrypoint() -> AnthropicExtension:
    return AnthropicExtension()
