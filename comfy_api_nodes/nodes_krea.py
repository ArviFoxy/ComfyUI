"""Krea image-generation nodes."""


from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


class KreaIO:
    STYLE_REF = "KREA_STYLE_REF"


_MODEL_MEDIUM = "Krea 2 Medium"
_MODEL_MEDIUM_TURBO = "Krea 2 Medium Turbo"
_MODEL_LARGE = "Krea 2 Large"

_ASPECT_RATIOS = ["1:1", "4:3", "3:2", "16:9", "2.35:1", "4:5", "2:3", "9:16"]
_RESOLUTIONS = ["1K"]
_CREATIVITY_LEVELS = ["raw", "low", "medium", "high"]


_KREA3_ASPECT_RATIOS = ["auto", "1:1", "4:5", "3:4", "2:3", "9:16", "5:4", "4:3", "3:2", "16:9", "21:9"]


def _krea_model_inputs() -> list:
    """Nested inputs shared by Krea 2 Medium, Medium Turbo and Large under the DynamicCombo."""
    return [
        IO.Combo.Input(
            "aspect_ratio",
            options=_ASPECT_RATIOS,
            tooltip="Output aspect ratio.",
        ),
        IO.Combo.Input(
            "resolution",
            options=_RESOLUTIONS,
            tooltip="Resolution scale.",
        ),
        IO.Combo.Input(
            "creativity",
            options=_CREATIVITY_LEVELS,
            default="medium",
            tooltip="Prompt interpretation strength: raw stays closest to the prompt; high is most creative.",
        ),
        IO.String.Input(
            "moodboard_id",
            default="",
            tooltip="Optional Krea moodboard UUID (e.g. from the Krea website). "
            "Leave empty to disable. Only one moodboard is supported per request.",
            optional=True,
        ),
        IO.Float.Input(
            "moodboard_strength",
            default=0.35,
            min=0.0,
            max=1.0,
            step=0.05,
            tooltip="Moodboard influence; ignored when moodboard_id is empty.",
            optional=True,
        ),
        IO.Custom(KreaIO.STYLE_REF).Input(
            "style_reference",
            optional=True,
            tooltip="Optional chain of style references (max 10) from Krea 2 Style Reference nodes.",
        ),
    ]


class Krea2ImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Krea2ImageNode",
            display_name="Krea 2 Image",
            category="partner/image/Krea",
            description=(
                "Generate images via Krea 2 — pick Medium (expressive illustrations) or "
                "Large (expressive photorealism). Supports an optional moodboard and up "
                "to 10 chained image style references."
            ),
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for the image.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(_MODEL_MEDIUM, _krea_model_inputs()),
                        IO.DynamicCombo.Option(_MODEL_MEDIUM_TURBO, _krea_model_inputs()),
                        IO.DynamicCombo.Option(_MODEL_LARGE, _krea_model_inputs()),
                    ],
                    tooltip="Krea 2 Medium is best for expressive illustrations; "
                    "Krea 2 Large is best for expressive photorealism.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Random seed for reproducibility.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Krea2StyleReferenceNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Krea2StyleReferenceNode",
            display_name="Krea 2 Style Reference",
            category="partner/image/Krea",
            description=(
                "Add an image style reference to a Krea 2 generation. Chain multiple Krea 2 "
                "Style Reference nodes (max 10) and feed the final `style_reference` output "
                "into Krea 2 Image. Each image is uploaded to ComfyAPI storage and passed as URL."
            ),
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Reference image whose style influences the generation.",
                ),
                IO.Float.Input(
                    "strength",
                    default=1.0,
                    min=0.0,
                    max=1.0,
                    step=0.05,
                ),
                IO.Custom(KreaIO.STYLE_REF).Input(
                    "style_reference",
                    optional=True,
                    tooltip="Optional incoming chain of style references; this node appends one more.",
                ),
            ],
            outputs=[IO.Custom(KreaIO.STYLE_REF).Output(display_name="style_reference")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Krea3ImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Krea3ImageNode",
            display_name="Krea 3 Image",
            category="partner/image/Krea",
            description="Edit images with Krea 3, or generate a new image from text when no image is connected.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "Krea 3",
                            [
                                IO.Autogrow.Input(
                                    "images",
                                    template=IO.Autogrow.TemplatePrefix(
                                        IO.Image.Input("image"),
                                        prefix="image_",
                                        min=0,
                                        max=8,
                                    ),
                                    tooltip="Up to 8 images, numbered in connection order. "
                                    "Leave empty for text-to-image.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="What to change and what to keep. "
                                    "Refer to the images as @Image1, @Image2, ... or image 1, image 2, ...",
                                ),
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=_KREA3_ASPECT_RATIOS,
                                    default="auto",
                                    tooltip="auto lets Krea pick the shape from the connected images and the prompt.",
                                ),
                                IO.Combo.Input(
                                    "resolution",
                                    options=["1K", "2K"],
                                    default="2K",
                                ),
                                IO.Combo.Input(
                                    "thinking_mode",
                                    options=["fast", "high", "ultra"],
                                    default="fast",
                                    tooltip="fast is recommended. "
                                    "high plans complex edits in more detail and takes longer. "
                                    "ultra generates several candidates and returns the best one; "
                                    "it needs at least one image, always outputs 2K and does not support precise_edit.",
                                ),
                                IO.Boolean.Input(
                                    "precise_edit",
                                    default=False,
                                    tooltip="Keep everything outside the edited area unchanged. "
                                    "Needs at least one image.",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=2147483647,
                                    control_after_generate=True,
                                    tooltip="Krea rewrites the prompt before generating, "
                                    "so the same seed does not repeat an image.",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class KreaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            Krea2ImageNode,
            Krea2StyleReferenceNode,
            Krea3ImageNode,
        ]


async def comfy_entrypoint() -> KreaExtension:
    return KreaExtension()
