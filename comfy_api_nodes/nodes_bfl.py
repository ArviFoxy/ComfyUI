import json

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.util import (
    validate_aspect_ratio_string,
    validate_string,
)


class FluxProUltraImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxProUltraImageNode",
            display_name="Flux 1.1 [pro] Ultra Image",
            category="partner/image/BFL",
            description="Generates images using Flux Pro 1.1 Ultra via api based on prompt and resolution.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation",
                ),
                IO.Boolean.Input(
                    "prompt_upsampling",
                    default=False,
                    tooltip="Whether to perform upsampling on the prompt. "
                    "If active, automatically modifies the prompt for more creative generation, "
                    "but results are nondeterministic (same seed will not produce exactly the same result).",
                    advanced=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
                IO.String.Input(
                    "aspect_ratio",
                    default="16:9",
                    tooltip="Aspect ratio of image; must be between 1:4 and 4:1.",
                ),
                IO.Boolean.Input(
                    "raw",
                    default=False,
                    tooltip="When True, generate less processed, more natural-looking images.",
                ),
                IO.Image.Input(
                    "image_prompt",
                    optional=True,
                ),
                IO.Float.Input(
                    "image_prompt_strength",
                    default=0.1,
                    min=0.0,
                    max=1.0,
                    step=0.01,
                    tooltip="Blend between the prompt and the image prompt.",
                    optional=True,
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def validate_inputs(cls, aspect_ratio: str):
        validate_aspect_ratio_string(aspect_ratio, (1, 4), (4, 1))
        return True

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxKontextProImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id=cls.NODE_ID,
            display_name=cls.DISPLAY_NAME,
            category="partner/image/BFL",
            description="Edits images using Flux.1 Kontext [pro] via api based on prompt and aspect ratio.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation - specify what and how to edit.",
                ),
                IO.String.Input(
                    "aspect_ratio",
                    default="16:9",
                    tooltip="Aspect ratio of image; must be between 1:4 and 4:1.",
                ),
                IO.Float.Input(
                    "guidance",
                    default=3.0,
                    min=0.1,
                    max=99.0,
                    step=0.1,
                    tooltip="Guidance strength for the image generation process",
                ),
                IO.Int.Input(
                    "steps",
                    default=50,
                    min=1,
                    max=150,
                    tooltip="Number of steps for the image generation process",
                ),
                IO.Int.Input(
                    "seed",
                    default=1234,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
                IO.Boolean.Input(
                    "prompt_upsampling",
                    default=False,
                    tooltip="Whether to perform upsampling on the prompt. If active, automatically modifies the prompt for more creative generation, but results are nondeterministic (same seed will not produce exactly the same result).",
                    advanced=True,
                ),
                IO.Image.Input(
                    "input_image",
                    optional=True,
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    MODEL = "bfl/flux-kontext-pro"
    NODE_ID = "FluxKontextProImageNode"
    DISPLAY_NAME = "Flux.1 Kontext [pro] Image"

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxKontextMaxImageNode(FluxKontextProImageNode):

    DESCRIPTION = "Edits images using Flux.1 Kontext [max] via api based on prompt and aspect ratio."
    MODEL = "bfl/flux-kontext-max"
    NODE_ID = "FluxKontextMaxImageNode"
    DISPLAY_NAME = "Flux.1 Kontext [max] Image"


class FluxProExpandNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxProExpandNode",
            display_name="Flux.1 Expand Image",
            category="partner/image/BFL",
            description="Outpaints image based on prompt.",
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation",
                ),
                IO.Boolean.Input(
                    "prompt_upsampling",
                    default=False,
                    tooltip="Whether to perform upsampling on the prompt. "
                    "If active, automatically modifies the prompt for more creative generation, "
                    "but results are nondeterministic (same seed will not produce exactly the same result).",
                    advanced=True,
                ),
                IO.Int.Input(
                    "top",
                    default=0,
                    min=0,
                    max=2048,
                    tooltip="Number of pixels to expand at the top of the image",
                ),
                IO.Int.Input(
                    "bottom",
                    default=0,
                    min=0,
                    max=2048,
                    tooltip="Number of pixels to expand at the bottom of the image",
                ),
                IO.Int.Input(
                    "left",
                    default=0,
                    min=0,
                    max=2048,
                    tooltip="Number of pixels to expand at the left of the image",
                ),
                IO.Int.Input(
                    "right",
                    default=0,
                    min=0,
                    max=2048,
                    tooltip="Number of pixels to expand at the right of the image",
                ),
                IO.Float.Input(
                    "guidance",
                    default=60,
                    min=1.5,
                    max=100,
                    tooltip="Guidance strength for the image generation process",
                ),
                IO.Int.Input(
                    "steps",
                    default=50,
                    min=15,
                    max=50,
                    tooltip="Number of steps for the image generation process",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxProFillNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxProFillNode",
            display_name="Flux.1 Fill Image",
            category="partner/image/BFL",
            description="Inpaints image based on mask and prompt.",
            inputs=[
                IO.Image.Input("image"),
                IO.Mask.Input("mask"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation",
                ),
                IO.Boolean.Input(
                    "prompt_upsampling",
                    default=False,
                    tooltip="Whether to perform upsampling on the prompt. "
                    "If active, automatically modifies the prompt for more creative generation, "
                    "but results are nondeterministic (same seed will not produce exactly the same result).",
                    advanced=True,
                ),
                IO.Float.Input(
                    "guidance",
                    default=60,
                    min=1.5,
                    max=100,
                    tooltip="Guidance strength for the image generation process",
                ),
                IO.Int.Input(
                    "steps",
                    default=50,
                    min=15,
                    max=50,
                    tooltip="Number of steps for the image generation process",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxEraseNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxEraseNode",
            display_name="Flux Erase Image",
            category="partner/image/BFL",
            description="Removes the masked object from an image and reconstructs the background. "
            "Paint the mask over what you want to erase.",
            inputs=[
                IO.Image.Input("image"),
                IO.Mask.Input("mask", tooltip="White areas are removed; black areas are preserved."),
                IO.Int.Input(
                    "dilate_pixels",
                    default=10,
                    min=0,
                    max=25,
                    tooltip="Expands the mask boundaries to ensure clean coverage of the object's edges.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                    optional=True,
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxVTONode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxVTONode",
            display_name="Flux Virtual Try-On",
            category="partner/image/BFL",
            description="Virtual try-on: dresses the person in the provided garment.",
            inputs=[
                IO.Image.Input("person", tooltip="Image of the person to dress."),
                IO.Image.Input("garment", tooltip="Image of the garment to apply."),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional natural-language styling instruction (e.g. how the garment should fit).",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux2ProImageNode(IO.ComfyNode):

    NODE_ID = "Flux2ProImageNode"
    DISPLAY_NAME = "Flux.2 [pro] Image"
    MODEL = "bfl/flux-2-pro"
    PRICE_BADGE_EXPR = """
    (
      $MP := 1024 * 1024;
      $outMP := $max([1, $floor(((widgets.width * widgets.height) + $MP - 1) / $MP)]);
      $outputCost := 0.03 + 0.015 * ($outMP - 1);
      inputs.images.connected
        ? {
            "type":"range_usd",
            "min_usd": $outputCost + 0.015,
            "max_usd": $outputCost + 0.12,
            "format": { "approximate": true }
          }
        : {"type":"usd","usd": $outputCost}
    )
    """

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id=cls.NODE_ID,
            display_name=cls.DISPLAY_NAME,
            category="partner/image/BFL",
            description="Generates images synchronously based on prompt and resolution.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation or edit",
                ),
                IO.Int.Input(
                    "width",
                    default=1024,
                    min=256,
                    max=2048,
                    step=32,
                ),
                IO.Int.Input(
                    "height",
                    default=768,
                    min=256,
                    max=2048,
                    step=32,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
                IO.Boolean.Input(
                    "prompt_upsampling",
                    default=True,
                    tooltip="Whether to perform upsampling on the prompt. "
                    "If active, automatically modifies the prompt for more creative generation.",
                    advanced=True,
                ),
                IO.Image.Input("images", optional=True, tooltip="Up to 9 images to be used as references."),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux2MaxImageNode(Flux2ProImageNode):

    NODE_ID = "Flux2MaxImageNode"
    DISPLAY_NAME = "Flux.2 [max] Image"
    MODEL = "bfl/flux-2-max"
    PRICE_BADGE_EXPR = """
    (
      $MP := 1024 * 1024;
      $outMP := $max([1, $floor(((widgets.width * widgets.height) + $MP - 1) / $MP)]);
      $outputCost := 0.07 + 0.03 * ($outMP - 1);

      inputs.images.connected
        ? {
            "type":"range_usd",
            "min_usd": $outputCost + 0.03,
            "max_usd": $outputCost + 0.24,
            "format": { "approximate": true }
          }
        : {"type":"usd","usd": $outputCost}
    )
    """


def _flux2_model_inputs():
    return [
        IO.Int.Input(
            "width",
            default=1024,
            min=256,
            max=2048,
            step=32,
        ),
        IO.Int.Input(
            "height",
            default=768,
            min=256,
            max=2048,
            step=32,
        ),
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, 9)],
                min=0,
            ),
            tooltip="Optional reference image(s) for image-to-image generation. Up to 8 images.",
        ),
    ]


class Flux2ImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux2ImageNode",
            display_name="Flux.2 Image",
            category="partner/image/BFL",
            description="Generate images via Flux.2 [pro] or Flux.2 [max] from a prompt and optional reference images.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation or edit",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("Flux.2 [pro]", _flux2_model_inputs()),
                        IO.DynamicCombo.Option("Flux.2 [max]", _flux2_model_inputs()),
                    ],
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX3_ASPECT_RATIOS = ["auto", "21:9", "2:1", "16:9", "4:3", "1:1", "3:4", "9:16"]
_FLUX3_MIN_DURATION = 5
_FLUX3_MAX_DURATION = 20
_FLUX3_MAX_CONTINUATION_DURATION = 15
_FLUX3_DURATIONS = ["auto"] + [str(i) for i in range(_FLUX3_MIN_DURATION, _FLUX3_MAX_DURATION + 1)]
_FLUX3_RESOLUTIONS = {"720p": "hd", "1080p": "fhd", "1440p": "qhd", "2160p": "uhd"}
_FLUX3_MAX_IMAGES = 10


class Flux3VideoNodeBase(IO.ComfyNode):
    """Shared widgets, request plumbing and polling for the FLUX 3 generation modes."""

    RATES: dict[str, float]
    DURATIONS = _FLUX3_DURATIONS

    @classmethod
    def common_inputs(cls) -> list:
        return [
            IO.Combo.Input(
                "aspect_ratio",
                options=_FLUX3_ASPECT_RATIOS,
                default="auto",
                tooltip="Output aspect ratio. 'auto' picks one from the prompt and inputs.",
            ),
            IO.Combo.Input(
                "duration",
                options=cls.DURATIONS,
                default="auto",
                tooltip="Clip length in seconds. 'auto' fits the length to the content.",
            ),
            IO.Combo.Input(
                "resolution",
                options=list(_FLUX3_RESOLUTIONS),
                default="720p",
                tooltip="Output resolution.",
            ),
            IO.Boolean.Input(
                "generate_audio",
                default=True,
                tooltip="Generate synchronized audio (ambient, speech, effects). "
                "Off produces a video with no audio track.",
            ),
            IO.Int.Input(
                "safety_tolerance",
                default=2,
                min=0,
                max=4,
                advanced=True,
                tooltip="Moderation tolerance, 0 is the strictest. Requests that send images or "
                "video are capped at 2 whatever you set here.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=0xFFFFFFFF,
                control_after_generate=True,
                tooltip="Seed to determine if node should re-run; FLUX 3 picks its own seed, so "
                "actual results are nondeterministic regardless of this value.",
            ),
        ]

    @classmethod
    def common_fields(
        cls,
        prompt: str,
        aspect_ratio: str,
        duration: str,
        resolution: str,
        generate_audio: bool,
        safety_tolerance: int,
    ) -> dict:
        validate_string(prompt, field_name="prompt", min_length=1)
        return {
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "duration": duration if duration == "auto" else int(duration),
            "resolution": _FLUX3_RESOLUTIONS[resolution],
            "generate_audio": generate_audio,
            "safety_tolerance": safety_tolerance,
        }

    @classmethod
    def price_badge(cls) -> IO.PriceBadge:
        return IO.PriceBadge(
            depends_on=IO.PriceBadgeDepends(widgets=["resolution", "duration"]),
            expr=f"""
                (
                  $rate := $lookup({json.dumps(cls.RATES)}, widgets.resolution);
                  $type(widgets.duration) = "string" and widgets.duration != "auto"
                    ? {{"type":"usd","usd": $rate * $number(widgets.duration)}}
                    : {{"type":"usd","usd": $rate, "format": {{"suffix": "/second"}}}}
                )
                """,
        )


class Flux3TextToVideoNode(Flux3VideoNodeBase):
    RATES = {"720p": 0.2431, "1080p": 0.4147, "1440p": 0.572, "2160p": 1.144}

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3TextToVideoNode",
            display_name="Flux 3 Text to Video",
            category="partner/video/BFL",
            description="Generates a video with synchronized audio from a text prompt via FLUX 3.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What you want, in plain language; the prompt is interpreted and expanded "
                    "before generation. Describe ambient sound, music and speech separately for layered audio.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux3ImageToVideoNode(Flux3VideoNodeBase):
    RATES = {"720p": 0.2431, "1080p": 0.4147, "1440p": 0.572, "2160p": 1.144}

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3ImageToVideoNode",
            display_name="Flux 3 Image to Video",
            category="partner/video/BFL",
            description="Animates 1 to 10 images with FLUX 3. Each image becomes a frame of the clip: "
            "one image opens it, two morph from the first to the second, and more are spread across it "
            "or pinned to times you choose.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="How the scene should move and sound; the prompt is interpreted and "
                    "expanded before generation.",
                ),
                IO.Autogrow.Input(
                    "keyframes",
                    template=IO.Autogrow.TemplatePrefix(
                        IO.Image.Input("image", tooltip="Keyframe image."),
                        prefix="image_",
                        min=1,
                        max=_FLUX3_MAX_IMAGES,
                    ),
                    tooltip="1 to 10 images, in playback order. Minimum 256x256 pixels each.",
                ),
                IO.DynamicCombo.Input(
                    "placement",
                    options=[
                        IO.DynamicCombo.Option("spread across the clip", []),
                        IO.DynamicCombo.Option(
                            "at times",
                            [
                                IO.String.Input(
                                    "times",
                                    default="0",
                                    tooltip="One time in seconds per image, comma-separated and "
                                    "increasing, e.g. '0, 2.5, 5'.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="'spread across the clip' lets FLUX 3 place the images (one opens the clip, "
                    "two become its start and end); 'at times' pins every image to a second you choose.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux3VideoContinuationNode(Flux3VideoNodeBase):
    RATES = {"720p": 0.5863, "1080p": 0.7579, "1440p": 0.9295, "2160p": 1.3585}
    DURATIONS = ["auto"] + [str(i) for i in range(_FLUX3_MIN_DURATION, _FLUX3_MAX_CONTINUATION_DURATION + 1)]

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3VideoContinuationNode",
            display_name="Flux 3 Video Continuation",
            category="partner/video/BFL",
            description="Continues a video with FLUX 3: the new clip carries on from the final frames "
            "of the one you provide.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="The clip to continue. Clips over 3840x2160 pixels in area are downscaled to fit.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What the continuation should show; the prompt is interpreted and expanded "
                    "before generation.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX31_VIDEO_ASPECT_RATIOS = _FLUX3_ASPECT_RATIOS + ["9:21"]
_FLUX31_VIDEO_DURATIONS = [str(i) for i in range(5, 21)]
_FLUX31_VIDEO_MAX_PROMPT_LENGTH = 32768
_FLUX31_VIDEO_MAX_REFERENCES = 8
_FLUX31_VIDEO_PROMO_25_FROM = "2026-12-23T00:00:00.000Z"
_FLUX31_VIDEO_LIST_FROM = "2027-01-06T00:00:00.000Z"
_FLUX31_VIDEO_RATES = {
    "promo50": {
        "fast": {"720p": 0.0715, "1080p": 0.143, "1440p": 0.1859, "2160p": 0.27885},
        "quality": {"720p": 0.0858, "1080p": 0.1573, "1440p": 0.2002, "2160p": 0.29315},
    },
    "promo25": {
        "fast": {"720p": 0.10725, "1080p": 0.2145, "1440p": 0.27885, "2160p": 0.418275},
        "quality": {"720p": 0.1287, "1080p": 0.23595, "1440p": 0.3003, "2160p": 0.439725},
    },
    "list": {
        "fast": {"720p": 0.143, "1080p": 0.286, "1440p": 0.3718, "2160p": 0.5577},
        "quality": {"720p": 0.1716, "1080p": 0.3146, "1440p": 0.4004, "2160p": 0.5863},
    },
}
_FLUX31_VIDEO_REFERENCE_RATES = {
    "promo50": {
        "fast": {"720p": 0.07865, "1080p": 0.15015, "1440p": 0.2002, "2160p": 0.3003},
        "quality": {"720p": 0.09295, "1080p": 0.16445, "1440p": 0.2145, "2160p": 0.3146},
    },
    "promo25": {
        "fast": {"720p": 0.117975, "1080p": 0.225225, "1440p": 0.3003, "2160p": 0.45045},
        "quality": {"720p": 0.139425, "1080p": 0.246675, "1440p": 0.32175, "2160p": 0.4719},
    },
    "list": {
        "fast": {"720p": 0.1573, "1080p": 0.3003, "1440p": 0.4004, "2160p": 0.6006},
        "quality": {"720p": 0.1859, "1080p": 0.3289, "1440p": 0.429, "2160p": 0.6292},
    },
}


class Flux31VideoNodeBase(IO.ComfyNode):
    RATES: dict[str, dict[str, float]]

    @classmethod
    def common_inputs(cls) -> list:
        return [
            IO.Combo.Input(
                "mode",
                options=["fast", "quality"],
                default="quality",
                tooltip="'quality' gives the best result, especially with references; 'fast' returns "
                "sooner and costs less per second.",
            ),
            IO.Combo.Input(
                "aspect_ratio",
                options=_FLUX31_VIDEO_ASPECT_RATIOS,
                default="auto",
                tooltip="Output aspect ratio. 'auto' is chosen from the prompt and any inputs.",
            ),
            IO.Combo.Input(
                "duration",
                options=_FLUX31_VIDEO_DURATIONS,
                default="5",
                tooltip="Clip length in seconds.",
            ),
            IO.Combo.Input(
                "resolution",
                options=list(_FLUX3_RESOLUTIONS),
                default="720p",
                tooltip="Output resolution. Sizes are multiples of 32, so 720p at 16:9 is 1280x704.",
            ),
            IO.Int.Input(
                "safety_tolerance",
                default=4,
                min=0,
                max=4,
                advanced=True,
                tooltip="Moderation tolerance, 0 is the strictest.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=0xFFFFFFFF,
                control_after_generate=True,
                tooltip="Seed to determine if node should re-run; FLUX picks its own seed, so "
                "actual results are nondeterministic regardless of this value.",
            ),
        ]

    @classmethod
    def common_fields(
        cls,
        prompt: str,
        mode: str,
        aspect_ratio: str,
        duration: str,
        resolution: str,
        safety_tolerance: int,
    ) -> dict:
        validate_string(prompt, field_name="prompt", min_length=1, max_length=_FLUX31_VIDEO_MAX_PROMPT_LENGTH)
        return {
            "prompt": prompt,
            "mode": mode,
            "aspect_ratio": aspect_ratio,
            "duration": int(duration),
            "resolution": _FLUX3_RESOLUTIONS[resolution],
            "safety_tolerance": safety_tolerance,
        }

    @classmethod
    def price_badge(cls) -> IO.PriceBadge:
        return IO.PriceBadge(
            depends_on=IO.PriceBadgeDepends(widgets=["mode", "resolution", "duration"]),
            expr=f"""
                (
                  $phase := $now() < "{_FLUX31_VIDEO_PROMO_25_FROM}" ? "promo50"
                    : $now() < "{_FLUX31_VIDEO_LIST_FROM}" ? "promo25" : "list";
                  $tier := $lookup({json.dumps(cls.RATES)}, $phase);
                  $rate := $lookup($lookup($tier, widgets.mode), widgets.resolution);
                  {{"type":"usd","usd": $rate * $number(widgets.duration)}}
                )
                """,
        )


class Flux31TextToVideoNode(Flux31VideoNodeBase):
    RATES = _FLUX31_VIDEO_RATES

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux31TextToVideoNode",
            display_name="Flux 3.1 Text to Video",
            category="partner/video/BFL",
            description="Generates a video with synchronized audio from a text prompt via FLUX 3.1.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What you want, in plain language; the prompt is interpreted and expanded "
                    "before generation. Describe ambient sound, music and speech separately for layered audio.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux31ImageToVideoNode(Flux31VideoNodeBase):
    RATES = _FLUX31_VIDEO_RATES

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux31ImageToVideoNode",
            display_name="Flux 3.1 Image to Video",
            category="partner/video/BFL",
            description="Animates an image with FLUX 3.1: it becomes the opening frame of a clip with "
            "synchronized audio.",
            inputs=[
                IO.Image.Input("start_frame", tooltip="The opening frame of the clip."),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="How the scene should move and sound; the prompt is interpreted and "
                    "expanded before generation.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux31ReferenceToVideoNode(Flux31VideoNodeBase):
    RATES = _FLUX31_VIDEO_REFERENCE_RATES

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux31ReferenceToVideoNode",
            display_name="Flux 3.1 Reference to Video",
            category="partner/video/BFL",
            description="Generates a video with synchronized audio from 1 to 8 references via FLUX 3.1: "
            "images carry subjects and settings, a clip lends its motion or is edited in place, and "
            "audio becomes the score or the voice. Refer to them in the prompt as @Image1, @Video1 "
            "and @Audio1.",
            inputs=[
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("image"),
                        names=[f"image_{i}" for i in range(1, _FLUX31_VIDEO_MAX_REFERENCES + 1)],
                        min=0,
                    ),
                    tooltip="Reference images, addressed in the prompt as @Image1, @Image2 and so on.",
                ),
                IO.Autogrow.Input(
                    "videos",
                    template=IO.Autogrow.TemplateNames(
                        IO.Video.Input("video"),
                        names=[f"video_{i}" for i in range(1, _FLUX31_VIDEO_MAX_REFERENCES + 1)],
                        min=0,
                    ),
                    tooltip="Reference clips, addressed as @Video1, @Video2 and so on. Only the first "
                    "20 seconds of each are used.",
                ),
                IO.Autogrow.Input(
                    "audios",
                    template=IO.Autogrow.TemplateNames(
                        IO.Audio.Input("audio"),
                        names=[f"audio_{i}" for i in range(1, _FLUX31_VIDEO_MAX_REFERENCES + 1)],
                        min=0,
                    ),
                    tooltip="Reference audio of up to 60 seconds each, addressed as @Audio1, @Audio2 "
                    "and so on.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What the clip should show and sound like, and what each reference is for; "
                    "address them as @Image1, @Video1 and @Audio1. To edit a clip, connect it as a "
                    "video and say what changes and what stays.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX_VIDEO_UPSCALE_MODES = {"creative": 1, "precise": 0}
_FLUX_VIDEO_UPSCALE_TARGETS = {"2K": (2560, 1440), "4K": (3840, 2160), "1080p": (1920, 1080)}


class FluxVideoUpscaleNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxVideoUpscaleNode",
            display_name="Flux Video Upscale (Legacy)",
            category="partner/video/BFL",
            description="Upscales a video 1.5 to 3 times with FLUX super-resolution, either preserving "
            "the source precisely or creatively enhancing its detail.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Source clip of 1 to 20 seconds with an aspect ratio between 1:4 and 4:1. "
                    "The output is rendered at 24 fps and capped at about 14.4 megapixels per frame.",
                ),
                IO.Float.Input(
                    "upscale_factor",
                    default=2.0,
                    min=1.5,
                    max=3.0,
                    step=0.1,
                    tooltip="Output size relative to the source. Very large sources are upscaled by "
                    "less than the requested factor because of the per-frame cap.",
                ),
                IO.Combo.Input(
                    "mode",
                    options=list(_FLUX_VIDEO_UPSCALE_MODES),
                    default="creative",
                    tooltip="'creative' restores and invents fine detail, best for generated footage, "
                    "textures and scenery. 'precise' sharpens the source without changing it, "
                    "for faces, products and real footage.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional description of the clip that steers the enhanced detail. "
                    "Leave empty for a neutral upscale.",
                ),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=True,
                    tooltip="Automatically downscale sources larger than 2560x1440 pixels in area to fit "
                    "the input limit. Aspect ratio is preserved; smaller videos are untouched.",
                ),
                IO.Int.Input(
                    "safety_tolerance",
                    default=2,
                    min=0,
                    max=4,
                    advanced=True,
                    tooltip="Moderation tolerance, 0 is the strictest.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; FLUX picks its own seed, so "
                    "actual results are nondeterministic regardless of this value.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxVideoUpscaleNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxVideoUpscaleNodeV2",
            display_name="Flux Video Upscale",
            category="partner/video/BFL",
            description="Upscales a video to 1080p, 2K or 4K, or 1.5 to 3 times, with FLUX super-resolution, "
            "either preserving the source precisely or creatively enhancing its detail.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Source clip of 1 to 20 seconds with an aspect ratio between 1:4 and 4:1. "
                    "The output is rendered at 24 fps and capped at about 14.4 megapixels per frame.",
                ),
                IO.DynamicCombo.Input(
                    "target_resolution",
                    options=[
                        *[IO.DynamicCombo.Option(target, []) for target in _FLUX_VIDEO_UPSCALE_TARGETS],
                        IO.DynamicCombo.Option(
                            "by factor",
                            [
                                IO.Float.Input(
                                    "upscale_factor",
                                    default=2.0,
                                    min=1.5,
                                    max=3.0,
                                    step=0.1,
                                    tooltip="Output size relative to the source. Very large sources are "
                                    "upscaled by less than the requested factor because of the per-frame cap.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="2K, 4K and 1080p fit the output inside 2560x1440, 3840x2160 or 1920x1080 "
                    "(turned for portrait clips). A source too small to fill it at the maximum 3x is "
                    "upscaled 3x and comes out smaller.",
                ),
                IO.Combo.Input(
                    "mode",
                    options=list(_FLUX_VIDEO_UPSCALE_MODES),
                    default="creative",
                    tooltip="'creative' restores and invents fine detail, best for generated footage, "
                    "textures and scenery. 'precise' sharpens the source without changing it, "
                    "for faces, products and real footage.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional description of the clip that steers the enhanced detail. "
                    "Leave empty for a neutral upscale.",
                ),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=True,
                    tooltip="Downscale sources that are too large instead of rejecting them: above 2560x1440 "
                    "pixels in area, or above two thirds of the target resolution (the minimum factor is "
                    "1.5x). Aspect ratio is preserved.",
                ),
                IO.Int.Input(
                    "safety_tolerance",
                    default=2,
                    min=0,
                    max=4,
                    advanced=True,
                    tooltip="Moderation tolerance, 0 is the strictest.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; FLUX picks its own seed, so "
                    "actual results are nondeterministic regardless of this value.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class FluxVideoEditNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="FluxVideoEditNode",
            display_name="Flux Video Edit",
            category="partner/video/BFL",
            description="Edits a clip from a written instruction: remove, add or replace objects, change "
            "the setting, restyle the footage, change on-screen text, or replace the spoken dialogue. "
            "Length, framing, camera motion and audio come from the source clip.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Source clip of 0.7 to 15 seconds, at least 160x160 pixels. The output is "
                    "rendered at 24 fps and capped at about 0.9 megapixels per frame, so a larger source "
                    "comes back smaller.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What to change, in plain language, up to 4096 characters. Anything you do "
                    "not mention is meant to stay as it was. Replacement dialogue has to fit the time the "
                    "original speech takes, and a silent clip stays silent.",
                ),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=True,
                    tooltip="Automatically downscale sources larger than 1280x704 pixels in area before "
                    "upload. Aspect ratio is preserved; smaller videos are untouched.",
                ),
                IO.Int.Input(
                    "safety_tolerance",
                    default=4,
                    min=0,
                    max=4,
                    advanced=True,
                    tooltip="Moderation tolerance, 0 is the strictest.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; FLUX picks its own seed, so "
                    "actual results are nondeterministic regardless of this value.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX3_IMAGE_ASPECT_RATIOS = [
    "auto", "21:9", "2:1", "16:9", "3:2", "7:5", "4:3", "5:4", "1:1", "4:5", "3:4", "5:7", "2:3", "9:16", "1:2", "9:21"
]
_FLUX3_IMAGE_RESOLUTIONS = {"0.75K": "768sq", "1K": "1k", "1.5K": "1.5k", "2K": "2k", "4K": "4k"}


class Flux3ImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3ImageNode",
            display_name="FLUX 3 Image",
            category="partner/image/BFL",
            description="Generates an image with FLUX 3 Image from a prompt, or edits and combines up to 10 "
            "reference images. Refer to the references in the prompt as image 1, image 2, and so on.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What to generate, or the edit to make. The prompt is interpreted and "
                    "expanded before generation.",
                ),
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("image"),
                        names=[f"image_{i}" for i in range(1, _FLUX3_MAX_IMAGES + 1)],
                        min=0,
                    ),
                    tooltip="Optional reference images, up to 10 in total, at least 256x256 pixels each.",
                ),
                IO.Array.Input(
                    "bounding_boxes",
                    optional=True,
                    tooltip="Optional boxes from Create Bounding Boxes that place objects or text in the "
                    "output. Positions are relative to the canvas, so give it the output's aspect ratio.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=_FLUX3_IMAGE_ASPECT_RATIOS,
                    default="auto",
                    tooltip="'auto' follows the first reference image, or picks a ratio from the prompt.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=list(_FLUX3_IMAGE_RESOLUTIONS),
                    default="2K",
                    tooltip="Output size at the chosen aspect ratio: 0.75K is about 0.6 megapixels, "
                    "1K 1 MP, 1.5K 2.4 MP, 2K 4.2 MP, 4K 16.8 MP.",
                ),
                IO.Boolean.Input(
                    "grounding",
                    default=True,
                    tooltip="Let the model research the prompt with web and image search before generating.",
                ),
                IO.Int.Input(
                    "safety_tolerance",
                    default=4,
                    min=0,
                    max=4,
                    advanced=True,
                    tooltip="Moderation tolerance, 0 is the strictest.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; FLUX 3 picks its own seed, so "
                    "actual results are nondeterministic regardless of this value.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX31_MATCH_IMAGE = "match image 1"
_FLUX31_IMAGE_RESOLUTIONS = {
    "1K": "1MP",
    "1.5K": "2MP",
    "2K": "4MP",
    "2.5K": "8MP",
    "3.5K": "12MP",
    "4K": "16MP",
}
_FLUX31_MAX_IMAGES = 10


class Flux31ImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux31ImageNode",
            display_name="FLUX 3.1 Image",
            category="partner/image/BFL",
            description="Generates an image with FLUX 3.1 Image from a prompt, or edits and combines up to 10 "
            "reference images. Refer to the references in the prompt as image 1, image 2, and so on.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What to generate, or the edit to make. Refer to references as image 1, image 2, "
                    "and to boxes as <box_1>, <box_2>.",
                ),
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("image"),
                        names=[f"image_{i}" for i in range(1, _FLUX31_MAX_IMAGES + 1)],
                        min=0,
                    ),
                    tooltip="Optional reference images, up to 10 (9 with a mask). "
                    "The mask and 'match image 1' apply to image 1.",
                ),
                IO.Mask.Input(
                    "mask",
                    optional=True,
                    tooltip="White areas of image 1 may change, black areas stay as they are. "
                    "Must have image 1's aspect ratio.",
                ),
                IO.Array.Input(
                    "bounding_boxes",
                    optional=True,
                    tooltip="Optional boxes from Create Bounding Boxes that place objects or text. Positions are "
                    "relative to the output frame. A click places an object at that point, about 10% of the frame.",
                ),
                IO.Combo.Input(
                    "mode",
                    options=["fast", "quality"],
                    default="quality",
                    tooltip="quality is better at text, many references and fine detail; fast costs less.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["auto", _FLUX31_MATCH_IMAGE, *_FLUX3_IMAGE_ASPECT_RATIOS[1:]],
                    default="auto",
                    tooltip="'auto' picks from the prompt or follows a single reference; "
                    "'match image 1' keeps image 1's framing.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=[*_FLUX31_IMAGE_RESOLUTIONS, _FLUX31_MATCH_IMAGE],
                    default="2K",
                    tooltip="'match image 1' keeps image 1's size, up to 4K.",
                ),
                IO.Combo.Input(
                    "grounding",
                    options=["off", "auto", "force"],
                    default="auto",
                    tooltip="Let the model search the web for facts and reference images. "
                    "'auto' searches when the prompt needs it; 'force' always does.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=0xFFFFFFFF,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Int.Input(
                    "safety_tolerance",
                    default=4,
                    min=0,
                    max=4,
                    advanced=True,
                    tooltip="Moderation tolerance, 0 is the strictest.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_FLUX3MAX_MAX_PROMPT_LENGTH = 50000


class Flux3MaxVideoNodeBase(IO.ComfyNode):

    @classmethod
    def common_inputs(cls) -> list:
        return [
            IO.Combo.Input(
                "aspect_ratio",
                options=_FLUX3_ASPECT_RATIOS,
                default="auto",
                tooltip="Output aspect ratio. 'auto' is 16:9 for text prompts and follows the first image otherwise.",
            ),
            IO.Combo.Input(
                "duration",
                options=[str(i) for i in range(_FLUX3_MIN_DURATION, _FLUX3_MAX_DURATION + 1)],
                default="5",
                tooltip="Clip length in seconds.",
            ),
            IO.Combo.Input(
                "resolution",
                options=["720p", "1080p"],
                default="720p",
                tooltip="Output resolution.",
            ),
            IO.Combo.Input(
                "reasoning_level",
                options=["low", "high"],
                default="high",
                tooltip="How much the model reasons about and expands the prompt before generating. "
                "'high' takes longer; the price is the same.",
            ),
            IO.Boolean.Input(
                "generate_audio",
                default=True,
                tooltip="Generate synchronized audio. Off produces a video with no audio track.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=2147483646,
                control_after_generate=True,
                tooltip="Seed controls whether the node should re-run; "
                "results are non-deterministic regardless of seed.",
            ),
        ]

    @classmethod
    def common_fields(
        cls,
        prompt: str,
        aspect_ratio: str,
        duration: str,
        resolution: str,
        reasoning_level: str,
        generate_audio: bool,
        seed: int,
    ) -> dict:
        validate_string(prompt, field_name="prompt", min_length=1, max_length=_FLUX3MAX_MAX_PROMPT_LENGTH)
        return {
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "duration": int(duration),
            "resolution": resolution,
            "reasoning_level": reasoning_level,
            "generate_audio": generate_audio,
            "seed": seed,
        }

    @classmethod
    def price_badge(cls) -> IO.PriceBadge:
        return IO.PriceBadge(
            depends_on=IO.PriceBadgeDepends(widgets=["resolution", "duration"]),
            expr="""
                (
                  $promo := $now() < "2026-11-07T00:00:00.000Z";
                  $rate := widgets.resolution = "1080p"
                    ? ($promo ? 0.103675 : 0.4147)
                    : ($promo ? 0.060775 : 0.2431);
                  {"type":"usd","usd": $rate * $number(widgets.duration)}
                )
                """,
        )


class Flux3MaxTextToVideoNode(Flux3MaxVideoNodeBase):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3MaxTextToVideoNode",
            display_name="FLUX 3 Max Text to Video",
            category="partner/video/BFL",
            description="Generates a video with synchronized audio from a text prompt via FLUX 3 Max.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What you want, in plain language. Describe ambient sound, music and speech "
                    "separately for layered audio.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Flux3MaxImageToVideoNode(Flux3MaxVideoNodeBase):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="Flux3MaxImageToVideoNode",
            display_name="FLUX 3 Max Image to Video",
            category="partner/video/BFL",
            description="Animates 1 to 10 images with FLUX 3 Max. Each image becomes a frame of the clip: "
            "one image opens it, two become its first and last frame, and more are spread across it "
            "or pinned to times you choose.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="How the scene should move and sound.",
                ),
                IO.Autogrow.Input(
                    "keyframes",
                    template=IO.Autogrow.TemplatePrefix(
                        IO.Image.Input("image", tooltip="Keyframe image."),
                        prefix="image_",
                        min=1,
                        max=_FLUX3_MAX_IMAGES,
                    ),
                    tooltip="1 to 10 images, in playback order.",
                ),
                IO.DynamicCombo.Input(
                    "placement",
                    options=[
                        IO.DynamicCombo.Option("spread across the clip", []),
                        IO.DynamicCombo.Option(
                            "at times",
                            [
                                IO.String.Input(
                                    "times",
                                    default="0",
                                    tooltip="One time in seconds per image, comma-separated and "
                                    "increasing, e.g. '0, 2.5, 5'.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="'spread across the clip' puts the first image at the start, the last at the end "
                    "and the rest evenly between; 'at times' pins every image to a second you choose.",
                ),
                *cls.common_inputs(),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BFLExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            FluxProUltraImageNode,
            FluxKontextProImageNode,
            FluxKontextMaxImageNode,
            FluxProExpandNode,
            FluxProFillNode,
            FluxEraseNode,
            FluxVTONode,
            Flux2ProImageNode,
            Flux2MaxImageNode,
            Flux2ImageNode,
            Flux3TextToVideoNode,
            Flux3ImageToVideoNode,
            Flux3VideoContinuationNode,
            Flux31TextToVideoNode,
            Flux31ImageToVideoNode,
            Flux31ReferenceToVideoNode,
            FluxVideoUpscaleNode,
            FluxVideoUpscaleNodeV2,
            FluxVideoEditNode,
            Flux3ImageNode,
            Flux31ImageNode,
            Flux3MaxTextToVideoNode,
            Flux3MaxImageToVideoNode,
        ]


async def comfy_entrypoint() -> BFLExtension:
    return BFLExtension()
