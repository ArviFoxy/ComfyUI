from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

HY_MODELS = {"Hy4": "hy4"}
HY_MAX_IMAGES = 20


def _hy_model_option(label: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        label,
        [
            IO.String.Input("prompt", multiline=True, default=""),
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplateNames(
                    IO.Image.Input("image"),
                    names=[f"image_{i}" for i in range(1, HY_MAX_IMAGES + 1)],
                    min=0,
                ),
                optional=True,
                tooltip=f"Up to {HY_MAX_IMAGES} images. Each image in a batch counts.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=2147483647,
                control_after_generate=True,
                tooltip="Seed controls whether the node should re-run; "
                "results are non-deterministic regardless of seed.",
            ),
            IO.String.Input(
                "system_prompt",
                multiline=True,
                default="",
                optional=True,
                advanced=True,
                tooltip="Foundational instructions that dictate the model's behavior.",
            ),
            IO.Boolean.Input(
                "reasoning",
                default=False,
                advanced=True,
                tooltip="The model thinks before answering. Answers take longer and use more tokens, "
                "and very hard tasks can time out.",
            ),
            IO.Float.Input(
                "temperature",
                default=1.0,
                min=0.0,
                max=1.4,
                step=0.01,
                advanced=True,
                tooltip="Controls randomness. Results still vary at 0.",
            ),
            IO.Int.Input(
                "max_tokens",
                default=32000,
                min=1,
                max=64000,
                advanced=True,
                tooltip="Maximum number of tokens to generate, including reasoning tokens when reasoning is on. "
                "Very long answers can time out.",
            ),
        ],
    )


class TencentHyNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TencentHyNode",
            display_name="Tencent HY",
            category="partner/text/Tencent",
            essentials_category="Text Generation",
            search_aliases=["HY4"],
            description="Generate text responses with Tencent's Hy4 model. "
            "Provide a text prompt and optionally one or more images for context.",
            inputs=[
                IO.DynamicCombo.Input("model", options=[_hy_model_option(label) for label in HY_MODELS]),
            ],
            outputs=[IO.String.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TencentHyExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [TencentHyNode]


async def comfy_entrypoint() -> TencentHyExtension:
    return TencentHyExtension()
