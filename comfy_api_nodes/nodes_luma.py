import torch
from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.luma import (
    LUMA_KEYFRAME_MODE_FRACTION,
    LUMA_KEYFRAME_MODE_SECONDS,
    LumaIO,
    LumaRay32KeyframeChain,
    LumaRay32KeyframeItem,
)


def _luma2_uni1_common_inputs(max_image_refs: int) -> list:
    return [
        IO.Combo.Input(
            "style",
            options=["auto", "manga"],
            default="auto",
            tooltip="Style preset. 'auto' picks based on the prompt; "
            "'manga' applies a manga/anime aesthetic and requires a portrait "
            "aspect ratio (2:3, 9:16, 1:2, 1:3).",
        ),
        IO.Boolean.Input(
            "web_search",
            default=False,
            tooltip="Search the web for visual references before generating.",
        ),
        IO.Autogrow.Input(
            "image_ref",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, max_image_refs + 1)],
                min=0,
            ),
            optional=True,
            tooltip=f"Up to {max_image_refs} reference images for style/content guidance.",
        ),
    ]


class LumaImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaImageNode2",
            display_name="Luma UNI-1 Image",
            category="partner/image/Luma",
            description="Generate images from text using the Luma UNI-1 model.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text description of the desired image. 1–6000 characters.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "uni-1",
                            [
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=[
                                        "auto",
                                        "3:1",
                                        "2:1",
                                        "16:9",
                                        "3:2",
                                        "1:1",
                                        "2:3",
                                        "9:16",
                                        "1:2",
                                        "1:3",
                                    ],
                                    default="auto",
                                    tooltip="Output image aspect ratio. 'auto' lets "
                                    "the model pick based on the prompt.",
                                ),
                                *_luma2_uni1_common_inputs(max_image_refs=9),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "uni-1-max",
                            [
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=[
                                        "auto",
                                        "3:1",
                                        "2:1",
                                        "16:9",
                                        "3:2",
                                        "1:1",
                                        "2:3",
                                        "9:16",
                                        "1:2",
                                        "1:3",
                                    ],
                                    default="auto",
                                    tooltip="Output image aspect ratio. 'auto' lets "
                                    "the model pick based on the prompt.",
                                ),
                                *_luma2_uni1_common_inputs(max_image_refs=9),
                            ],
                        ),
                    ],
                    tooltip="Model to use for generation.",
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
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaImageEditNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaImageEditNode2",
            display_name="Luma UNI-1 Image Edit",
            category="partner/image/Luma",
            description="Edit an existing image with a text prompt using the Luma UNI-1 model.",
            inputs=[
                IO.Image.Input(
                    "source",
                    tooltip="Source image to edit.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Description of the desired edit. 1–6000 characters.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "uni-1",
                            _luma2_uni1_common_inputs(max_image_refs=8),
                        ),
                        IO.DynamicCombo.Option(
                            "uni-1-max",
                            _luma2_uni1_common_inputs(max_image_refs=8),
                        ),
                    ],
                    tooltip="Model to use for editing.",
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
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _ray32_seed_input() -> IO.Input:
    return IO.Int.Input(
        "seed",
        default=0,
        min=0,
        max=0xFFFFFFFFFFFFFFFF,
        control_after_generate=True,
        tooltip="Seed to determine if node should re-run; results are nondeterministic regardless of seed.",
    )


class LumaRay32TextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32TextToVideoNode",
            display_name="Luma Ray 3.2 Text to Video",
            category="partner/video/Luma",
            description="Generate a video from a text prompt using Luma's Ray 3.2 model.",
            inputs=[
                IO.String.Input("prompt", multiline=True, default="", tooltip="Text prompt for the video generation."),
                IO.Combo.Input("aspect_ratio", options=["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]),
                IO.Combo.Input("resolution", options=["360p", "540p", "720p", "1080p"], default="720p"),
                IO.Combo.Input("duration", options=["5s", "10s"]),
                IO.Boolean.Input(
                    "loop",
                    default=False,
                    tooltip="Make the video loop seamlessly. Only available with 5s duration.",
                ),
                _ray32_seed_input(),
            ],
            outputs=[IO.Video.Output(), IO.String.Output(display_name="generation_id")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaRay32ImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32ImageToVideoNode",
            display_name="Luma Ray 3.2 Image to Video",
            category="partner/video/Luma",
            description="Generate a video from a start and/or end frame using Luma's Ray 3.2 model. "
            "Image-anchored generations are always 5 seconds.",
            inputs=[
                IO.String.Input("prompt", multiline=True, default="", tooltip="Text prompt for the video generation."),
                IO.Combo.Input("resolution", options=["360p", "540p", "720p", "1080p"], default="720p"),
                IO.Boolean.Input(
                    "loop",
                    default=False,
                    tooltip="Make the video loop seamlessly. Not available when an end_frame is set.",
                ),
                _ray32_seed_input(),
                IO.Image.Input("start_frame", optional=True, tooltip="First frame of the generated video."),
                IO.Image.Input("end_frame", optional=True, tooltip="Last frame of the generated video."),
            ],
            outputs=[IO.Video.Output(), IO.String.Output(display_name="generation_id")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaRay32KeyframeNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32KeyframeNode",
            display_name="Luma Ray 3.2 Keyframe",
            category="partner/video/Luma",
            description="Anchor a guide image to a position on the Ray 3.2 output video timeline. Connect this to "
            "the 'keyframes' input of the Luma Ray 3.2 Keyframes to Video node; chain several together via the "
            "optional 'keyframes' input below.",
            inputs=[
                IO.Image.Input("image", tooltip="Guide image to place at the chosen moment of the output video."),
                IO.DynamicCombo.Input(
                    "position",
                    options=[
                        IO.DynamicCombo.Option(
                            "Fraction of duration (0.0-1.0)",
                            [
                                IO.Float.Input(
                                    "fraction",
                                    default=0.0,
                                    min=0.0,
                                    max=1.0,
                                    step=0.01,
                                    display_mode=IO.NumberDisplay.number,
                                    tooltip="Where in the output video this image applies " "(0.0 = start, 1.0 = end).",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "Absolute time (seconds)",
                            [
                                IO.Float.Input(
                                    "seconds",
                                    default=0.0,
                                    min=0.0,
                                    max=10.0,
                                    step=0.1,
                                    display_mode=IO.NumberDisplay.number,
                                    tooltip="Time in seconds from the start of the output video where this "
                                    "image applies.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="How to place this image on the output video's timeline.",
                ),
                IO.Custom(LumaIO.LUMA_RAY32_KEYFRAME).Input(
                    "keyframes",
                    optional=True,
                    tooltip="Optional earlier keyframes to chain with this one.",
                ),
            ],
            outputs=[IO.Custom(LumaIO.LUMA_RAY32_KEYFRAME).Output(display_name="keyframes")],
        )

    @classmethod
    def execute(
        cls,
        image: torch.Tensor,
        position: dict,
        keyframes: LumaRay32KeyframeChain | None = None,
    ) -> IO.NodeOutput:
        chain = keyframes.clone() if keyframes is not None else LumaRay32KeyframeChain()
        if position["position"] == "Absolute time (seconds)":
            mode, value = LUMA_KEYFRAME_MODE_SECONDS, float(position["seconds"])
        else:
            mode, value = LUMA_KEYFRAME_MODE_FRACTION, float(position["fraction"])
        chain.add(LumaRay32KeyframeItem(image=image, mode=mode, value=value))
        return IO.NodeOutput(chain)


class LumaRay32KeyframesToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32KeyframesToVideoNode",
            display_name="Luma Ray 3.2 Keyframes to Video",
            category="partner/video/Luma",
            description="Generate a video that interpolates through a sequence of guide images, each anchored to a "
            "position on the timeline, using Luma Ray 3.2. Build the sequence with Luma Ray 3.2 Keyframe nodes "
            "(at least 2).",
            inputs=[
                IO.String.Input("prompt", multiline=True, default="", tooltip="Text prompt for the video generation."),
                IO.Combo.Input("resolution", options=["360p", "540p", "720p", "1080p"], default="720p"),
                IO.Combo.Input("duration", options=["5s", "10s"]),
                _ray32_seed_input(),
                IO.Custom(LumaIO.LUMA_RAY32_KEYFRAME).Input(
                    "keyframes",
                    tooltip="Keyframe sequence from Luma Ray 3.2 Keyframe nodes (at least 2).",
                ),
            ],
            outputs=[IO.Video.Output(), IO.String.Output(display_name="generation_id")],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaRay32VideoEditNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32VideoEditNode",
            display_name="Luma Ray 3.2 Video Edit",
            category="partner/video/Luma",
            description="Re-render an existing video under a new prompt using Luma Ray 3.2 (restyle, relight, add "
            "or remove elements) while keeping the original motion. Source video up to 18 seconds; the edited "
            "video keeps the source's length.",
            inputs=[
                IO.Video.Input("video", tooltip="Source video to edit. Up to 18 seconds."),
                IO.String.Input("prompt", multiline=True, default="", tooltip="Describes the desired edit."),
                IO.Combo.Input("resolution", options=["360p", "540p", "720p", "1080p"], default="720p"),
                IO.Combo.Input(
                    "strength",
                    options=[
                        "auto",
                        "adhere_1",
                        "adhere_2",
                        "adhere_3",
                        "flex_1",
                        "flex_2",
                        "flex_3",
                        "reimagine_1",
                        "reimagine_2",
                        "reimagine_3",
                    ],
                    default="auto",
                    tooltip="How strongly to preserve vs. reimagine the source. 'auto' lets Ray 3.2 choose; "
                    "adhere_* preserves the most, flex_* is balanced, reimagine_* changes the most.",
                ),
                _ray32_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(display_name="generation_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaRay32VideoReframeNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32VideoReframeNode",
            display_name="Luma Ray 3.2 Video Reframe",
            category="partner/video/Luma",
            description="Change the aspect ratio of an existing video, using Luma Ray 3.2 to fill the newly "
            "exposed canvas areas. Source video up to 10 seconds. Billed per second of output.",
            inputs=[
                IO.Video.Input("video", tooltip="Source video to reframe. Up to 10 seconds."),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Describes how the newly exposed canvas areas should be filled.",
                ),
                IO.Combo.Input("aspect_ratio", options=["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]),
                IO.Combo.Input("resolution", options=["360p", "540p", "720p", "1080p"], default="720p"),
                _ray32_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(display_name="generation_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaRay32ExtendVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="LumaRay32ExtendVideoNode",
            display_name="Luma Ray 3.2 Extend Video",
            category="partner/video/Luma",
            description="Extend a previous Ray 3.2 generation forward (continue after it) or backward (lead-in "
            "before it). Connect the generation_id output of a prior Luma Ray 3.2 node."
            " Extensions are always 5 seconds.",
            inputs=[
                IO.String.Input(
                    "source_generation_id",
                    default="",
                    tooltip="generation_id of the prior Ray 3.2 video to extend."
                    " Connect the generation_id output of another Luma Ray 3.2 node.",
                ),
                IO.DynamicCombo.Input(
                    "direction",
                    options=[
                        IO.DynamicCombo.Option(
                            "Forward (continue after)",
                            [
                                IO.Boolean.Input(
                                    "loop",
                                    default=False,
                                    tooltip="Loop the extended video seamlessly (forward extend only).",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option("Backward (lead-in before)", []),
                    ],
                    tooltip="Forward continues after the prior clip; backward is prepended before it.",
                ),
                IO.String.Input("prompt", multiline=True, default="", tooltip="Text prompt for the new content."),
                IO.Combo.Input("resolution", options=["540p", "720p", "1080p"], default="720p"),
                _ray32_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
                IO.String.Output(display_name="generation_id"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LumaExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            LumaImageNode,
            LumaImageEditNode,
            LumaRay32TextToVideoNode,
            LumaRay32ImageToVideoNode,
            LumaRay32KeyframeNode,
            LumaRay32KeyframesToVideoNode,
            LumaRay32VideoEditNode,
            LumaRay32VideoReframeNode,
            LumaRay32ExtendVideoNode,
        ]


async def comfy_entrypoint() -> LumaExtension:
    return LumaExtension()
