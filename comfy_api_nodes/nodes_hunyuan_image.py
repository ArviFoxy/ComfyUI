from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

HUNYUAN_IMAGE_MODELS = {"hy-image-3.5-preview": "hy-image-v3.5-preview"}
MAX_INPUT_IMAGES = 5
ASPECT_RATIOS = ["1:1", "3:2", "2:3", "4:3", "3:4", "16:9", "9:16", "21:9", "9:21"]
RESOLUTIONS = {"1K": 1048576, "2K": 4194304, "4K": 16777216}
REFERENCE_DETAIL = {"standard": 1048576, "high": 4194304}


def _size_inputs(auto_tooltip: str) -> list[IO.Input]:
    custom_tooltip = (
        "Used only when resolution is 'custom'. Must be a multiple of 16; the total pixel area can be up to "
        "4096x4096. Any aspect ratio works; beyond about 6:1 the model starts repeating the subject."
    )
    return [
        IO.Combo.Input(
            "aspect_ratio",
            options=["auto", *ASPECT_RATIOS],
            tooltip=f"Aspect ratio of the output. 'auto': {auto_tooltip} Ignored when resolution is 'custom'.",
        ),
        IO.Combo.Input(
            "resolution",
            options=[*RESOLUTIONS, "custom"],
            default="2K",
            tooltip="Pixel area of the output: 1K is about 1024x1024, 2K is about 2048x2048, 4K is about 4096x4096. "
            "Anything above 2K is rendered at 2K and upscaled by the model. "
            "'custom': use the width and height below instead of an aspect ratio and a preset area.",
        ),
        IO.Int.Input("width", default=2048, min=256, max=8192, step=16, tooltip=custom_tooltip),
        IO.Int.Input("height", default=2048, min=256, max=8192, step=16, tooltip=custom_tooltip),
    ]


def _seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        step=1,
        display_mode=IO.NumberDisplay.number,
        control_after_generate=True,
        tooltip="Seed to use for generation; results still vary between runs with the same seed.",
    )


def _watermark_input() -> IO.Boolean.Input:
    return IO.Boolean.Input(
        "watermark",
        default=False,
        advanced=True,
        tooltip="Whether to add an AI-generated watermark to the result.",
    )


def _t2i_model_option(model_name: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_name,
        [
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Prompt describing the image. The model rewrites and expands it before rendering.",
            ),
            *_size_inputs("the model picks the aspect ratio from the prompt; not available at 4K."),
            _seed_input(),
            _watermark_input(),
        ],
    )


def _edit_model_option(model_name: str) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        model_name,
        [
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplateNames(
                    IO.Image.Input("image"),
                    names=[f"image_{i}" for i in range(1, MAX_INPUT_IMAGES + 1)],
                    min=1,
                ),
                tooltip=f"1-{MAX_INPUT_IMAGES} reference images to edit or combine. Refer to them in the prompt "
                "as @Image1, @Image2, ..., numbered in input order; a batched input counts once per image.",
            ),
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Editing instructions. Supports @Image1-style references to the input images.",
            ),
            *_size_inputs("the output follows the aspect ratio of the first reference image."),
            _seed_input(),
            IO.Combo.Input(
                "reference_detail",
                options=list(REFERENCE_DETAIL),
                advanced=True,
                tooltip="How much detail of the reference images the model sees: 'standard' is up to 1024x1024 "
                "pixels per image, 'high' is up to 2048x2048 and preserves small text and fine detail "
                "better, but takes longer.",
            ),
            _watermark_input(),
        ],
    )


class HunyuanImageTextToImageApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="HunyuanImageTextToImageApi",
            display_name="Tencent HY Image: Text to Image",
            category="partner/image/Tencent",
            description="Generates images from a text prompt using Tencent's Hunyuan Image model.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_t2i_model_option(model_name) for model_name in HUNYUAN_IMAGE_MODELS],
                    tooltip="Model to use.",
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


class HunyuanImageEditApi(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="HunyuanImageEditApi",
            display_name="Tencent HY Image: Edit",
            category="partner/image/Tencent",
            description=f"Edits or combines up to {MAX_INPUT_IMAGES} reference images guided by a text prompt "
            "using Tencent's Hunyuan Image model.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_edit_model_option(model_name) for model_name in HUNYUAN_IMAGE_MODELS],
                    tooltip="Model to use.",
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


class HunyuanImageExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            HunyuanImageTextToImageApi,
            HunyuanImageEditApi,
        ]


async def comfy_entrypoint() -> HunyuanImageExtension:
    return HunyuanImageExtension()
