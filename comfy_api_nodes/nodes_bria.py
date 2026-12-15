from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

BRIA_MIN_RATIO = 0.5
BRIA_MAX_RATIO = 3.0
BRIA_ASPECT_RATIOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9"]
BRIA_FIBO_2_ASPECT_RATIOS = ["16:10", "10:16", "2:1", "1:2", "21:9", "9:21", "3:1", "1:3", "4:1", "1:4", "5:1", "1:5"]


class BriaImageEditNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaImageEditNode",
            display_name="Bria FIBO 2.0 Image Edit",
            category="partner/image/Bria",
            description="Edit images using Bria FIBO 2.0.",
            inputs=[
                IO.Combo.Input("model", options=["FIBO"]),
                IO.Image.Input("image"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Instruction to edit image",
                ),
                IO.String.Input("negative_prompt", multiline=True, default=""),
                IO.String.Input(
                    "structured_prompt",
                    multiline=True,
                    default="",
                    tooltip="A string containing the structured edit prompt in JSON format. "
                    "Use this instead of usual prompt for precise, programmatic control.",
                ),
                IO.Int.Input(
                    "seed",
                    default=1,
                    min=1,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                ),
                IO.Float.Input(
                    "guidance_scale",
                    default=3,
                    min=3,
                    max=5,
                    step=0.01,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Higher value makes the image follow the prompt more closely.",
                ),
                IO.Int.Input(
                    "steps",
                    default=50,
                    min=20,
                    max=50,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("prompt_content_moderation", default=False),
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=True),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
                IO.Mask.Input(
                    "mask",
                    tooltip="If omitted, the edit applies to the entire image.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(display_name="structured_prompt"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaRemoveImageBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaRemoveImageBackground",
            display_name="Bria Remove Image Background",
            category="partner/image/Bria",
            description="Remove the background from an image using Bria RMBG 2.0 or RMBG 3.0.",
            inputs=[
                IO.Image.Input("image"),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=True),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "the same image always gives the same result regardless of seed.",
                ),
                IO.Combo.Input("model", options=["RMBG2", "RMBG3"], default="RMBG2", optional=True),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaGenFill(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaGenFill",
            display_name="Bria Generative Fill",
            category="partner/image/Bria",
            description="Generate objects or scenery inside a masked region of an image using Bria.",
            inputs=[
                IO.Image.Input("image"),
                IO.Mask.Input(
                    "mask",
                    tooltip="White areas are filled with generated content, black areas are preserved. "
                    "The mask is binarized before sending, so partially painted areas count as white. "
                    "Must have the same aspect ratio as the image.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Description of what to generate inside the masked region.",
                ),
                IO.String.Input("negative_prompt", multiline=True, default=""),
                IO.Boolean.Input(
                    "refine_prompt",
                    default=True,
                    tooltip="Automatically adjust the prompt for better results; "
                    "disable to use the prompt exactly as written.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=1,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("prompt_content_moderation", default=False),
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=False),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaEraser(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaEraser",
            display_name="Bria Eraser",
            category="partner/image/Bria",
            description="Remove objects or areas outlined by a mask from an image using Bria.",
            inputs=[
                IO.Image.Input("image"),
                IO.Mask.Input(
                    "mask",
                    tooltip="White areas are erased, black areas are preserved. "
                    "The mask is binarized before sending, so partially painted areas count as white. "
                    "Must have the same aspect ratio as the image.",
                ),
                IO.Combo.Input(
                    "mask_type",
                    options=["manual", "automatic"],
                    tooltip="manual for hand-drawn or brush masks, "
                    "automatic for masks produced by segmentation models such as SAM.",
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=False),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaExpandImage(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaExpandImage",
            display_name="Bria Expand Image",
            category="partner/image/Bria",
            description="Expand an image beyond its borders with generated content using Bria.",
            inputs=[
                IO.Image.Input("image"),
                IO.DynamicCombo.Input(
                    "expand_mode",
                    options=[
                        *[IO.DynamicCombo.Option(ratio, []) for ratio in BRIA_ASPECT_RATIOS],
                        IO.DynamicCombo.Option(
                            "custom_ratio",
                            [
                                IO.Int.Input(
                                    "ratio_width",
                                    default=21,
                                    min=1,
                                    max=100,
                                    tooltip="Width side of the target ratio: 21 and 9 give 21:9.",
                                ),
                                IO.Int.Input(
                                    "ratio_height",
                                    default=9,
                                    min=1,
                                    max=100,
                                    tooltip="Height side of the target ratio: 21 and 9 give 21:9. "
                                    f"Bria only accepts width/height between {BRIA_MIN_RATIO} and "
                                    f"{BRIA_MAX_RATIO}, so anything taller than 1:2 needs the manual mode.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "manual",
                            [
                                IO.Int.Input("canvas_width", default=1000, min=64, max=5000),
                                IO.Int.Input("canvas_height", default=1000, min=64, max=5000),
                                IO.Int.Input(
                                    "image_width",
                                    default=500,
                                    min=1,
                                    max=5000,
                                    tooltip="Width of the original image inside the canvas.",
                                ),
                                IO.Int.Input(
                                    "image_height",
                                    default=500,
                                    min=1,
                                    max=5000,
                                    tooltip="Height of the original image inside the canvas.",
                                ),
                                IO.Int.Input(
                                    "image_x",
                                    default=250,
                                    min=-5000,
                                    max=5000,
                                    tooltip="X position of the image's top-left corner inside the canvas; "
                                    "may fall outside the canvas, cropping the image.",
                                ),
                                IO.Int.Input(
                                    "image_y",
                                    default=250,
                                    min=-5000,
                                    max=5000,
                                    tooltip="Y position of the image's top-left corner inside the canvas; "
                                    "may fall outside the canvas, cropping the image.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Target shape of the expanded image: a preset aspect ratio, a custom ratio, "
                    "or manual placement of the original image on a canvas. "
                    "Manual is the only mode that can reach a canvas taller than 1:2.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional description of the expanded scene; "
                    "when empty, Bria generates one from the image.",
                ),
                IO.String.Input("negative_prompt", multiline=True, default=""),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=1,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("prompt_content_moderation", default=False),
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=False),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(display_name="prompt", tooltip="The prompt used for the expansion; "
                                 "auto-generated by Bria when the prompt input is empty."),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaIncreaseResolution(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaIncreaseResolution",
            display_name="Bria Increase Resolution",
            category="partner/image/Bria",
            description="Upscale an image by 2x or 4x using Bria, preserving the original content.",
            inputs=[
                IO.Image.Input("image"),
                IO.Combo.Input(
                    "desired_increase",
                    options=["2", "4"],
                    tooltip="Resolution multiplier. The output must fit within 8192 pixels on each side.",
                ),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=False,
                    tooltip="Automatically lower the multiplier, and downscale the input image if that is "
                    "still not enough, when the output would exceed the limit.",
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=False),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaUpscaleExact(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaUpscaleExact",
            display_name="Bria Upscale Exact",
            category="partner/image/Bria",
            description="Upscale an image up to 4x with Bria Upscale Exact, which keeps the original detail. "
            "Input up to 16.8 megapixels, output up to 70 megapixels.",
            inputs=[
                IO.Image.Input("image"),
                IO.Float.Input(
                    "upscale_factor",
                    default=2.0,
                    min=1.0,
                    max=4.0,
                    step=0.1,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="Factor to multiply the image width and height by. "
                    "The output is limited to 70 megapixels.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=1,
                    max=4294967295,
                    control_after_generate=True,
                    tooltip="Seed controls the fine details the model adds; "
                    "the same seed and image give the same result.",
                ),
                IO.Boolean.Input(
                    "auto_downscale",
                    default=False,
                    tooltip="Lower the factor when the output would exceed 70 megapixels, "
                    "and downscale images over 16.8 megapixels first.",
                ),
                IO.DynamicCombo.Input(
                    "moderation",
                    options=[
                        IO.DynamicCombo.Option("false", []),
                        IO.DynamicCombo.Option(
                            "true",
                            [
                                IO.Boolean.Input("visual_input_moderation", default=False),
                                IO.Boolean.Input("visual_output_moderation", default=False),
                            ],
                        ),
                    ],
                    tooltip="Moderation settings",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaRemoveVideoBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaRemoveVideoBackground",
            display_name="Bria Remove Video Background",
            category="partner/video/Bria",
            description="Remove the background from a video using Bria. ",
            inputs=[
                IO.Video.Input("video"),
                IO.Combo.Input(
                    "background_color",
                    options=[
                        "Black",
                        "White",
                        "Gray",
                        "Red",
                        "Green",
                        "Blue",
                        "Yellow",
                        "Cyan",
                        "Magenta",
                        "Orange",
                    ],
                    tooltip="Background color for the output video.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaVideoGreenScreen(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaVideoGreenScreen",
            display_name="Bria Video Green Screen",
            category="partner/video/Bria",
            description="Replace a video's background with a solid chroma-key screen using Bria.",
            inputs=[
                IO.Video.Input("video"),
                IO.Combo.Input(
                    "green_shade",
                    options=["broadcast_green", "chroma_green", "blue_screen"],
                    tooltip="Solid chroma-key shade applied behind the foreground: "
                    "broadcast_green (#00B140), chroma_green (#00FF00), or blue_screen (#0000FF).",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaVideoReplaceBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaVideoReplaceBackground",
            display_name="Bria Video Replace Background",
            category="partner/video/Bria",
            description="Replace a video's background with a supplied image or video using Bria. "
            "The output keeps the foreground's resolution and frame rate; a background with a "
            "different aspect ratio is stretched to fit, so match it for undistorted results.",
            inputs=[
                IO.Video.Input("video", tooltip="Foreground video whose background is replaced."),
                IO.Image.Input(
                    "background_image",
                    optional=True,
                    tooltip="Background image to composite behind the foreground. "
                    "Provide either a background image or a background video, not both.",
                ),
                IO.Video.Input(
                    "background_video",
                    optional=True,
                    tooltip="Background video to composite behind the foreground. "
                    "Provide either a background image or a background video, not both.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaTransparentVideoBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaTransparentVideoBackground",
            display_name="Bria Remove Video Background (Transparent)",
            category="partner/video/Bria",
            description="Remove the background from a video using Bria and return the cut-out frames "
            "plus an alpha mask. Connect both to a compositing node, or feed them to Save WEBM to "
            "write a transparent video.",
            inputs=[
                IO.Video.Input("video"),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
            ],
            outputs=[
                IO.Image.Output(display_name="images"),
                IO.Mask.Output(display_name="mask"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


BRIA_LIGHT_TYPES = [
    "midday",
    "blue hour light",
    "low-angle sunlight",
    "sunrise light",
    "spotlight on subject",
    "overcast light",
    "soft overcast daylight lighting",
    "cloud-filtered lighting",
    "fog-diffused lighting",
    "moonlight lighting",
    "starlight nighttime",
    "soft bokeh lighting",
    "harsh studio lighting",
]
BRIA_LIGHT_DIRECTIONS = ["front", "side", "bottom", "top-down"]
BRIA_SEASONS = ["spring", "summer", "autumn", "winter"]
BRIA_MAX_REFERENCE_IMAGES = 10
BRIA_MAX_PRODUCT_IMAGES = 3
BRIA_FIBO_EDIT_NOTE = (
    "Bria re-renders the whole frame at about 1 megapixel, so the result is not pixel-aligned with the input."
)


def _moderation_combo(*flags: str) -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        "moderation",
        options=[
            IO.DynamicCombo.Option("false", []),
            IO.DynamicCombo.Option("true", [IO.Boolean.Input(flag, default=False) for flag in flags]),
        ],
        tooltip="Moderation settings",
    )


def _structured_prompt_output() -> IO.String.Output:
    return IO.String.Output(
        id="structured_prompt",
        display_name="structured_prompt",
        tooltip="Structured description of the edited image, for a follow-up edit with Bria FIBO 2.0 Image Edit.",
    )


class BriaImageGenerate(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaImageGenerate",
            display_name="Bria FIBO 2.0 Image Generate",
            category="partner/image/Bria",
            description="Generate an image from a text prompt, a reference image or a structured prompt "
            "using Bria FIBO 2.0.",
            inputs=[
                IO.String.Input("prompt", multiline=True, default=""),
                IO.String.Input(
                    "structured_prompt",
                    multiline=True,
                    default="",
                    tooltip="JSON structured prompt from a previous Bria FIBO result. With the same seed it "
                    "recreates that image; change the JSON or add a prompt to refine it.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=BRIA_ASPECT_RATIOS + BRIA_FIBO_2_ASPECT_RATIOS,
                    default="1:1",
                    tooltip="16:10 and the ratios after it need 1MP and exactly one of prompt or structured_prompt.",
                ),
                IO.Combo.Input("resolution", options=["1MP", "4MP"]),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=1,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                ),
                _moderation_combo("prompt_content_moderation", "visual_input_moderation", "visual_output_moderation"),
                IO.Image.Input(
                    "image",
                    optional=True,
                    tooltip="Reference image to draw on. The result is a new image at the selected aspect ratio, "
                    "not an edit of this one.",
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(
                    id="structured_prompt",
                    display_name="structured_prompt",
                    tooltip="Structured description of the generated image, to recreate or refine it with this node.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaEraseByText(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaEraseByText",
            display_name="Bria Erase by Text",
            category="partner/image/Bria",
            description="Remove an object named in plain text from an image using Bria. " + BRIA_FIBO_EDIT_NOTE,
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "object_name",
                    default="",
                    tooltip="Name of the object to remove, such as 'the lamp'. Several objects can be named "
                    "at once, such as 'the phone and the pencils'. Naming something that is not in the "
                    "picture still returns, and bills, a re-rendered image.",
                ),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaAddObject(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaAddObject",
            display_name="Bria Add Object",
            category="partner/image/Bria",
            description="Insert an object described in plain text into an image using Bria. " + BRIA_FIBO_EDIT_NOTE,
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "instruction",
                    multiline=True,
                    default="",
                    tooltip="What to add and where, such as 'Place a red vase with flowers on the table'.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Bria takes no seed here and re-imagines the edit on each call, so repeated runs can differ. The value is never sent: it only changes this node's cache key, so that an otherwise identical graph runs the edit again instead of returning the cached result.",
                ),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaReplaceObject(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaReplaceObject",
            display_name="Bria Replace Object",
            category="partner/image/Bria",
            description="Swap an object in an image for another one described in plain text using Bria. "
            + BRIA_FIBO_EDIT_NOTE,
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "instruction",
                    multiline=True,
                    default="",
                    tooltip="What to replace with what, such as 'Replace the red apple with a green pear'.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Bria takes no seed here and re-imagines the edit on each call, so repeated runs can differ. The value is never sent: it only changes this node's cache key, so that an otherwise identical graph runs the edit again instead of returning the cached result.",
                ),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaRelight(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaRelight",
            display_name="Bria Relight",
            category="partner/image/Bria",
            description="Change the lighting atmosphere and direction of an image using Bria. "
            + BRIA_FIBO_EDIT_NOTE,
            inputs=[
                IO.Image.Input("image"),
                IO.Combo.Input(
                    "light_type",
                    options=BRIA_LIGHT_TYPES,
                    tooltip="Lighting atmosphere to apply.",
                ),
                IO.Combo.Input(
                    "light_direction",
                    options=BRIA_LIGHT_DIRECTIONS,
                    tooltip="Where the light comes from. Hard-light atmospheres such as midday, "
                    "spotlight on subject and harsh studio lighting react to it the most.",
                ),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaRestorePhoto(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaRestorePhoto",
            display_name="Bria Restore Photo",
            category="partner/image/Bria",
            description="Repair an old or damaged photograph with Bria: grain, scratches and blur go, and "
            "age-related color casts are neutralized. Card mounts and studio borders may be cropped away and "
            "faces are re-drawn. " + BRIA_FIBO_EDIT_NOTE + " Use Bria Increase Resolution to enlarge instead.",
            inputs=[
                IO.Image.Input("image"),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaReseason(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaReseason",
            display_name="Bria Reseason",
            category="partner/image/Bria",
            description="Move an image to another season with Bria. The whole scene is re-rendered, so "
            "scenery can change beyond the season itself. " + BRIA_FIBO_EDIT_NOTE,
            inputs=[
                IO.Image.Input("image"),
                IO.Combo.Input("season", options=BRIA_SEASONS, tooltip="Season to apply."),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output(), _structured_prompt_output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaEraseForeground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaEraseForeground",
            display_name="Bria Erase Foreground",
            category="partner/image/Bria",
            description="Remove the foreground of an image with Bria and generate a background in its place. "
            "Everything Bria reads as foreground goes, not only people. The untouched pixels are preserved, "
            "but the output is re-rendered at a standard size close to 1 megapixel.",
            inputs=[
                IO.Image.Input("image"),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaReplaceImageBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaReplaceImageBackground",
            display_name="Bria Replace Image Background",
            category="partner/image/Bria",
            description="Replace the background of an image with Bria, described by a prompt or guided by "
            "reference images. The subject's pixels are preserved; the background is generated around them.",
            inputs=[
                IO.Image.Input("image"),
                IO.DynamicCombo.Input(
                    "background",
                    options=[
                        IO.DynamicCombo.Option(
                            "prompt",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of the new background. A hex color code such as "
                                    "#FF5733 produces a solid color background.",
                                ),
                                IO.Combo.Input(
                                    "mode",
                                    options=["high_control", "base", "fast"],
                                    tooltip="high_control follows the prompt most closely, base is a "
                                    "balanced default and fast trades detail for speed.",
                                ),
                                IO.Boolean.Input(
                                    "refine_prompt",
                                    default=True,
                                    tooltip="Rewrite the prompt for better results, which also translates "
                                    "non-English prompts. Turn it off to send the prompt exactly as written.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "reference images",
                            [
                                IO.Autogrow.Input(
                                    "ref_images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("ref_image"),
                                        names=[f"ref_image_{i}" for i in range(1, BRIA_MAX_REFERENCE_IMAGES + 1)],
                                        min=1,
                                    ),
                                    tooltip=f"1-{BRIA_MAX_REFERENCE_IMAGES} images guiding the new background; "
                                    "they do not need to share a size. Every reference changes the result, so "
                                    "a few consistent ones beat many conflicting ones. A batched input counts "
                                    "once per image.",
                                ),
                                IO.Boolean.Input(
                                    "enhance_ref_images",
                                    default=True,
                                    tooltip="Extra processing of the reference images for better results.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Describe the new background with a prompt, or guide it with reference images.",
                ),
                IO.Boolean.Input(
                    "original_quality",
                    default=False,
                    tooltip="Return the input's exact pixel size instead of scaling the result to about "
                    "1 megapixel. A large input then returns a large image.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="The same seed usually returns the same background; the automatic prompt "
                    "refinement can still vary it.",
                ),
                _moderation_combo(
                    "prompt_content_moderation", "visual_input_moderation", "visual_output_moderation"
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output(
                    id="refined_prompt",
                    display_name="refined_prompt",
                    tooltip="The prompt Bria generated from, empty on the reference-image path.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _product_inputs(subject: str, tooltip: str) -> list:
    return [
        IO.Image.Input("person_image"),
        IO.Autogrow.Input(
            f"{subject}_images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input(f"{subject}_image"),
                names=[f"{subject}_image_{i}" for i in range(1, BRIA_MAX_PRODUCT_IMAGES + 1)],
                min=1,
            ),
            tooltip=tooltip,
        ),
        IO.String.Input(
            "instruction",
            multiline=True,
            default="",
            tooltip="Optional extra direction added to Bria's built-in instruction, such as which hand to use "
            "or which way the label faces.",
        ),
        IO.Combo.Input(
            "aspect_ratio",
            options=["auto"] + BRIA_ASPECT_RATIOS,
            tooltip="auto keeps the person photo's framing at about 1 megapixel. A fixed ratio returns 0.6 to 1 "
            "megapixel, for example 768x1024 for 3:4.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=1,
            max=2147483647,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
        ),
        _moderation_combo("visual_output_moderation"),
    ]


class BriaGuidedRemoveBackground(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaGuidedRemoveBackground",
            display_name="Bria Guided Remove Background",
            category="partner/image/Bria",
            description="Remove the background from an image with Bria, keeping what the prompt describes. "
            "The original pixels come back at full resolution with a new alpha channel. For a plain cutout, "
            "Bria Remove Image Background costs less.",
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="What to keep, drop or narrow to, such as 'the person with the mat and the plant', "
                    "'the woman at her desk without the lamp' or 'only the chair'. A prompt that matches nothing "
                    "returns a fully transparent image.",
                ),
                _moderation_combo("visual_input_moderation", "visual_output_moderation"),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaProductHolding(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaProductHolding",
            display_name="Bria Product Holding",
            category="partner/image/Bria",
            description="Put a product in a person's hands with Bria. The person's identity, pose and background "
            "are kept and the scene is re-rendered at about 1 megapixel.",
            inputs=_product_inputs(
                "product",
                f"1-{BRIA_MAX_PRODUCT_IMAGES} images of one product: the product itself, its packaging, another "
                "angle or a companion item. A batched input counts once per image. Transparent areas are treated "
                "as white.",
            ),
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaVirtualTryOn(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaVirtualTryOn",
            display_name="Bria Virtual Try-On",
            category="partner/image/Bria",
            description="Dress a person in garments or accessories with Bria. The person's identity, pose and "
            "background are kept and the scene is re-rendered at about 1 megapixel.",
            inputs=_product_inputs(
                "garment",
                f"1-{BRIA_MAX_PRODUCT_IMAGES} garments or accessories worn together, each replacing the matching "
                "item the person wears. A batched input counts once per image. Transparent areas are treated "
                "as white.",
            ),
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaVideoEraser(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BriaVideoEraser",
            display_name="Bria Video Eraser",
            category="partner/video/Bria",
            description="Erase whatever a per-frame mask covers from a video with Bria and fill the gap in. "
            "The mask must be white on what should go and black elsewhere. Bria accepts clips of at most "
            "5.1 seconds at 20 to 30 frames per second with even pixel dimensions; audio is kept by default. "
            "The returned clip can be a few frames shorter than the input.",
            inputs=[
                IO.Video.Input("video", tooltip="Clip to erase from."),
                IO.Mask.Input(
                    "mask",
                    optional=True,
                    tooltip="One mask per frame of the video, white where the object to erase is. "
                    "Provide either a mask or a mask video, not both.",
                ),
                IO.Video.Input(
                    "mask_video",
                    optional=True,
                    tooltip="An already encoded mask video with the same dimensions and frame count as the "
                    "video. Provide either a mask or a mask video, not both.",
                ),
                IO.Boolean.Input("preserve_audio", default=True, tooltip="Keep the input's audio track."),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BriaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            BriaImageEditNode,
            BriaImageGenerate,
            BriaRemoveImageBackground,
            BriaGenFill,
            BriaEraser,
            BriaExpandImage,
            BriaIncreaseResolution,
            BriaUpscaleExact,
            BriaRemoveVideoBackground,
            BriaVideoGreenScreen,
            BriaVideoReplaceBackground,
            BriaTransparentVideoBackground,
            BriaEraseByText,
            BriaAddObject,
            BriaReplaceObject,
            BriaRelight,
            BriaRestorePhoto,
            BriaReseason,
            BriaEraseForeground,
            BriaReplaceImageBackground,
            BriaGuidedRemoveBackground,
            BriaProductHolding,
            BriaVirtualTryOn,
            BriaVideoEraser,
        ]


async def comfy_entrypoint() -> BriaExtension:
    return BriaExtension()
