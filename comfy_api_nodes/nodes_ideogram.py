from typing_extensions import override
from comfy_api.latest import IO, ComfyExtension


V3_RATIO_MAP = {
    "1:3":"1x3",
    "3:1":"3x1",
    "1:2":"1x2",
    "2:1":"2x1",
    "9:16":"9x16",
    "16:9":"16x9",
    "10:16":"10x16",
    "16:10":"16x10",
    "2:3":"2x3",
    "3:2":"3x2",
    "3:4":"3x4",
    "4:3":"4x3",
    "4:5":"4x5",
    "5:4":"5x4",
    "1:1":"1x1",
}

V3_RESOLUTIONS= [
    "Auto",
    "512x1536",
    "576x1408",
    "576x1472",
    "576x1536",
    "640x1344",
    "640x1408",
    "640x1472",
    "640x1536",
    "704x1152",
    "704x1216",
    "704x1280",
    "704x1344",
    "704x1408",
    "704x1472",
    "736x1312",
    "768x1088",
    "768x1216",
    "768x1280",
    "768x1344",
    "800x1280",
    "832x960",
    "832x1024",
    "832x1088",
    "832x1152",
    "832x1216",
    "832x1248",
    "864x1152",
    "896x960",
    "896x1024",
    "896x1088",
    "896x1120",
    "896x1152",
    "960x832",
    "960x896",
    "960x1024",
    "960x1088",
    "1024x832",
    "1024x896",
    "1024x960",
    "1024x1024",
    "1088x768",
    "1088x832",
    "1088x896",
    "1088x960",
    "1120x896",
    "1152x704",
    "1152x832",
    "1152x864",
    "1152x896",
    "1216x704",
    "1216x768",
    "1216x832",
    "1248x832",
    "1280x704",
    "1280x768",
    "1280x800",
    "1312x736",
    "1344x640",
    "1344x704",
    "1344x768",
    "1408x576",
    "1408x640",
    "1408x704",
    "1472x576",
    "1472x640",
    "1472x704",
    "1536x512",
    "1536x576",
    "1536x640"
]

IDEOGRAM_45_MAX_IMAGES = 5
IDEOGRAM_45_MAX_SIDE = 4608
IDEOGRAM_45_SIZES = [
    "(2K) 2048x2048 (1:1)",
    "(2K) 1440x2880 (1:2)",
    "(2K) 2880x1440 (2:1)",
    "(2K) 1664x2496 (2:3)",
    "(2K) 2496x1664 (3:2)",
    "(2K) 1792x2240 (4:5)",
    "(2K) 2240x1792 (5:4)",
    "(2K) 1440x2560 (9:16)",
    "(2K) 2560x1440 (16:9)",
    "(2K) 1600x2560 (5:8)",
    "(2K) 2560x1600 (8:5)",
    "(2K) 1728x2304 (3:4)",
    "(2K) 2304x1728 (4:3)",
    "(2K) 1296x3168 (9:22)",
    "(2K) 3168x1296 (22:9)",
    "(2K) 1152x2944 (9:23)",
    "(2K) 2944x1152 (23:9)",
    "(2K) 1248x3328 (3:8)",
    "(2K) 3328x1248 (8:3)",
    "(2K) 1280x3072 (5:12)",
    "(2K) 3072x1280 (12:5)",
    "(2K) 1024x3072 (1:3)",
    "(2K) 3072x1024 (3:1)",
    "(1K) 1024x1024 (1:1)",
    "(1K) 896x1120 (4:5)",
    "(1K) 1120x896 (5:4)",
    "(1K) 864x1152 (3:4)",
    "(1K) 1152x864 (4:3)",
    "(1K) 832x1248 (2:3)",
    "(1K) 1248x832 (3:2)",
    "(1K) 800x1280 (5:8)",
    "(1K) 1280x800 (8:5)",
    "(1K) 720x1280 (9:16)",
    "(1K) 1280x720 (16:9)",
    "(1K) 720x1440 (1:2)",
    "(1K) 1440x720 (2:1)",
]
IDEOGRAM_45_EDIT_SIZES = [
    s for s in IDEOGRAM_45_SIZES if all(int(v) % 32 == 0 for v in s.split(" ")[1].split("x"))
]
IDEOGRAM_46_MAX_SIDE = 8192
IDEOGRAM_46_SIZES = [
    "(1K) 1024x1024 (1:1)",
    "(1K) 896x1120 (4:5)",
    "(1K) 1120x896 (5:4)",
    "(1K) 864x1152 (3:4)",
    "(1K) 1152x864 (4:3)",
    "(1K) 832x1248 (2:3)",
    "(1K) 1248x832 (3:2)",
    "(1K) 800x1280 (5:8)",
    "(1K) 1280x800 (8:5)",
    "(2K) 2048x2048 (1:1)",
    "(2K) 1440x2880 (1:2)",
    "(2K) 2880x1440 (2:1)",
    "(2K) 1664x2496 (2:3)",
    "(2K) 2496x1664 (3:2)",
    "(2K) 1792x2240 (4:5)",
    "(2K) 2240x1792 (5:4)",
    "(2K) 1440x2560 (9:16)",
    "(2K) 2560x1440 (16:9)",
    "(2K) 1600x2560 (5:8)",
    "(2K) 2560x1600 (8:5)",
    "(2K) 1728x2304 (3:4)",
    "(2K) 2304x1728 (4:3)",
    "(2K) 1152x2944 (9:23)",
    "(2K) 2944x1152 (23:9)",
    "(2K) 1248x3328 (3:8)",
    "(2K) 3328x1248 (8:3)",
    "(2K) 1280x3072 (5:12)",
    "(2K) 3072x1280 (12:5)",
    "(2K) 1024x3072 (1:3)",
    "(2K) 3072x1024 (3:1)",
    "(4K) 4096x4096 (1:1)",
    "(4K) 2880x5760 (1:2)",
    "(4K) 5760x2880 (2:1)",
    "(4K) 3328x4992 (2:3)",
    "(4K) 4992x3328 (3:2)",
    "(4K) 3584x4480 (4:5)",
    "(4K) 4480x3584 (5:4)",
    "(4K) 2880x5120 (9:16)",
    "(4K) 5120x2880 (16:9)",
    "(4K) 3200x5120 (5:8)",
    "(4K) 5120x3200 (8:5)",
    "(4K) 3456x4608 (3:4)",
    "(4K) 4608x3456 (4:3)",
    "(4K) 2304x5888 (9:23)",
    "(4K) 5888x2304 (23:9)",
    "(4K) 2496x6656 (3:8)",
    "(4K) 6656x2496 (8:3)",
    "(4K) 2560x6144 (5:12)",
    "(4K) 6144x2560 (12:5)",
    "(4K) 2048x6144 (1:3)",
    "(4K) 6144x2048 (3:1)",
]
IDEOGRAM_VECTOR_MODELS = ["ideogram-vector-1"]
IDEOGRAM_VECTOR_ASPECT_RATIOS = [
    "auto", "1:3", "1:2", "9:16", "10:16", "2:3", "3:4", "4:5", "1:1", "5:4", "4:3", "3:2", "16:10", "16:9", "2:1", "3:1",
]


class IdeogramV3(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramV3",
            display_name="Ideogram V3",
            category="partner/image/Ideogram",
            description="Generates images using the Ideogram V3 model. "
                        "Supports both regular image generation from text prompts and image editing with mask.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the image generation or editing",
                ),
                IO.Image.Input(
                    "image",
                    tooltip="Optional reference image for image editing.",
                    optional=True,
                ),
                IO.Mask.Input(
                    "mask",
                    tooltip="Optional mask for inpainting (white areas will be replaced)",
                    optional=True,
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=list(V3_RATIO_MAP.keys()),
                    default="1:1",
                    tooltip="The aspect ratio for image generation. Ignored if resolution is not set to Auto.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "resolution",
                    options=V3_RESOLUTIONS,
                    default="Auto",
                    tooltip="The resolution for image generation. "
                            "If not set to Auto, this overrides the aspect_ratio setting.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "magic_prompt_option",
                    options=["AUTO", "ON", "OFF"],
                    default="AUTO",
                    tooltip="Determine if MagicPrompt should be used in generation",
                    optional=True,
                    advanced=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    control_after_generate=True,
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                ),
                IO.Int.Input(
                    "num_images",
                    default=1,
                    min=1,
                    max=8,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                ),
                IO.Combo.Input(
                    "rendering_speed",
                    options=["DEFAULT", "TURBO", "QUALITY"],
                    default="DEFAULT",
                    tooltip="Controls the trade-off between generation speed and quality",
                    optional=True,
                    advanced=True,
                ),
                IO.Image.Input(
                    "character_image",
                    tooltip="Image to use as character reference.",
                    optional=True,
                ),
                IO.Mask.Input(
                    "character_mask",
                    tooltip="Optional mask for character reference image.",
                    optional=True,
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


class IdeogramV4(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramV4",
            display_name="Ideogram V4",
            category="partner/image/Ideogram",
            description="Generates images using the Ideogram 4.0 model from a text prompt.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt for the image generation.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=[
                        "Auto",
                        "2048x2048 (1:1)",
                        "1440x2880 (1:2)",
                        "2880x1440 (2:1)",
                        "1664x2496 (2:3)",
                        "2496x1664 (3:2)",
                        "1792x2240 (4:5)",
                        "2240x1792 (5:4)",
                        "1440x2560 (9:16)",
                        "2560x1440 (16:9)",
                        "1600x2560 (5:8)",
                        "2560x1600 (8:5)",
                        "1728x2304 (3:4)",
                        "2304x1728 (4:3)",
                        "1296x3168 (9:22)",
                        "3168x1296 (22:9)",
                        "1152x2944 (9:23)",
                        "2944x1152 (23:9)",
                        "1248x3328 (3:8)",
                        "3328x1248 (8:3)",
                        "1280x3072 (5:12)",
                        "3072x1280 (12:5)",
                    ],
                    default="Auto",
                ),
                IO.Combo.Input(
                    "rendering_speed",
                    options=["DEFAULT", "TURBO", "QUALITY"],
                    default="DEFAULT",
                    tooltip="Controls the trade-off between generation speed and quality.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    control_after_generate=True,
                    display_mode=IO.NumberDisplay.number,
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


class IdeogramPImage(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramPImage",
            display_name="Ideogram & Pruna P-Image",
            category="partner/image/Ideogram",
            description="Generates images using P-Image, Ideogram's fast text-to-image model. "
                        "Strong typography and photorealism; "
                        "supports Ideogram 4.0 structured JSON captions for exact text, "
                        "colors and layout.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text prompt. Also accepts an Ideogram 4.0 structured JSON caption "
                            "(exact colors as #RRGGBB hexes, exact text strings, bounding-box "
                            "layout) — set prompt_upsampling to OFF to use it verbatim.",
                ),
                IO.Combo.Input(
                    "quality",
                    options=["VERY_LOW", "LOW", "MEDIUM", "HIGH"],
                    default="MEDIUM",
                    tooltip="Speed/price/quality tier. MEDIUM is the everyday default; HIGH for "
                            "complex prompts, fine detail and difficult text; VERY_LOW/LOW for "
                            "drafts at scale. Difficult text renders poorly below MEDIUM.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["1K", "2K"],
                    default="1K",
                    tooltip="Output size class (exact pixels follow the aspect ratio, e.g. "
                            "16:9 gives 1280x720 at 1K and 2560x1440 at 2K). "
                            "Prefer HIGH + 2K for crisp typography.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=list(V3_RATIO_MAP.keys()),
                    default="1:1",
                    tooltip="The aspect ratio for image generation.",
                ),
                IO.Combo.Input(
                    "prompt_upsampling",
                    options=["AUTO", "ON", "OFF"],
                    default="AUTO",
                    tooltip="Expands short prompts into a detailed structured caption before "
                            "generation (the rewritten prompt is returned as final_prompt). "
                            "Set OFF when supplying your own JSON caption or exact wording.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    control_after_generate=True,
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                    tooltip="Seed for reproducible generation. With prompt_upsampling OFF, "
                            "the same seed and settings return the same image; with ON/AUTO "
                            "the prompt rewrite varies per run — reproduce a result by reusing "
                            "its final_prompt output with prompt_upsampling OFF and the same "
                            "seed.",
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(
                    "final_prompt",
                    tooltip="The prompt the image was actually generated from (the rewritten "
                            "structured caption when prompt_upsampling ran, else your prompt). "
                            "Feed it back with prompt_upsampling OFF and the same seed to "
                            "reproduce this image.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _ideogram_45_quality_input(options: list[str]) -> IO.Combo.Input:
    return IO.Combo.Input(
        "quality",
        options=options,
        default="medium",
        tooltip="Quality tier. Higher tiers cost more and take longer.",
    )


def _ideogram_45_seed_input(tooltip: str) -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        step=1,
        control_after_generate=True,
        display_mode=IO.NumberDisplay.number,
        tooltip=tooltip,
    )


def _ideogram_45_source_inputs() -> list:
    return [
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, IDEOGRAM_45_MAX_IMAGES + 1)],
                min=1,
            ),
            tooltip="Image 1 is the image to edit; images 2-5 are optional references. "
            "Refer to them in the prompt as @Image1, @Image2, ...; a batched input counts once per image.",
        ),
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Editing instructions. Supports @Image1-style references to the input images.",
        ),
    ]


def _ideogram_45_edit_inputs(with_size: bool) -> list:
    inputs = _ideogram_45_source_inputs()
    if with_size:
        inputs.extend(
            [
                IO.Combo.Input(
                    "size",
                    options=["auto", "source", *IDEOGRAM_45_EDIT_SIZES, "custom"],
                    default="auto",
                    tooltip="Output size. 'auto' picks a ~2K canvas from the images and prompt, 'source' keeps "
                    "the size of image 1 (images above ~4 MP are scaled down first), and a preset with a different "
                    "aspect ratio recomposes the scene. Select 'custom' to use the width and height below.",
                ),
                IO.Int.Input(
                    "width",
                    default=2048,
                    min=256,
                    max=IDEOGRAM_45_MAX_SIDE,
                    step=32,
                    tooltip="Custom output width. Used only when size is set to 'custom'.",
                ),
                IO.Int.Input(
                    "height",
                    default=2048,
                    min=256,
                    max=IDEOGRAM_45_MAX_SIDE,
                    step=32,
                    tooltip="Custom output height. Used only when size is set to 'custom'.",
                ),
            ]
        )
    inputs.extend(
        [
            _ideogram_45_quality_input(["very_low", "low", "medium", "high"]),
            _ideogram_45_seed_input("Seed for generation. The same images, prompt, settings and seed give the same result."),
        ]
    )
    return inputs


def _ideogram_45_context_window_inputs() -> list:
    return [
        IO.Combo.Input(
            "context_window",
            options=["none", "auto", "custom"],
            default="none",
            optional=True,
            tooltip="Region of image 1 to edit. 'none' edits the whole image. 'auto' edits a region around "
            "context_window_mask, 'custom' the region from context_window_bboxes; both keep image 1 at full size "
            "and leave the rest unchanged.",
        ),
        IO.BoundingBox.Input(
            "context_window_bboxes",
            optional=True,
            force_input=True,
            tooltip="Region of image 1 to edit, e.g. from Create Bounding Boxes. Required when context_window is set "
            "to 'custom'; not used otherwise. Several boxes are merged into one region, which is enlarged to at least "
            "256 pixels per side and an aspect ratio of 6:1. The region can be up to 4608 pixels per side and about "
            "4 MP (e.g. 2048x2048).",
        ),
        IO.Mask.Input(
            "context_window_mask",
            optional=True,
            tooltip="White marks what to edit; the edit region is placed around it. Required when context_window is "
            "set to 'auto'; not used otherwise.",
        ),
    ]


def _ideogram_46_size_inputs(options: list[str], tooltip: str) -> list:
    return [
        IO.Combo.Input("size", options=options, default="auto", tooltip=tooltip),
        IO.Int.Input(
            "width",
            default=2048,
            min=256,
            max=IDEOGRAM_46_MAX_SIDE,
            step=32,
            tooltip="Custom output width. Used only when size is set to 'custom'.",
        ),
        IO.Int.Input(
            "height",
            default=2048,
            min=256,
            max=IDEOGRAM_46_MAX_SIDE,
            step=32,
            tooltip="Custom output height. Used only when size is set to 'custom'.",
        ),
    ]


def _ideogram_46_background_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "background",
        options=["auto", "opaque", "transparent"],
        default="auto",
        tooltip="'transparent' returns the image with an alpha channel, 'opaque' forces a solid background, "
        "'auto' follows the prompt.",
    )


def _ideogram_46_edit_inputs() -> list:
    return [
        *_ideogram_45_source_inputs(),
        *_ideogram_46_size_inputs(
            ["auto", "source", *IDEOGRAM_46_SIZES, "custom"],
            "Output size. 'auto' picks a ~2K canvas from the images and prompt, 'source' keeps the size of image 1 "
            "(images above 16.7 MP or 8192 pixels per side are scaled down first), and a preset with a different "
            "aspect ratio recomposes the scene. Select 'custom' to use the width and height below.",
        ),
        _ideogram_45_quality_input(["very_low", "low", "medium", "high"]),
        _ideogram_46_background_input(),
        _ideogram_45_seed_input(
            "Seed for generation. The same images, prompt, settings and seed give the same or a very similar result."
        ),
    ]


def _ideogram_46_precise_edit_inputs() -> list:
    return [
        *_ideogram_45_source_inputs(),
        _ideogram_45_quality_input(["very_low", "low", "medium", "high"]),
        _ideogram_45_seed_input(
            "Seed for generation. The same images, prompt, settings and seed give the same or a very similar result."
        ),
        IO.Combo.Input(
            "context_window",
            options=["none", "auto", "custom"],
            default="auto",
            tooltip="Region of image 1 to edit. 'auto' edits around the mask and keeps image 1 at full size, or the "
            "whole image when no mask is connected; 'none' edits the whole image, also with a mask; 'custom' edits "
            "the region from context_window_bboxes and keeps image 1 at full size. Whole-image edits scale images "
            "above 16.7 MP or 8192 pixels per side down first.",
        ),
        IO.BoundingBox.Input(
            "context_window_bboxes",
            optional=True,
            force_input=True,
            tooltip="Region of image 1 to edit, e.g. from Create Bounding Boxes. Required when context_window is set "
            "to 'custom'; not used otherwise. Several boxes are merged into one region, which is enlarged to at least "
            "256 pixels per side and an aspect ratio of 6:1. The region can be up to 8192 pixels per side and about "
            "16.7 MP (e.g. 4096x4096).",
        ),
        IO.Mask.Input(
            "mask",
            optional=True,
            tooltip="White marks the area to edit; everything else stays unchanged.",
        ),
    ]


def _ideogram_text_to_image_prompt_input() -> IO.String.Input:
    return IO.String.Input(
        "prompt",
        multiline=True,
        default="",
        tooltip="Text prompt. Also accepts an Ideogram structured JSON caption, for example a previous final_prompt.",
    )


def _ideogram_magic_prompt_input() -> IO.Combo.Input:
    return IO.Combo.Input(
        "magic_prompt",
        options=["auto", "on", "off"],
        default="auto",
        tooltip="Rewrites the prompt into a detailed structured caption before generating; 'off' keeps your "
        "wording as literal as possible. The caption is returned as final_prompt.",
        advanced=True,
    )


def _ideogram_text_to_image_seed_input() -> IO.Int.Input:
    return _ideogram_45_seed_input(
        "Seed for generation. Text-to-image is not reproducible from the seed alone because the prompt is "
        "rewritten on every run; to reproduce an image, reuse its final_prompt with magic_prompt set to 'off' "
        "and the same seed."
    )


class IdeogramTextToImageApi(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramTextToImageApi",
            display_name="Ideogram Text to Image",
            search_aliases=["ideogram 4.6", "ideogram 4.5"],
            category="partner/image/Ideogram",
            description="Generates images from a text prompt using Ideogram 4.6 or 4.5.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "ideogram-4.6",
                            [
                                _ideogram_text_to_image_prompt_input(),
                                *_ideogram_46_size_inputs(
                                    ["auto", *IDEOGRAM_46_SIZES, "custom"],
                                    "Output size. 'auto' lets the model pick a canvas that suits the prompt. "
                                    "Select 'custom' to use the width and height below.",
                                ),
                                _ideogram_45_quality_input(["very_low", "low", "medium", "high"]),
                                _ideogram_46_background_input(),
                                _ideogram_magic_prompt_input(),
                                _ideogram_text_to_image_seed_input(),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "ideogram-4.5",
                            [
                                _ideogram_text_to_image_prompt_input(),
                                IO.Combo.Input(
                                    "size",
                                    options=["auto", *IDEOGRAM_45_SIZES],
                                    default="auto",
                                    tooltip="Output size. 'auto' lets the model pick a canvas that suits the prompt.",
                                ),
                                _ideogram_45_quality_input(["low", "medium", "high"]),
                                _ideogram_magic_prompt_input(),
                                _ideogram_text_to_image_seed_input(),
                            ],
                        ),
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(
                    "final_prompt",
                    tooltip="The structured caption the image was generated from. Feed it back with "
                    "magic_prompt set to 'off' and the same seed to reproduce the image.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class IdeogramEditApi(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramEditApi",
            display_name="Ideogram Edit",
            search_aliases=["ideogram 4.6", "ideogram 4.5"],
            category="partner/image/Ideogram",
            description="Edits or combines up to 5 images guided by a text prompt using Ideogram 4.6 or 4.5. "
            "Re-renders the whole image and can change its size or aspect ratio; "
            "use Ideogram Precise Edit to keep untouched pixels unchanged.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("ideogram-4.6", _ideogram_46_edit_inputs()),
                        IO.DynamicCombo.Option("ideogram-4.5", _ideogram_45_edit_inputs(with_size=True)),
                    ],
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


class IdeogramPreciseEditApi(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramPreciseEditApi",
            display_name="Ideogram Precise Edit",
            search_aliases=["ideogram 4.6", "ideogram 4.5"],
            category="partner/image/Ideogram",
            description="Edits an image guided by a text prompt using Ideogram 4.6 or 4.5 precise editing: only what "
            "the prompt asks for changes, untouched pixels stay identical and the output keeps the size of image 1 "
            "(large images are scaled down first). Can also edit a single region, set by a mask or bounding boxes, "
            "and return the image at full size. Accepts up to 4 reference images (3 with a mask).",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("ideogram-4.6", _ideogram_46_precise_edit_inputs()),
                        IO.DynamicCombo.Option(
                            "ideogram-4.5", _ideogram_45_edit_inputs(with_size=False) + _ideogram_45_context_window_inputs()
                        ),
                    ],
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


class IdeogramVectorGenerateApi(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramVectorGenerateApi",
            display_name="Ideogram Vector Generate SVG",
            category="partner/image/Ideogram",
            description="Generates an editable SVG from a text prompt, optionally guided by up to 5 images, "
            "using Ideogram Vector.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            model_id,
                            [
                                IO.Autogrow.Input(
                                    "images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("ref_image"),
                                        names=[f"ref_image_{i}" for i in range(1, IDEOGRAM_45_MAX_IMAGES + 1)],
                                        min=0,
                                    ),
                                    tooltip="Optional. Image 1 is the main source; images 2-5 are extra references. "
                                    "Refer to them in the prompt as @Image1, @Image2, ...; "
                                    "a batched input counts once per image.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of the SVG. Supports @Image1-style references to the input images.",
                                ),
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=IDEOGRAM_VECTOR_ASPECT_RATIOS,
                                    default="auto",
                                    tooltip="auto follows image 1, or the prompt when no image is connected.",
                                ),
                                _ideogram_45_quality_input(["low", "medium", "high"]),
                                _ideogram_45_seed_input(
                                    "Seed for generation. The same prompt, images, settings and seed give the same SVG."
                                ),
                            ],
                        )
                        for model_id in IDEOGRAM_VECTOR_MODELS
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class IdeogramVectorImageToSVGApi(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IdeogramVectorImageToSVGApi",
            display_name="Ideogram Vector Image to SVG",
            category="partner/image/Ideogram",
            description="Converts an image into an editable SVG using Ideogram Vector. "
            "Transparent areas of an image with alpha stay transparent.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            model_id,
                            [
                                IO.Image.Input("image"),
                                IO.Combo.Input(
                                    "mode",
                                    options=["simple", "default"],
                                    default="default",
                                    tooltip="simple traces fewer, larger shapes; "
                                    "default keeps finer detail.",
                                ),
                            ],
                        )
                        for model_id in IDEOGRAM_VECTOR_MODELS
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class IdeogramExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            IdeogramV3,
            IdeogramV4,
            IdeogramPImage,
            IdeogramTextToImageApi,
            IdeogramEditApi,
            IdeogramPreciseEditApi,
            IdeogramVectorGenerateApi,
            IdeogramVectorImageToSVGApi,
        ]


async def comfy_entrypoint() -> IdeogramExtension:
    return IdeogramExtension()
