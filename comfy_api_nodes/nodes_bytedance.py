
from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.bytedance import (
    RECOMMENDED_PRESETS_SEEDREAM_4,
    RECOMMENDED_PRESETS_SEEDREAM_4_0,
    RECOMMENDED_PRESETS_SEEDREAM_4_5,
    RECOMMENDED_PRESETS_SEEDREAM_5_5,
    RECOMMENDED_PRESETS_SEEDREAM_5_FLASH,
    RECOMMENDED_PRESETS_SEEDREAM_5_LITE,
    RECOMMENDED_PRESETS_SEEDREAM_5_PRO,
    SEED_TTS_3_LANGUAGES,
    SEED_TTS_3_VOICES,
    seedance2_reference_limits,
)


# Long-running tasks endpoints(e.g., video)

SEEDANCE_MODELS = {
    "Seedance 2.5": "dreamina-seedance-2-5-260628",
    "Seedance 2.5 Draft": "dreamina-seedance-2-5-260628",
    "Seedance 2.5 Flash": "dreamina-seedance-2-5-flash-261115",
    "Seedance 2.0": "dreamina-seedance-2-0-260128",
    "Seedance 2.0 Fast": "dreamina-seedance-2-0-fast-260128",
    "Seedance 2.0 Mini": "dreamina-seedance-2-0-mini",
}

SEEDANCE_MODEL_TOOLTIP = (
    "Seedance 2.5 for the newest model, videos up to 30 seconds, 4k and mp4/mov output; "
    "Seedance 2.5 Draft for a quick 480p preview whose draft_task_id renders the 1080p or 4k final "
    "in the Seedance 2.5 Draft to Final Video node; "
    "Seedance 2.5 Flash for 480p and 720p videos up to 30 seconds; "
    "Seedance 2.0 for maximum quality and 4k; Fast for speed optimization; "
    "Mini for the fastest, lowest-cost generation."
)


# Supported output aspect ratios, used to pre-size FLF frames to matching pixel pair to avoid the 1080p stretch jump.


class ByteDanceSeedreamNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceSeedreamNode",
            display_name="ByteDance Seedream 4.5 & 5.0",
            category="partner/image/ByteDance",
            description="Unified text-to-image generation and precise single-sentence editing at up to 4K resolution.",
            inputs=[
                IO.Combo.Input(
                    "model",
                    options=["seedream 5.0 pro", "seedream 5.0 lite", "seedream-4-5-251128", "seedream-4-0-250828"],
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for creating or editing an image.",
                ),
                IO.Image.Input(
                    "image",
                    tooltip="Input image(s) for image-to-image generation. "
                    "Reference image(s) for single or multi-reference generation.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "size_preset",
                    options=[label for label, _, _ in RECOMMENDED_PRESETS_SEEDREAM_4],
                    tooltip="Pick a recommended size. Select Custom to use the width and height below.",
                ),
                IO.Int.Input(
                    "width",
                    default=2048,
                    min=1024,
                    max=6240,
                    step=2,
                    tooltip="Custom width for image. Value is working only if `size_preset` is set to `Custom`",
                    optional=True,
                ),
                IO.Int.Input(
                    "height",
                    default=2048,
                    min=1024,
                    max=4992,
                    step=2,
                    tooltip="Custom height for image. Value is working only if `size_preset` is set to `Custom`",
                    optional=True,
                ),
                IO.Combo.Input(
                    "sequential_image_generation",
                    options=["disabled", "auto"],
                    tooltip="Group image generation mode. "
                    "'disabled' generates a single image. "
                    "'auto' lets the model decide whether to generate multiple related images "
                    "(e.g., story scenes, character variations).",
                    optional=True,
                ),
                IO.Int.Input(
                    "max_images",
                    default=1,
                    min=1,
                    max=15,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Maximum number of images to generate when sequential_image_generation='auto'. "
                    "Total images (input + generated) cannot exceed 15.",
                    optional=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the image.',
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "fail_on_partial",
                    default=True,
                    tooltip="If enabled, abort execution if any requested images are missing or return an error.",
                    optional=True,
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _seedream_model_inputs(
    *,
    max_ref_images: int,
    presets: list,
    auto_sizes: list[str],
    default_preset: str,
    min_size: int,
    supports_background: bool,
    max_width: int = 6240,
    max_height: int = 4992,
    supports_batch: bool = True,
    supports_fast: bool = False,
    supports_thinking: bool = True,
    include_common: bool = False,
):
    inputs = [
        IO.Combo.Input(
            "size_preset",
            options=auto_sizes + [label for label, _, _ in presets],
            default=default_preset,
            tooltip="Pick a recommended size. Select Custom to use the width and height below."
            + (
                " Auto lets the model choose the aspect ratio: it usually keeps the shape of a single reference image, "
                "otherwise it picks one that fits the prompt."
                if auto_sizes
                else ""
            ),
        ),
        IO.Int.Input(
            "width",
            default=2048,
            min=min_size,
            max=max_width,
            step=2,
            tooltip="Custom width for image. Value is working only if `size_preset` is set to `Custom`",
        ),
        IO.Int.Input(
            "height",
            default=2048,
            min=min_size,
            max=max_height,
            step=2,
            tooltip="Custom height for image. Value is working only if `size_preset` is set to `Custom`",
        ),
    ]
    if supports_background:
        inputs.append(
            IO.Combo.Input(
                "background",
                options=["auto", "opaque", "transparent"],
                default="auto",
                tooltip="Transparent works best when the prompt describes an isolated subject. "
                "Auto decides from the prompt and returns transparency mainly for stickers and logos.",
            )
        )
    if supports_batch:
        inputs.append(
            IO.Int.Input(
                "max_images",
                default=1,
                min=1,
                max=max_ref_images,
                step=1,
                display_mode=IO.NumberDisplay.number,
                tooltip="Maximum number of images to generate. With 1, exactly one image is produced. "
                "With >1, the model generates between 1 and max_images related images "
                "(e.g., story scenes, character variations). "
                "Total images (input + generated) cannot exceed 15.",
            )
        )
    inputs.append(
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, max_ref_images + 1)],
                min=0,
            ),
            tooltip=f"Optional reference image(s) for image-to-image or multi-reference generation. "
            f"Up to {max_ref_images} images.",
        )
    )
    if supports_batch:
        inputs.append(
            IO.Boolean.Input(
                "fail_on_partial",
                default=False,
                tooltip="If enabled, abort execution if any requested images are missing or return an error.",
                advanced=True,
            )
        )
    if supports_fast:
        inputs.append(
            IO.Combo.Input(
                "prompt_optimization",
                options=["standard", "fast"],
                default="standard",
                tooltip="Prompt-optimization mode when reference images are provided: "
                "'standard' gives higher quality, 'fast' shorter generation time.",
                advanced=True,
            )
        )
    if include_common:
        inputs.extend(
            [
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
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the image.',
                    advanced=True,
                ),
            ]
        )
    if include_common and supports_thinking:
        inputs.append(
            IO.Boolean.Input(
                "thinking",
                default=True,
                tooltip=(
                    "Enable the model's prompt-optimization reasoning ('thinking') for better adherence. "
                    "Can substantially increase generation time — notably on Seedream 5.0 Pro. "
                    "Can only be disabled for text-to-image (not when reference images are provided)."
                ),
                advanced=True,
            )
        )
    return inputs


class ByteDanceSeedreamNodeV3(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceSeedreamNodeV3",
            display_name="ByteDance Seedream 4.5, 5.0 & 5.5",
            category="partner/image/ByteDance",
            description="Unified text-to-image generation and precise single-sentence editing at up to 4K resolution.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for creating or editing an image.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "seedream 5.5",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_5,
                                auto_sizes=["(1K) Auto", "(1.5K) Auto", "(2K) Auto"],
                                default_preset="(2K) Auto",
                                min_size=240,
                                supports_background=True,
                                max_width=11520,
                                max_height=11520,
                                supports_batch=False,
                                supports_thinking=False,
                                include_common=True,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 pro",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_PRO,
                                auto_sizes=["(1K) Auto", "(2K) Auto"],
                                default_preset="(1K) Auto",
                                min_size=1024,
                                supports_background=False,
                                max_width=4514,
                                max_height=4514,
                                supports_batch=False,
                                supports_fast=True,
                                include_common=True,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 flash",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_FLASH,
                                auto_sizes=["(1K) Auto", "(1.5K) Auto", "(2K) Auto"],
                                default_preset="(1K) Auto",
                                min_size=1024,
                                supports_background=False,
                                max_width=4514,
                                max_height=4514,
                                supports_batch=False,
                                supports_thinking=False,
                                include_common=True,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 lite",
                            _seedream_model_inputs(
                                max_ref_images=14,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_LITE,
                                auto_sizes=[],
                                default_preset="(2K) 2048x2048 (1:1)",
                                min_size=1024,
                                supports_background=False,
                                include_common=True,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream-4-5-251128",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_4_5,
                                auto_sizes=[],
                                default_preset="(2K) 2048x2048 (1:1)",
                                min_size=1024,
                                supports_background=False,
                                include_common=True,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream-4-0-250828",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_4_0,
                                auto_sizes=[],
                                default_preset="(1K) 1024x1024 (1:1)",
                                min_size=1024,
                                supports_background=False,
                                include_common=True,
                            ),
                        ),
                    ],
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


class ByteDanceSeedreamNodeV2(ByteDanceSeedreamNodeV3):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceSeedreamNodeV2",
            display_name="ByteDance Seedream 4.5 & 5.0 (Legacy)",
            category="partner/image/ByteDance",
            description="Unified text-to-image generation and precise single-sentence editing at up to 4K resolution.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for creating or editing an image.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "seedream 5.0 pro",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_PRO,
                                auto_sizes=[],
                                default_preset="(1K) 1024x1024 (1:1)",
                                min_size=1024,
                                supports_background=False,
                                max_width=3136,
                                max_height=2496,
                                supports_batch=False,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 lite",
                            _seedream_model_inputs(
                                max_ref_images=14,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_5_LITE,
                                auto_sizes=[],
                                default_preset="(2K) 2048x2048 (1:1)",
                                min_size=1024,
                                supports_background=False,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream-4-5-251128",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_4_5,
                                auto_sizes=[],
                                default_preset="(2K) 2048x2048 (1:1)",
                                min_size=1024,
                                supports_background=False,
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream-4-0-250828",
                            _seedream_model_inputs(
                                max_ref_images=10,
                                presets=RECOMMENDED_PRESETS_SEEDREAM_4_0,
                                auto_sizes=[],
                                default_preset="(1K) 1024x1024 (1:1)",
                                min_size=1024,
                                supports_background=False,
                            ),
                        ),
                    ],
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the image.',
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "thinking",
                    default=True,
                    tooltip=(
                        "Enable the model's prompt-optimization reasoning ('thinking') for better adherence. "
                        "Can substantially increase generation time — notably on Seedream 5.0 Pro. "
                        "Can only be disabled for text-to-image (not when reference images are provided)."
                    ),
                    optional=True,
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )


def _seedream_layer_separation_inputs(supports_fast: bool, supports_max_images: bool, crop_layers_default: bool) -> list:
    inputs = [
        IO.Image.Input(
            "image",
            tooltip=(
                "The image to separate. Exactly one image, at least 512x512 pixels, aspect ratio "
                "between 1:16 and 16:1. Inputs larger than about 4MP are downscaled before upload."
            ),
        ),
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip=(
                "How to separate the image. Leave empty to auto-detect and separate all major elements. "
                "Describe elements in natural language to control the separation, or target exact regions "
                "with <bbox>left top right bottom</bbox> tags (0-1000 per-mille coordinates)."
            ),
        ),
        IO.Combo.Input(
            "size",
            options=["auto", "1K", "1.5K", "2K"],
            default="auto",
            tooltip="Output resolution level. 'auto' follows the input image size (clamped to the 1K-2K range).",
        ),
    ]
    if supports_max_images:
        inputs.append(
            IO.Int.Input(
                "max_images",
                default=30,
                min=2,
                max=100,
                step=1,
                display_mode=IO.NumberDisplay.number,
                tooltip="Maximum number of images returned, base image included. "
                "The model decides how many it needs; each returned image is billed.",
            )
        )
    inputs.append(
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            step=1,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            tooltip="Seed to use for generation.",
        )
    )
    if supports_fast:
        inputs.append(
            IO.Combo.Input(
                "prompt_optimization",
                options=["standard", "fast"],
                default="standard",
                advanced=True,
                tooltip="Prompt-optimization mode: 'standard' gives higher quality, 'fast' shorter generation time.",
            )
        )
    inputs.extend(
        [
            IO.Boolean.Input(
                "watermark",
                default=False,
                advanced=True,
                tooltip='Whether to add an "AI generated" watermark to the images.',
            ),
            IO.Boolean.Input(
                "crop_layers",
                default=crop_layers_default,
                label_on="minimal size",
                label_off="full canvas",
                tooltip=(
                    "Geometry of the layers/masks batch outputs (layer_stack is unaffected and always "
                    "tight). Full canvas: each layer on a base-sized canvas at its bounding-box position - "
                    "recompose directly with ImageCompositeMasked. Minimal size: each layer cropped to its "
                    "bounding box (padded to the largest layer for batching) - much smaller tensors; "
                    "rebuild placement with Layers From Bounding Boxes using the bboxes output."
                ),
            ),
        ]
    )
    return inputs


def _seedream_layer_separation_outputs() -> list:
    return [
        IO.Image.Output(
            display_name="base_image",
            tooltip="The base image (background plate) the layers stack onto.",
        ),
        IO.Mask.Output(
            display_name="base_mask",
            tooltip=(
                "Transparency of the base image (1 = transparent, LoadImage convention); currently "
                "always fully opaque."
            ),
        ),
        IO.Image.Output(
            display_name="layers",
            tooltip=(
                "Transparent layers ordered bottom to top. Full canvas mode: placed on a black "
                "base-sized canvas at their bounding-box position. Minimal size mode: cropped to "
                "their bounding box, anchored top-left, padded to the largest layer."
            ),
        ),
        IO.Mask.Output(
            display_name="masks",
            tooltip=(
                "Per-layer transparency, index-aligned with the layers batch (1 = transparent, "
                "LoadImage convention). For ImageCompositeMasked-style compositing, add InvertMask first."
            ),
        ),
        IO.BoundingBox.Output(
            display_name="bboxes",
            tooltip=(
                "One placement box per layer, index-aligned with the layers batch (feed both, plus "
                "masks, into Layers From Bounding Boxes to rebuild per-layer placement): {x, y, width, "
                "height, metadata: {name, desc, z_index, native_size, content_rect, flags}}. "
                "content_rect = [left, top, width, height] is the layer's content region within its "
                "own frame; it lands on the canvas at the box position plus that offset."
            ),
        ),
        IO.Layers.Output(
            display_name="layer_stack",
            tooltip=(
                "Ready-to-edit layer document for Create Layered Image: the base plate plus each "
                "element as its own named, tight-cropped layer at its true position and stacking "
                "order. Connect directly, or extend with Add Layer."
            ),
        ),
    ]


class ByteDanceSeedreamLayerSeparationNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceSeedreamLayerSeparationNodeV2",
            display_name="ByteDance Seedream 5.0 & 5.5 Layer Separation",
            category="partner/image/ByteDance",
            search_aliases=["layer separation", "split layers", "decompose", "cutout", "RGBA layers"],
            description=(
                "Decompose an image into a background plate plus repositionable transparent layers "
                "(up to 99 with Seedream 5.5, up to 16 with 5.0), each with stacking order, bounding box, "
                "name and description."
            ),
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "seedream 5.5",
                            _seedream_layer_separation_inputs(
                                supports_fast=False, supports_max_images=True, crop_layers_default=True
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 pro",
                            _seedream_layer_separation_inputs(
                                supports_fast=True, supports_max_images=False, crop_layers_default=False
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "seedream 5.0 flash",
                            _seedream_layer_separation_inputs(
                                supports_fast=False, supports_max_images=False, crop_layers_default=False
                            ),
                        ),
                    ],
                ),
            ],
            outputs=_seedream_layer_separation_outputs(),
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceSeedreamLayerSeparationNode(ByteDanceSeedreamLayerSeparationNodeV2):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceSeedreamLayerSeparationNode",
            display_name="ByteDance Seedream 5.0 Pro Layer Separation (Legacy)",
            category="partner/image/ByteDance",
            search_aliases=["layer separation", "split layers", "decompose", "cutout", "RGBA layers"],
            description=(
                "Decompose an image into a background plate plus up to 16 repositionable transparent layers, "
                "each with stacking order, bounding box, name and description."
            ),
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip=(
                        "The image to separate. Exactly one image, at least 512x512 pixels, aspect ratio "
                        "between 1:16 and 16:1. Inputs larger than about 4MP are downscaled before upload."
                    ),
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip=(
                        "How to separate the image. Leave empty to auto-detect and separate all major elements. "
                        "Describe elements in natural language to control the separation, or target exact regions "
                        "with <bbox>left top right bottom</bbox> tags (0-1000 per-mille coordinates)."
                    ),
                ),
                IO.Combo.Input(
                    "size",
                    options=["auto", "1K", "1.5K", "2K"],
                    default="auto",
                    tooltip="Output resolution level. 'auto' follows the input image size (clamped to the 1K-2K range).",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                ),
                IO.Combo.Input(
                    "prompt_optimization",
                    options=["standard", "fast"],
                    default="standard",
                    optional=True,
                    advanced=True,
                    tooltip="Prompt-optimization mode: 'standard' gives higher quality, 'fast' shorter generation time.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    optional=True,
                    advanced=True,
                    tooltip='Whether to add an "AI generated" watermark to the images.',
                ),
                IO.Boolean.Input(
                    "crop_layers",
                    default=False,
                    optional=True,
                    label_on="minimal size",
                    label_off="full canvas",
                    tooltip=(
                        "Geometry of the layers/masks batch outputs (layer_stack is unaffected and always "
                        "tight). Full canvas: each layer on a base-sized canvas at its bounding-box position - "
                        "recompose directly with ImageCompositeMasked. Minimal size: each layer cropped to its "
                        "bounding box (padded to the largest layer for batching) - much smaller tensors; "
                        "rebuild placement with Layers From Bounding Boxes using the bboxes output."
                    ),
                ),
            ],
            outputs=_seedream_layer_separation_outputs(),
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )


class ByteDanceTextToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceTextToVideoNode",
            display_name="ByteDance Text to Video",
            category="partner/video/ByteDance",
            description="Generate video using ByteDance models via api based on prompt",
            inputs=[
                IO.Combo.Input(
                    "model",
                    options=[
                        "seedance-1-5-pro-251215",
                        "seedance-1-0-pro-250528",
                        "seedance-1-0-pro-fast-251015",
                    ],
                    default="seedance-1-0-pro-fast-251015",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    tooltip="The text prompt used to generate the video.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["480p", "720p", "1080p"],
                    tooltip="The resolution of the output video.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["16:9", "4:3", "1:1", "3:4", "9:16", "21:9"],
                    tooltip="The aspect ratio of the output video.",
                ),
                IO.Int.Input(
                    "duration",
                    default=5,
                    min=3,
                    max=12,
                    step=1,
                    tooltip="The duration of the output video in seconds.",
                    display_mode=IO.NumberDisplay.slider,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "camera_fixed",
                    default=False,
                    tooltip="Specifies whether to fix the camera. The platform appends an instruction "
                    "to fix the camera to your prompt, but does not guarantee the actual effect.",
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the video.',
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "generate_audio",
                    default=False,
                    tooltip="This parameter is ignored for any model except seedance-1-5-pro.",
                    optional=True,
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceImageToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceImageToVideoNode",
            display_name="ByteDance Image to Video",
            category="partner/video/ByteDance",
            description="Generate video using ByteDance models via api based on image and prompt",
            inputs=[
                IO.Combo.Input(
                    "model",
                    options=[
                        "seedance-1-5-pro-251215",
                        "seedance-1-0-pro-250528",
                        "seedance-1-0-pro-fast-251015",
                    ],
                    default="seedance-1-0-pro-fast-251015",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    tooltip="The text prompt used to generate the video.",
                ),
                IO.Image.Input(
                    "image",
                    tooltip="First frame to be used for the video.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["480p", "720p", "1080p"],
                    tooltip="The resolution of the output video.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["adaptive", "16:9", "4:3", "1:1", "3:4", "9:16", "21:9"],
                    tooltip="The aspect ratio of the output video.",
                ),
                IO.Int.Input(
                    "duration",
                    default=5,
                    min=3,
                    max=12,
                    step=1,
                    tooltip="The duration of the output video in seconds.",
                    display_mode=IO.NumberDisplay.slider,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "camera_fixed",
                    default=False,
                    tooltip="Specifies whether to fix the camera. The platform appends an instruction "
                    "to fix the camera to your prompt, but does not guarantee the actual effect.",
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the video.',
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "generate_audio",
                    default=False,
                    tooltip="This parameter is ignored for any model except seedance-1-5-pro.",
                    optional=True,
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceFirstLastFrameNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDanceFirstLastFrameNode",
            display_name="ByteDance First-Last-Frame to Video",
            category="partner/video/ByteDance",
            description="Generate video using prompt and first and last frames.",
            inputs=[
                IO.Combo.Input(
                    "model",
                    options=["seedance-1-5-pro-251215", "seedance-1-0-pro-250528"],
                    default="seedance-1-5-pro-251215",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    tooltip="The text prompt used to generate the video.",
                ),
                IO.Image.Input(
                    "first_frame",
                    tooltip="First frame to be used for the video.",
                ),
                IO.Image.Input(
                    "last_frame",
                    tooltip="Last frame to be used for the video.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["480p", "720p", "1080p"],
                    tooltip="The resolution of the output video.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["adaptive", "16:9", "4:3", "1:1", "3:4", "9:16", "21:9"],
                    tooltip="The aspect ratio of the output video.",
                ),
                IO.Int.Input(
                    "duration",
                    default=5,
                    min=3,
                    max=12,
                    step=1,
                    tooltip="The duration of the output video in seconds.",
                    display_mode=IO.NumberDisplay.slider,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed to use for generation.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "camera_fixed",
                    default=False,
                    tooltip="Specifies whether to fix the camera. The platform appends an instruction "
                    "to fix the camera to your prompt, but does not guarantee the actual effect.",
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip='Whether to add an "AI generated" watermark to the video.',
                    optional=True,
                    advanced=True,
                ),
                IO.Boolean.Input(
                    "generate_audio",
                    default=False,
                    tooltip="This parameter is ignored for any model except seedance-1-5-pro.",
                    optional=True,
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _seedance2_text_inputs(resolutions: list[str], default_ratio: str = "16:9"):
    return [
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Text prompt for video generation.",
        ),
        IO.Combo.Input(
            "resolution",
            options=resolutions,
            tooltip="Resolution of the output video.",
        ),
        IO.Combo.Input(
            "ratio",
            options=["16:9", "4:3", "1:1", "3:4", "9:16", "21:9", "adaptive"],
            default=default_ratio,
            tooltip="Aspect ratio of the output video.",
        ),
        IO.Int.Input(
            "duration",
            default=7,
            min=4,
            max=15,
            step=1,
            tooltip="Duration of the output video in seconds (4-15).",
            display_mode=IO.NumberDisplay.slider,
        ),
        IO.Boolean.Input(
            "generate_audio",
            default=True,
            tooltip="Enable audio generation for the output video.",
        ),
    ]


def _seedance25_text_inputs(
    resolutions: list[str], with_ratio: bool = True, with_video_editing: bool = False, with_task_type: bool = False
):
    return [
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Text prompt for video generation. Put spoken lines in double quotes to steer "
            "the generated dialogue.",
        ),
        IO.Combo.Input(
            "resolution",
            options=resolutions,
            default="720p" if "720p" in resolutions else "480p",
            tooltip="Resolution of the output video.",
        ),
        *(
            [
                IO.Combo.Input(
                    "ratio",
                    options=["16:9", "4:3", "1:1", "3:4", "9:16", "21:9", "adaptive"],
                    default="16:9",
                    tooltip="Aspect ratio of the output video.",
                )
            ]
            if with_ratio
            else []
        ),
        IO.Int.Input(
            "duration",
            default=5,
            min=4,
            max=30,
            step=1,
            tooltip="Duration of the output video in seconds (4-30).",
            display_mode=IO.NumberDisplay.slider,
        ),
        IO.Boolean.Input(
            "generate_audio",
            default=True,
            tooltip="Enable audio generation for the output video.",
        ),
        *(
            [
                IO.Boolean.Input(
                    "video_editing",
                    default=False,
                    tooltip="Enable when the prompt edits a connected reference video, for example "
                    "replacing an object in it. The output then keeps the source clip's own length "
                    "and aspect ratio, and the duration and ratio widgets are ignored. Leave "
                    "disabled to generate a new video, or to extend one to the duration you set.",
                )
            ]
            if with_video_editing
            else []
        ),
        *(
            [
                IO.Combo.Input(
                    "task_type",
                    options=["auto", "reference", "edit", "extend"],
                    default="auto",
                    tooltip="What to do with the reference media. Every value except auto is "
                    "validated when the task is submitted, so mismatched settings fail before "
                    "generation starts. auto: the model infers the task from the prompt and "
                    "inputs, and settings that conflict with its reading fail only after "
                    "generation has started. reference: generate a new video guided by the "
                    "reference images, videos, and audio. edit: change a connected reference "
                    "video (add, remove, replace); the output keeps the source clip's own length "
                    "and aspect ratio, and the duration and ratio widgets are ignored. extend: "
                    "continue a connected reference video forward or backward; the prompt should "
                    "say 'extend forward', 'extend backward', or 'continue', the aspect ratio "
                    "follows the source clip, and the output contains only the newly generated "
                    "segment of the duration you set, not the source clip.",
                )
            ]
            if with_task_type
            else []
        ),
        IO.Combo.Input(
            "output_format",
            options=["mp4"],
            default="mp4",
            tooltip="Container format of the output video.",
        ),
    ]


def _seedance25_reference_inputs(
    resolutions: list[str], model_id: str, with_video_editing: bool = False, with_task_type: bool = False
):
    limits = seedance2_reference_limits(model_id)
    return [
        *_seedance25_text_inputs(resolutions, with_video_editing=with_video_editing, with_task_type=with_task_type),
        IO.Autogrow.Input(
            "reference_images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("reference_image"),
                names=[f"image_{i}" for i in range(1, limits["max_images"] + 1)],
                min=0,
            ),
        ),
        IO.Autogrow.Input(
            "reference_videos",
            template=IO.Autogrow.TemplateNames(
                IO.Video.Input("reference_video"),
                names=[f"video_{i}" for i in range(1, limits["max_videos"] + 1)],
                min=0,
            ),
        ),
        IO.Autogrow.Input(
            "reference_audios",
            template=IO.Autogrow.TemplateNames(
                IO.Audio.Input("reference_audio"),
                names=[f"audio_{i}" for i in range(1, limits["max_audios"] + 1)],
                min=0,
            ),
        ),
        IO.Boolean.Input(
            "auto_downscale",
            default=True,
            optional=True,
            tooltip="Automatically downscale reference videos that exceed the model's pixel budget "
            "for the selected resolution. Aspect ratio is preserved; videos already within limits are untouched.",
        ),
        IO.Boolean.Input(
            "auto_upscale",
            default=False,
            advanced=True,
            optional=True,
            tooltip="Automatically upscale reference videos that are below the model's minimum pixel count "
            "for the selected resolution. Aspect ratio is preserved; videos already meeting the minimum are "
            "untouched. Note: upscaling a low-resolution source does not add real detail and may produce "
            "lower-quality generations.",
        ),
        IO.Autogrow.Input(
            "reference_assets",
            template=IO.Autogrow.TemplateNames(
                IO.String.Input("reference_asset"),
                names=[f"asset_{i}" for i in range(1, limits["max_images"] + 1)],
                min=0,
            ),
        ),
    ]


class ByteDance2TextToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDance2TextToVideoNode",
            display_name="ByteDance Seedance 2.5 Text to Video",
            category="partner/video/ByteDance",
            description="Generate video using Seedance 2.5 or 2.0 models based on a text prompt.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("Seedance 2.5", _seedance25_text_inputs(["480p", "720p", "1080p", "4k"])),
                        IO.DynamicCombo.Option("Seedance 2.5 Draft", _seedance25_text_inputs(["480p"])),
                        IO.DynamicCombo.Option("Seedance 2.5 Flash", _seedance25_text_inputs(["480p", "720p"])),
                        IO.DynamicCombo.Option("Seedance 2.0", _seedance2_text_inputs(["480p", "720p", "1080p", "4k"])),
                        IO.DynamicCombo.Option("Seedance 2.0 Fast", _seedance2_text_inputs(["480p", "720p"])),
                        IO.DynamicCombo.Option("Seedance 2.0 Mini", _seedance2_text_inputs(["480p", "720p"])),
                    ],
                    tooltip=SEEDANCE_MODEL_TOOLTIP,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add a watermark to the video.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(
                    "draft_task_id",
                    tooltip="Task ID of a Seedance 2.5 Draft run. Connect it to the Seedance 2.5 Draft to "
                    "Final Video node to render the 1080p or 4k final.",
                ),
            ],
            hidden=[
                IO.Hidden.unique_id,
                IO.Hidden.dynprompt,
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDance2FirstLastFrameNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDance2FirstLastFrameNode",
            display_name="ByteDance Seedance 2.5 First-Last-Frame to Video",
            category="partner/video/ByteDance",
            description="Generate video using Seedance 2.5 or 2.0 from a first frame image "
            "and optional last frame image.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "Seedance 2.5", _seedance25_text_inputs(["480p", "720p", "1080p", "4k"], with_ratio=False)
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.5 Draft", _seedance25_text_inputs(["480p"], with_ratio=False)
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.5 Flash", _seedance25_text_inputs(["480p", "720p"], with_ratio=False)
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0",
                            _seedance2_text_inputs(["480p", "720p", "1080p", "4k"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Fast",
                            _seedance2_text_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Mini",
                            _seedance2_text_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                    ],
                    tooltip=SEEDANCE_MODEL_TOOLTIP,
                ),
                IO.Image.Input(
                    "first_frame",
                    tooltip="First frame image for the video.",
                    optional=True,
                ),
                IO.Image.Input(
                    "last_frame",
                    tooltip="Last frame image for the video.",
                    optional=True,
                ),
                IO.String.Input(
                    "first_frame_asset_id",
                    default="",
                    tooltip="Seedance asset_id to use as the first frame. "
                    "Mutually exclusive with the first_frame image input.",
                    optional=True,
                ),
                IO.String.Input(
                    "last_frame_asset_id",
                    default="",
                    tooltip="Seedance asset_id to use as the last frame. "
                    "Mutually exclusive with the last_frame image input.",
                    optional=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add a watermark to the video.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(
                    "draft_task_id",
                    tooltip="Task ID of a Seedance 2.5 Draft run. Connect it to the Seedance 2.5 Draft to "
                    "Final Video node to render the 1080p or 4k final.",
                ),
            ],
            hidden=[
                IO.Hidden.unique_id,
                IO.Hidden.dynprompt,
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _seedance2_reference_inputs(resolutions: list[str], default_ratio: str = "16:9"):
    return [
        *_seedance2_text_inputs(resolutions, default_ratio=default_ratio),
        IO.Autogrow.Input(
            "reference_images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("reference_image"),
                names=[
                    "image_1",
                    "image_2",
                    "image_3",
                    "image_4",
                    "image_5",
                    "image_6",
                    "image_7",
                    "image_8",
                    "image_9",
                ],
                min=0,
            ),
        ),
        IO.Autogrow.Input(
            "reference_videos",
            template=IO.Autogrow.TemplateNames(
                IO.Video.Input("reference_video"),
                names=["video_1", "video_2", "video_3"],
                min=0,
            ),
        ),
        IO.Autogrow.Input(
            "reference_audios",
            template=IO.Autogrow.TemplateNames(
                IO.Audio.Input("reference_audio"),
                names=["audio_1", "audio_2", "audio_3"],
                min=0,
            ),
        ),
        IO.Boolean.Input(
            "auto_downscale",
            default=True,
            optional=True,
            tooltip="Automatically downscale reference videos that exceed the model's pixel budget "
            "for the selected resolution. Aspect ratio is preserved; videos already within limits are untouched.",
        ),
        IO.Boolean.Input(
            "auto_upscale",
            default=False,
            advanced=True,
            optional=True,
            tooltip="Automatically upscale reference videos that are below the model's minimum pixel count "
            "for the selected resolution. Aspect ratio is preserved; videos already meeting the minimum are "
            "untouched. Note: upscaling a low-resolution source does not add real detail and may produce "
            "lower-quality generations.",
        ),
        IO.Autogrow.Input(
            "reference_assets",
            template=IO.Autogrow.TemplateNames(
                IO.String.Input("reference_asset"),
                names=[
                    "asset_1",
                    "asset_2",
                    "asset_3",
                    "asset_4",
                    "asset_5",
                    "asset_6",
                    "asset_7",
                    "asset_8",
                    "asset_9",
                ],
                min=0,
            ),
        ),
    ]


class ByteDance2ReferenceNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDance2ReferenceNodeV2",
            display_name="ByteDance Seedance 2.5 Reference to Video",
            category="partner/video/ByteDance",
            description="Generate, edit, or extend video using Seedance 2.5 or 2.0 with reference "
            "images, videos, and audio. Supports multimodal reference, video editing, and video extension.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "Seedance 2.5",
                            _seedance25_reference_inputs(
                                ["480p", "720p", "1080p", "4k"], SEEDANCE_MODELS["Seedance 2.5"], with_task_type=True
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.5 Draft",
                            _seedance25_reference_inputs(
                                ["480p"], SEEDANCE_MODELS["Seedance 2.5 Draft"], with_task_type=True
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.5 Flash",
                            _seedance25_reference_inputs(
                                ["480p", "720p"], SEEDANCE_MODELS["Seedance 2.5 Flash"], with_task_type=True
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0",
                            _seedance2_reference_inputs(["480p", "720p", "1080p", "4k"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Fast",
                            _seedance2_reference_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Mini",
                            _seedance2_reference_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                    ],
                    tooltip=SEEDANCE_MODEL_TOOLTIP,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add a watermark to the video.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(
                    "draft_task_id",
                    tooltip="Task ID of a Seedance 2.5 Draft run. Connect it to the Seedance 2.5 Draft to "
                    "Final Video node to render the 1080p or 4k final.",
                ),
            ],
            hidden=[
                IO.Hidden.unique_id,
                IO.Hidden.dynprompt,
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDance2ReferenceNode(ByteDance2ReferenceNodeV2):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDance2ReferenceNode",
            display_name="ByteDance Seedance 2.5 Reference to Video (Legacy)",
            category="partner/video/ByteDance",
            description="Generate, edit, or extend video using Seedance 2.5 or 2.0 with reference "
            "images, videos, and audio. Supports multimodal reference, video editing, and video extension.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "Seedance 2.5",
                            _seedance25_reference_inputs(
                                ["480p", "720p", "1080p", "4k"], SEEDANCE_MODELS["Seedance 2.5"], with_video_editing=True
                            ),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0",
                            _seedance2_reference_inputs(["480p", "720p", "1080p", "4k"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Fast",
                            _seedance2_reference_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                        IO.DynamicCombo.Option(
                            "Seedance 2.0 Mini",
                            _seedance2_reference_inputs(["480p", "720p"], default_ratio="adaptive"),
                        ),
                    ],
                    tooltip=SEEDANCE_MODEL_TOOLTIP,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add a watermark to the video.",
                    advanced=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )


class ByteDance2DraftToFinalVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ByteDance2DraftToFinalVideoNode",
            display_name="ByteDance Seedance 2.5 Draft to Final Video",
            category="partner/video/ByteDance",
            description="Render the 1080p or 4k final video of a Seedance 2.5 Draft. The final keeps the draft's "
            "scene and motion, and reuses its prompt, references, duration, aspect ratio, and audio setting.",
            inputs=[
                IO.String.Input(
                    "draft_task_id",
                    default="",
                    tooltip="The draft_task_id output of a Seedance 2.5 node run with the Seedance 2.5 Draft "
                    "model, or a pasted draft task ID. Set that node's seed control to fixed, otherwise the "
                    "next run generates a new draft instead of reusing the one you reviewed. A draft can be "
                    "rendered for 7 days after it was created.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add a watermark to the video.",
                    advanced=True,
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["1080p", "4k"],
                    default="1080p",
                    tooltip="Resolution of the final video.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceCreateImageAsset(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceCreateImageAsset",
            display_name="ByteDance Create Image Asset",
            category="partner/image/ByteDance",
            description=(
                "Create a Seedance 2.0 personal image asset. Uploads the input image and "
                "registers it in the given asset group. If group_id is empty, runs a real-person "
                "H5 authentication flow to create a new group before adding the asset."
            ),
            inputs=[
                IO.Image.Input("image", tooltip="Image to register as a personal asset."),
                IO.String.Input(
                    "group_id",
                    default="",
                    tooltip="Reuse an existing Seedance asset group ID to skip repeated human verification for the "
                    "same person. Leave empty to run real-person authentication in the browser and create a new group.",
                ),
                # IO.String.Input(
                #     "name",
                #     default="",
                #     tooltip="Asset name (up to 64 characters).",
                # ),
            ],
            outputs=[
                IO.String.Output(display_name="asset_id"),
                IO.String.Output(display_name="group_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceCreateVideoAsset(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceCreateVideoAsset",
            display_name="ByteDance Create Video Asset",
            category="partner/video/ByteDance",
            description=(
                "Create a Seedance 2.0 personal video asset. Uploads the input video and "
                "registers it in the given asset group. If group_id is empty, runs a real-person "
                "H5 authentication flow to create a new group before adding the asset."
            ),
            inputs=[
                IO.Video.Input("video", tooltip="Video to register as a personal asset."),
                IO.String.Input(
                    "group_id",
                    default="",
                    tooltip="Reuse an existing Seedance asset group ID to skip repeated human verification for the "
                    "same person. Leave empty to run real-person authentication in the browser and create a new group.",
                ),
                # IO.String.Input(
                #     "name",
                #     default="",
                #     tooltip="Asset name (up to 64 characters).",
                # ),
            ],
            outputs=[
                IO.String.Output(display_name="asset_id"),
                IO.String.Output(display_name="group_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


MODE_TEXT = "text only"
MODE_AUDIO = "audio reference"
MODE_IMAGE = "image reference"
MODE_SPEAKER = "preset voice"

# (speaker_id, display_label) for built-in TTS 2.0 voices; resolvable ids are account-scoped.
SEED_AUDIO_PRESET_VOICES: list[tuple[str, str]] = [
    ("zh_female_vv_uranus_bigtts", "Vivi (Female, multilingual)"),
    ("zh_female_xiaohe_uranus_bigtts", "Mindy (Female, multilingual)"),
    ("en_female_stokie_uranus_bigtts", "Stokie (Female, English)"),
    ("en_female_dacey_uranus_bigtts", "Dacey (Female, English)"),
    ("en_male_tim_uranus_bigtts", "Tim (Male, English)"),
    ("zh_male_m191_uranus_bigtts", "Kian (Male, multilingual)"),
    ("zh_male_taocheng_uranus_bigtts", "Cedric (Male, multilingual)"),
    ("zh_male_sophie_uranus_bigtts", "Sophie (Female, multilingual)"),
    ("zh_female_yingyujiaoxue_uranus_bigtts", "Jean (Female, multilingual)"),
    ("zh_male_dayi_uranus_bigtts", "Magnus (Male, multilingual)"),
    ("zh_female_mizai_uranus_bigtts", "Mabel (Female, multilingual)"),
    ("zh_female_jitangnv_uranus_bigtts", "Nadia (Female, multilingual)"),
    ("zh_female_meilinvyou_uranus_bigtts", "Opal (Female, multilingual)"),
    ("zh_female_liuchangnv_uranus_bigtts", "Pearl (Female, multilingual)"),
    ("zh_male_ruyayichen_uranus_bigtts", "Quentin (Male, multilingual)"),
    ("zh_female_vivo_uranus_bigtts", "Vienna (Female, multilingual)"),
    ("zh_female_xiaoai_uranus_bigtts", "Alina (Female, multilingual)"),
    ("zh_female_cancan_uranus_bigtts", "Corinne (Female, multilingual)"),
    ("zh_female_tianmeixiaoyuan_uranus_bigtts", "Esther (Female, multilingual)"),
    ("zh_female_tianmeitaozi_uranus_bigtts", "Freya (Female, multilingual)"),
    ("zh_female_shuangkuaisisi_uranus_bigtts", "Gigi (Female, multilingual)"),
    ("zh_female_peiqi_uranus_bigtts", "Holly (Female, multilingual)"),
    ("zh_female_xiaoxue_uranus_bigtts", "Lyla (Female, multilingual)"),
    ("zh_female_yuanqi_uranus_bigtts", "Daisy (Female, multilingual)"),
    ("zh_female_kefunvsheng_uranus_bigtts", "Tracy (Female, multilingual)"),
    ("zh_male_shaonianzixin_uranus_bigtts", "Jess (Male, multilingual)"),
    ("zh_female_linjianvhai_uranus_bigtts", "Pinky (Female, multilingual)"),
    ("zh_female_kiwi_uranus_bigtts", "Sweety (Female, multilingual)"),
    ("zh_female_sajiaoxuemei_uranus_bigtts", "Sandy (Female, multilingual)"),
    ("de_male_seven_uranus_bigtts", "Sven (Male, German)"),
    ("jp_female_minimi_uranus_bigtts", "Minimi (Female, Japanese)"),
    ("fr_male_usseau_uranus_bigtts", "Usseau (Male, French)"),
    ("es_male_felipe_uranus_bigtts", "Felipe (Male, Spanish)"),
    ("id_male_han_uranus_bigtts", "Han (Male, Indonesian)"),
    ("pt_male_martins_uranus_bigtts", "Martins (Male, Portuguese)"),
    ("it_male_enzo_uranus_bigtts", "Enzo (Male, Italian)"),
    ("kr_male_shane_uranus_bigtts", "Shane (Male, Korean)"),
    ("zh_male_liufei_uranus_bigtts", "Felix (Male, Chinese)"),
    ("zh_female_qingxinnvsheng_uranus_bigtts", "Celeste (Female, Chinese)"),
    ("zh_male_sunwukong_uranus_bigtts", "Monkey King (Male, Chinese)"),
]
SEED_AUDIO_VOICE_OPTIONS = [label for _, label in SEED_AUDIO_PRESET_VOICES]


class ByteDanceSeedAudioNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedAudio",
            display_name="ByteDance Seed Audio 1.0",
            category="partner/audio/ByteDance",
            description=(
                "Generate speech, music, sound effects and multi-speaker dialogue from a single prompt "
                "with ByteDance Seed Audio 1.0. Describe the voice(s), emotion, ambience, background music "
                "and sound effects in the prompt, and include the lines to speak. Optionally pick a built-in "
                "preset voice, clone voices from up to 3 reference clips (tagged @Audio1-3 in the prompt), "
                "or derive a voice from a character image. Up to 2 minutes of audio per run. "
                "The multilingual model supports 20 languages and timestamp-based timing control."
            ),
            inputs=[
                IO.String.Input(
                    "text_prompt",
                    multiline=True,
                    default="",
                    tooltip=(
                        "Describe the voice(s), emotion, pacing, ambience, background music and sound "
                        "effects, and include the lines to speak (name characters inline for dialogue). "
                        "In 'audio reference' mode, refer to connected clips by order as @Audio1, @Audio2, "
                        "@Audio3. With the multilingual model, a quoted line can start with a timestamp "
                        'range that controls when and how long it is spoken, e.g. "[5.5s:8.0s] Wait for me!". '
                        "Write the prompt in the same language as the lines to speak. Maximum 3000 characters."
                    ),
                ),
                IO.DynamicCombo.Input(
                    "reference_mode",
                    options=[
                        IO.DynamicCombo.Option(MODE_TEXT, []),
                        IO.DynamicCombo.Option(
                            MODE_AUDIO,
                            [
                                IO.Audio.Input(
                                    "reference_audio_1",
                                    optional=True,
                                    tooltip="Reference clip for voice cloning, tagged @Audio1 in the prompt. "
                                    "Up to 30s.",
                                ),
                                IO.Audio.Input(
                                    "reference_audio_2",
                                    optional=True,
                                    tooltip="Reference clip tagged @Audio2 in the prompt. Up to 30s.",
                                ),
                                IO.Audio.Input(
                                    "reference_audio_3",
                                    optional=True,
                                    tooltip="Reference clip tagged @Audio3 in the prompt. Up to 30s.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            MODE_IMAGE,
                            [
                                IO.Image.Input(
                                    "reference_image",
                                    optional=True,
                                    tooltip="A single character image; the model derives a voice from it. "
                                    "Cannot be combined with reference audio.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            MODE_SPEAKER,
                            [
                                IO.Combo.Input(
                                    "preset_voice",
                                    options=SEED_AUDIO_VOICE_OPTIONS,
                                    default=SEED_AUDIO_VOICE_OPTIONS[0],
                                    tooltip="A built-in TTS 2.0 voice that reads the prompt. No reference "
                                    "clip needed, and @AudioN tags are not used in this mode.",
                                ),
                            ],
                        ),
                    ],
                    tooltip=(
                        "How to condition the voice: 'text only' (describe everything in the prompt), "
                        "'audio reference' (clone up to 3 voices, tagged @Audio1-3), 'image reference' "
                        "(derive a voice from one character image), or 'preset voice' (pick a built-in "
                        "named voice that reads the prompt)."
                    ),
                ),
                IO.Combo.Input(
                    "sample_rate",
                    options=["8000", "16000", "24000", "32000", "44100", "48000"],
                    default="24000",
                    tooltip="Output sample rate in Hz.",
                ),
                IO.Int.Input(
                    "speech_rate",
                    default=0,
                    min=-50,
                    max=100,
                    tooltip="Speaking speed. 0 = normal, 100 = 2.0x, -50 = 0.5x.",
                ),
                IO.Int.Input(
                    "loudness_rate",
                    default=0,
                    min=-50,
                    max=100,
                    tooltip="Loudness. 0 = normal, 100 = 2.0x, -50 = 0.5x.",
                ),
                IO.Int.Input(
                    "pitch_rate",
                    default=0,
                    min=-12,
                    max=12,
                    tooltip="Pitch shift in semitones (-12 to 12).",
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
                IO.Combo.Input(
                    "model",
                    options=["seed-audio-1.0-multilingual", "seed-audio-1.0"],
                    default="seed-audio-1.0-multilingual",
                    optional=True,
                    tooltip=(
                        "seed-audio-1.0-multilingual: 20 languages (English, Chinese, Japanese, Korean, "
                        "Mexican & Castilian Spanish, Indonesian, German, Brazilian Portuguese, French, "
                        "Thai, Vietnamese, Malay, Filipino, Italian, Russian, Dutch, Polish, Turkish, "
                        'Swedish) plus per-sentence timing control via "[5.5s:8.0s] ..." timestamps. '
                        "seed-audio-1.0: English and Chinese only, no timing control."
                    ),
                ),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


SEED_AUDIO_15_VOICE_OPTIONS = [
    label for speaker_id, label in SEED_AUDIO_PRESET_VOICES if speaker_id != "zh_female_kiwi_uranus_bigtts"
]
SEED_AUDIO_15_DEFAULT_PROMPT = (
    "A warm, friendly female voice at a relaxed pace, soft acoustic guitar underneath: "
    "\"Welcome to ComfyUI. Let's make something amazing today.\""
)
SEED_AUDIO_15_PROMPT_TOOLTIP = (
    "Write the exact words to speak or sing in quotes; the model refuses prompts without spoken words, "
    "so prompts with only sound effects or music fail. Describe voices, emotion and sounds outside the quotes. "
    "Refer to voice clips as @Audio1, @Audio2, ... in socket order."
)
SEED_AUDIO_15_LANGUAGES = {
    "Arabic": "ar",
    "Chinese": "zh",
    "Czech": "cs",
    "Danish": "da",
    "Dutch": "nl",
    "English": "en",
    "Filipino": "fil",
    "Finnish": "fi",
    "French": "fr",
    "German": "de",
    "Greek": "el",
    "Hindi": "hi",
    "Hungarian": "hu",
    "Indonesian": "id",
    "Italian": "it",
    "Japanese": "ja",
    "Korean": "ko",
    "Malay": "ms",
    "Norwegian": "no",
    "Polish": "pl",
    "Portuguese (Brazil)": "pt-BR",
    "Portuguese (Portugal)": "pt-PT",
    "Romanian": "ro",
    "Russian": "ru",
    "Spanish (Mexico)": "es-MX",
    "Spanish (Spain)": "es-ES",
    "Swedish": "sv",
    "Thai": "th",
    "Turkish": "tr",
    "Vietnamese": "vi",
}


def _seed_audio_15_seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
    )


def _seed_audio_15_voice_options() -> list[IO.DynamicCombo.Option]:
    return [
        IO.DynamicCombo.Option("text only", []),
        IO.DynamicCombo.Option(
            "voice clips",
            [
                IO.Autogrow.Input(
                    "voices",
                    template=IO.Autogrow.TemplateNames(
                        IO.Audio.Input("voice"),
                        names=[f"voice_{i}" for i in range(1, 7)],
                        min=1,
                    ),
                    tooltip="Voices to clone, referred to as @Audio1, @Audio2, ... in the prompt, in socket order. "
                    "The first 30 seconds of each clip are used.",
                ),
            ],
        ),
        IO.DynamicCombo.Option(
            "preset voice",
            [
                IO.Combo.Input(
                    "preset_voice",
                    options=SEED_AUDIO_15_VOICE_OPTIONS,
                    default=SEED_AUDIO_15_VOICE_OPTIONS[0],
                ),
            ],
        ),
    ]


class ByteDanceSeedAudio15Node(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedAudio15",
            display_name="ByteDance Seed Audio 1.5",
            category="partner/audio/ByteDance",
            description=(
                "Generate speech, multi-speaker dialogue and songs with lyrics, with ambience, sound effects and "
                "music around them, from one prompt with ByteDance Seed Audio 1.5. Clone up to 6 voices from clips, "
                "use a preset voice, or let a character image pick the voice. Up to 6 minutes of audio."
            ),
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default=SEED_AUDIO_15_DEFAULT_PROMPT,
                    tooltip=SEED_AUDIO_15_PROMPT_TOOLTIP
                    + " For a set length use timestamps like [0.0s:5.0s] or say what fills the rest "
                    "(for example 'music continues to the end'), otherwise the model may babble. Up to 6 minutes.",
                ),
                IO.DynamicCombo.Input(
                    "reference_mode",
                    options=[
                        *_seed_audio_15_voice_options(),
                        IO.DynamicCombo.Option(
                            "character image",
                            [
                                IO.Image.Input(
                                    "image",
                                    tooltip="One character image; the model picks a voice that fits it.",
                                ),
                            ],
                        ),
                    ],
                ),
                IO.Int.Input(
                    "speech_rate",
                    default=0,
                    min=-50,
                    max=100,
                    tooltip="Speeds up (positive) or slows down (negative) the finished speech.",
                ),
                IO.Int.Input("pitch_rate", default=0, min=-12, max=12, tooltip="Pitch shift in semitones."),
                _seed_audio_15_seed_input(),
            ],
            outputs=[
                IO.Audio.Output(),
                IO.String.Output(display_name="subtitles"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceSeedAudio15VideoToAudioNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedAudio15VideoToAudio",
            display_name="ByteDance Seed Audio 1.5 Video to Audio",
            category="partner/audio/ByteDance",
            description=(
                "Voice a video with ByteDance Seed Audio 1.5: speech timed to the picture, with matching ambience, "
                "sound effects and music. Clone up to 6 voices from clips or use a preset voice. "
                "Returns the video with its new soundtrack, the soundtrack alone, and subtitles."
            ),
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="4 seconds to 6 minutes. Videos larger than 1920x1080 are scaled down, "
                    "and the output video keeps that size.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default=SEED_AUDIO_15_DEFAULT_PROMPT,
                    tooltip=SEED_AUDIO_15_PROMPT_TOOLTIP
                    + " On a video where someone talks, write what that person says; that person keeps their own "
                    "voice. The audio is as long as the video.",
                ),
                IO.DynamicCombo.Input("reference_mode", options=_seed_audio_15_voice_options()),
                IO.Int.Input("pitch_rate", default=0, min=-12, max=12, tooltip="Pitch shift in semitones."),
                _seed_audio_15_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
                IO.Audio.Output(),
                IO.String.Output(display_name="subtitles"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceSeedAudio15VideoTranslationNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedAudio15VideoTranslation",
            display_name="ByteDance Seed Audio 1.5 Video Translation",
            category="partner/audio/ByteDance",
            description=(
                "Translate the speech in a video into another language with ByteDance Seed Audio 1.5, keeping the "
                "speakers' voices, the background music and sound effects. Returns the dubbed video, its new "
                "soundtrack, and subtitles in the target and original languages."
            ),
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="4 seconds to 6 minutes, with audible speech. Videos larger than 1920x1080 are scaled "
                    "down, and the output video keeps that size.",
                ),
                IO.Combo.Input("target_language", options=list(SEED_AUDIO_15_LANGUAGES), default="English"),
                IO.DynamicCombo.Input(
                    "translation",
                    options=[
                        IO.DynamicCombo.Option("auto", []),
                        IO.DynamicCombo.Option(
                            "glossary",
                            [
                                IO.String.Input(
                                    "glossary",
                                    multiline=True,
                                    default="ComfyUI = ComfyUI",
                                    tooltip="Fixed translations, one per line as 'source = target', up to 20 lines.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "custom subtitles",
                            [
                                IO.String.Input(
                                    "subtitles",
                                    multiline=True,
                                    default="",
                                    tooltip="SRT subtitles in the target language, spoken word for word instead of "
                                    "a machine translation. Each cue can be up to 15 seconds long.",
                                ),
                            ],
                        ),
                    ],
                ),
                IO.Combo.Input(
                    "dialogue_enhancement",
                    options=["off", "low", "medium", "high"],
                    default="off",
                    tooltip="Raises the dubbed voice over the background music.",
                ),
                _seed_audio_15_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
                IO.Audio.Output(),
                IO.String.Output(display_name="subtitles"),
                IO.String.Output(display_name="source_subtitles"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceSeedAudio15StemSeparationNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedAudio15StemSeparation",
            display_name="ByteDance Seed Audio 1.5 Stem Separation",
            category="partner/audio/ByteDance",
            description=(
                "Splits audio (2 s - 6 min) into vocals, sound effects and music with ByteDance Seed Audio 1.5. "
                "Works best on dialogue, films and videos; songs are often refused by ByteDance's "
                "content filter."
            ),
            inputs=[
                IO.Audio.Input("audio"),
                _seed_audio_15_seed_input(),
            ],
            outputs=[
                IO.Audio.Output(display_name="vocals"),
                IO.Audio.Output(display_name="effects"),
                IO.Audio.Output(display_name="music"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


SEED_TTS_3_VOICE_MAP = {label: voice_id for voice_id, label in SEED_TTS_3_VOICES}


class ByteDanceSeedTTS3Node(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceSeedTTS3",
            display_name="ByteDance Seed TTS 3.0",
            category="partner/audio/ByteDance",
            description=(
                "Turn text into speech with ByteDance Seed TTS 3.0: 538 voices that speak 119 languages and dialects, "
                "with audio tags such as [laughs] or [whispering] in the text to direct the delivery. "
                "Returns the audio and SRT subtitles."
            ),
            inputs=[
                IO.String.Input(
                    "text",
                    multiline=True,
                    default="[happy] Welcome to ComfyUI! [laughs] Let's make something amazing together today.",
                    tooltip=(
                        "Up to 10,000 characters. Audio tags such as [excited], [whispering], [laughs] or [sighs] "
                        "change the delivery from where they appear; anything in square brackets is never spoken."
                    ),
                ),
                IO.Combo.Input(
                    "voice",
                    options=list(SEED_TTS_3_VOICE_MAP),
                    default="Ryan (Male, English, American)",
                    tooltip="Every voice can speak every language.",
                ),
                IO.Combo.Input(
                    "language",
                    options=list(SEED_TTS_3_LANGUAGES),
                    default="auto",
                    tooltip="Sets the accent or dialect; it does not translate the text. auto detects it from the text.",
                ),
                IO.Float.Input("speed", default=1.0, min=0.5, max=2.0, step=0.05),
                IO.Float.Input("volume", default=1.0, min=0.5, max=2.0, step=0.05),
                IO.Int.Input("pitch", default=0, min=-12, max=12, tooltip="Pitch shift in semitones."),
                IO.Boolean.Input(
                    "markdown_filter",
                    default=True,
                    tooltip="Removes Markdown such as # and ** so it is not read aloud.",
                ),
                _seed_audio_15_seed_input(),
            ],
            outputs=[
                IO.Audio.Output(),
                IO.String.Output(
                    display_name="subtitles",
                    tooltip="SRT, one cue per sentence. Empty for languages without subtitles and when ByteDance "
                    "returns timings for only part of a long text.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


_VCUBE_MIN_SHORT_SIDE = 128
_VCUBE_MAX_SHORT_SIDE = 4320
_VCUBE_RESOLUTION_PRESETS = ["1080p", "720p", "2k", "4k", "8k"]
_VCUBE_FPS_PRESETS = ["source", "24", "25", "30", "48", "50", "60", "120"]


class ByteDanceVideoEnhanceNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceVideoEnhanceNode",
            display_name="ByteDance vCube Video Enhance",
            category="partner/video/ByteDance",
            description="Upscales and restores a video with ByteDance vCube: super-resolution up to 8K, "
            "compression artifact and noise removal, colour and sharpness enhancement, "
            "optional frame interpolation.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Video to enhance. The source resolution must be at most 2560x1440 (2K); "
                    "the output size is set by the resolution input.",
                ),
                IO.DynamicCombo.Input(
                    "tool_version",
                    options=[
                        IO.DynamicCombo.Option(
                            "standard",
                            [
                                IO.Combo.Input(
                                    "scene",
                                    options=["aigc", "common", "ugc", "short_series", "old_film"],
                                    default="aigc",
                                    tooltip="Preset tuned to the content: 'aigc' for AI-generated footage, "
                                    "'common' for general video, 'ugc' for compressed phone clips, "
                                    "'short_series' for drama with faces, 'old_film' for scratched or "
                                    "flickering archive footage.",
                                ),
                                IO.Combo.Input(
                                    "enhance_style",
                                    options=["hd", "natural"],
                                    default="hd",
                                    tooltip="'hd' applies a sharper enhancement; 'natural' reduces the strength "
                                    "for a softer, less sharpened look.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "professional",
                            [
                                IO.Combo.Input(
                                    "enhance_style",
                                    options=["hd", "natural"],
                                    default="hd",
                                    tooltip="'hd' applies a sharper enhancement; 'natural' reduces the strength "
                                    "for a softer, less sharpened look.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="'standard' balances speed and quality with 10+ enhancement algorithms. "
                    "'professional' uses 30+ algorithms for cinema-grade restoration, takes about "
                    "3x longer and costs 10x more.",
                ),
                IO.DynamicCombo.Input(
                    "resolution",
                    options=[
                        *[IO.DynamicCombo.Option(preset, []) for preset in _VCUBE_RESOLUTION_PRESETS],
                        IO.DynamicCombo.Option("source", []),
                        IO.DynamicCombo.Option(
                            "custom",
                            [
                                IO.Int.Input(
                                    "short_side",
                                    default=1080,
                                    min=_VCUBE_MIN_SHORT_SIDE,
                                    max=_VCUBE_MAX_SHORT_SIDE,
                                    tooltip="Short side of the output in pixels; the long side follows "
                                    "the source aspect ratio.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Output resolution. The short side is set to the chosen level and the long side "
                    "follows the source aspect ratio. 'source' keeps the source size, 'custom' sets "
                    "the short side in pixels. Sources wider or taller than about 2.2:1 are billed one "
                    "resolution tier higher.",
                ),
                IO.Combo.Input(
                    "fps",
                    options=_VCUBE_FPS_PRESETS,
                    default="source",
                    tooltip="Output frame rate. A higher rate than the source enables AI frame interpolation; "
                    "a lower one drops frames. 'source' keeps the source rate, up to 120 fps. "
                    "Rates above 30 fps cost 2x, above 60 fps 4x.",
                ),
                IO.Combo.Input(
                    "bitrate_level",
                    options=["low", "medium", "high"],
                    default="medium",
                    advanced=True,
                    tooltip="Target bitrate of the delivered file, scaled to the output resolution and frame rate.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceTalkingAvatarNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="ByteDanceTalkingAvatarNode",
            display_name="ByteDance Talking Avatar",
            category="partner/video/ByteDance",
            description="Animate a portrait into a lip-synced video of the person speaking or singing the audio.",
            search_aliases=["OmniHuman", "lip sync", "talking head", "talking photo", "avatar"],
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "OmniHuman 2.0",
                            [
                                IO.Image.Input(
                                    "image",
                                    tooltip="Portrait of the person or character to animate. "
                                    "At least 300 px on each side, aspect ratio between 1:2.5 and 2.5:1.",
                                ),
                                IO.Audio.Input(
                                    "audio",
                                    tooltip="Speech or singing that drives the video, 4 to 300 seconds. "
                                    "The video is as long as the audio, rounded up to whole seconds.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional direction for movement, emotion and camera. "
                                    "With several people in the image, say who speaks, e.g. "
                                    "'Only the woman on the right is speaking.' A dialogue with two voices "
                                    "is split between two people automatically.",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=2147483647,
                                    step=1,
                                    display_mode=IO.NumberDisplay.number,
                                    control_after_generate=True,
                                    tooltip="Seed controls whether the node should re-run; "
                                    "results are non-deterministic regardless of seed.",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ByteDanceExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            ByteDanceSeedreamNode,
            ByteDanceSeedreamNodeV2,
            ByteDanceSeedreamNodeV3,
            ByteDanceSeedreamLayerSeparationNode,
            ByteDanceSeedreamLayerSeparationNodeV2,
            ByteDanceTextToVideoNode,
            ByteDanceImageToVideoNode,
            ByteDanceFirstLastFrameNode,
            ByteDance2TextToVideoNode,
            ByteDance2FirstLastFrameNode,
            ByteDance2ReferenceNode,
            ByteDance2ReferenceNodeV2,
            ByteDance2DraftToFinalVideoNode,
            ByteDanceCreateImageAsset,
            ByteDanceCreateVideoAsset,
            ByteDanceSeedAudioNode,
            ByteDanceSeedAudio15Node,
            ByteDanceSeedAudio15VideoToAudioNode,
            ByteDanceSeedAudio15VideoTranslationNode,
            ByteDanceSeedAudio15StemSeparationNode,
            ByteDanceSeedTTS3Node,
            ByteDanceVideoEnhanceNode,
            ByteDanceTalkingAvatarNode,
        ]


async def comfy_entrypoint() -> ByteDanceExtension:
    return ByteDanceExtension()
