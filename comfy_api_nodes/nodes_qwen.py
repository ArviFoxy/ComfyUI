import math

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

QWEN_IMAGE_MODELS = ["qwen-image-3.0-pro", "qwen-image-3.0"]
MAX_AREA = 6553600  # 2560*2560
EDIT_MAX_AREA = 5992704


def _size_inputs(max_area: int) -> list[IO.Int.Input]:
    side = math.isqrt(max_area)
    return [
        IO.Int.Input(
            "width",
            default=1024,
            min=256,
            max=2560,
            step=16,
            tooltip=f"The total pixel area must be between 512x512 and {side}x{side}; "
            "any aspect ratio within that area works.",
        ),
        IO.Int.Input(
            "height",
            default=1024,
            min=256,
            max=2560,
            step=16,
            tooltip=f"The total pixel area must be between 512x512 and {side}x{side}; "
            "any aspect ratio within that area works.",
        ),
    ]


def _t2i_model_option(model_id: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_id,
        [
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Prompt describing the image. Supports English and Chinese.",
            ),
            IO.String.Input(
                "negative_prompt",
                multiline=True,
                default="",
                tooltip="Negative prompt describing what to avoid.",
            ),
            *_size_inputs(MAX_AREA),
        ],
    )


def _edit_model_option(model_id: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_id,
        [
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplateNames(
                    IO.Image.Input("image"),
                    names=["image_1", "image_2", "image_3"],
                    min=1,
                ),
                tooltip="1-3 reference images. Refer to them in the prompt as @Image1, @Image2, "
                "@Image3, numbered in input order; a batched input counts once per image.",
            ),
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Editing instructions. Supports English and Chinese, "
                "and @Image1-style references to the input images.",
            ),
            IO.String.Input(
                "negative_prompt",
                multiline=True,
                default="",
                tooltip="Negative prompt describing what to avoid.",
            ),
        ],
    )


class QwenImageTextToImageApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QwenImageTextToImageApi",
            display_name="Qwen Image 3 Text to Image",
            category="partner/image/Qwen",
            description="Generates images from a text prompt using the Qwen-Image 3.0 models.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_t2i_model_option(model_id) for model_id in QWEN_IMAGE_MODELS],
                    tooltip="Model to use.",
                ),
                IO.Int.Input(
                    "n",
                    default=1,
                    min=1,
                    max=6,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Number of images to generate, returned as a batch.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                ),
                IO.Boolean.Input(
                    "prompt_extend",
                    default=True,
                    tooltip="Whether to enhance the prompt with AI assistance.",
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AI-generated watermark to the result.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QwenImageEditApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QwenImageEditApi",
            display_name="Qwen Image 3 Edit",
            category="partner/image/Qwen",
            description="Edits or combines up to 3 reference images guided by a text prompt "
            "using the Qwen-Image 3.0 models.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_edit_model_option(model_id) for model_id in QWEN_IMAGE_MODELS],
                    tooltip="Model to use.",
                ),
                IO.DynamicCombo.Input(
                    "size",
                    options=[
                        IO.DynamicCombo.Option("match input", []),
                        IO.DynamicCombo.Option("auto", []),
                        IO.DynamicCombo.Option("custom", _size_inputs(EDIT_MAX_AREA)),
                    ],
                    tooltip="Output resolution. 'match input' reuses the first reference image's size, "
                    "'auto' lets the model pick a size with the same aspect ratio, "
                    "'custom' sets an explicit width and height.",
                ),
                IO.Int.Input(
                    "n",
                    default=1,
                    min=1,
                    max=6,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Number of images to generate, returned as a batch.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                ),
                IO.Boolean.Input(
                    "prompt_extend",
                    default=True,
                    tooltip="Whether to enhance the prompt with AI assistance.",
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AI-generated watermark to the result.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QwenApiExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            QwenImageTextToImageApi,
            QwenImageEditApi,
        ]


async def comfy_entrypoint() -> QwenApiExtension:
    return QwenApiExtension()
