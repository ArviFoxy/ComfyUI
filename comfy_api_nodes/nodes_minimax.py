from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


class MinimaxTextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="MinimaxTextToVideoNode",
            display_name="MiniMax Text to Video",
            category="partner/video/MiniMax",
            description="Generates videos synchronously based on a prompt, and optional parameters.",
            inputs=[
                IO.String.Input(
                    "prompt_text",
                    multiline=True,
                    default="",
                    tooltip="Text prompt to guide the video generation",
                ),
                IO.Combo.Input(
                    "model",
                    options=["T2V-01", "T2V-01-Director"],
                    default="T2V-01",
                    tooltip="Model to use for video generation",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    step=1,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MinimaxImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="MinimaxImageToVideoNode",
            display_name="MiniMax Image to Video",
            category="partner/video/MiniMax",
            description="Generates videos synchronously based on an image and prompt, and optional parameters.",
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Image to use as first frame of video generation",
                ),
                IO.String.Input(
                    "prompt_text",
                    multiline=True,
                    default="",
                    tooltip="Text prompt to guide the video generation",
                ),
                IO.Combo.Input(
                    "model",
                    options=["I2V-01-Director", "I2V-01", "I2V-01-live"],
                    default="I2V-01",
                    tooltip="Model to use for video generation",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    step=1,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MinimaxHailuoVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="MinimaxHailuoVideoNode",
            display_name="MiniMax Hailuo 02 Video",
            category="partner/video/MiniMax",
            description="Generates videos from prompt, with optional start frame using the MiniMax Hailuo-02 model.",
            inputs=[
                IO.String.Input(
                    "prompt_text",
                    multiline=True,
                    default="",
                    tooltip="Text prompt to guide the video generation.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    step=1,
                    control_after_generate=True,
                    tooltip="The random seed used for creating the noise.",
                    optional=True,
                ),
                IO.Image.Input(
                    "first_frame_image",
                    tooltip="Optional image to use as the first frame to generate a video.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "prompt_optimizer",
                    default=True,
                    tooltip="Optimize prompt to improve generation quality when needed.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "duration",
                    options=[6, 10],
                    default=6,
                    tooltip="The length of the output video in seconds.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["768P", "1080P"],
                    default="768P",
                    tooltip="The dimensions of the video display. 1080p is 1920x1080, 768p is 1366x768.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


HAILUO_03_MAX_MODEL = "MiniMax H3 Max"
HAILUO_03_MAX_TURBO_MODEL = "MiniMax H3 Max Turbo"


def _hailuo03_model_inputs(include_ratio: bool = True, allow_adaptive: bool = True):
    inputs = [
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Text prompt for video generation.",
        ),
        IO.Combo.Input(
            "resolution",
            options=["768P", "2K"],
            tooltip="Resolution of the output video.",
        ),
    ]
    if include_ratio:
        ratio_options = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9"]
        if allow_adaptive:
            ratio_options.insert(0, "adaptive")
        inputs.append(
            IO.Combo.Input(
                "ratio",
                options=ratio_options,
                default=ratio_options[0],
                tooltip="Aspect ratio of the output video.",
            )
        )
    inputs.append(
        IO.Int.Input(
            "duration",
            default=5,
            min=4,
            max=15,
            step=1,
            tooltip="Duration of the output video in seconds (4-15).",
            display_mode=IO.NumberDisplay.slider,
        )
    )
    return inputs


def _hailuo03_max_model_inputs(include_ratio: bool = True, allow_adaptive: bool = False):
    inputs = [
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Text prompt for video generation.",
        ),
        IO.Combo.Input(
            "resolution",
            options=["480P", "768P"],
            default="768P",
            tooltip="Resolution of the output video.",
        ),
    ]
    if include_ratio:
        ratio_options = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9"]
        if allow_adaptive:
            ratio_options.insert(0, "adaptive")
        inputs.append(
            IO.Combo.Input(
                "ratio",
                options=ratio_options,
                default=ratio_options[0],
                tooltip="Aspect ratio of the output video.",
            )
        )
    inputs.extend(
        [
            IO.Int.Input(
                "duration",
                default=5,
                min=5,
                max=15,
                step=1,
                tooltip="Duration of the output video in seconds (5-15).",
                display_mode=IO.NumberDisplay.slider,
            ),
            IO.Combo.Input(
                "prompt_expansion_mode",
                options=["balanced", "quality"],
                default="balanced",
                tooltip="How much effort is spent rewriting the prompt before generation.",
            ),
        ]
    )
    return inputs


class MinimaxHailuo03TextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03TextToVideoNode",
            display_name="MiniMax H3 Text to Video",
            category="partner/video/MiniMax",
            description="Generate video from a text prompt using the MiniMax H3 models.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("MiniMax H3", _hailuo03_model_inputs(allow_adaptive=False)),
                        IO.DynamicCombo.Option(HAILUO_03_MAX_MODEL, _hailuo03_max_model_inputs()),
                        IO.DynamicCombo.Option(HAILUO_03_MAX_TURBO_MODEL, _hailuo03_max_model_inputs()),
                    ],
                    tooltip="Model to use for video generation.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=4294967295,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Random seed. The same request with the same seed gives similar, "
                    "but not guaranteed identical, results.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AIGC watermark to the video.",
                    advanced=True,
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


class MinimaxHailuo03FirstLastFrameNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03FirstLastFrameNode",
            display_name="MiniMax H3 First-Last-Frame to Video",
            category="partner/video/MiniMax",
            description="Generate video from a first frame image and an optional last frame image "
            "using the MiniMax H3 models. The aspect ratio of the video follows the supplied images.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("MiniMax H3", _hailuo03_model_inputs(include_ratio=False)),
                        IO.DynamicCombo.Option(HAILUO_03_MAX_MODEL, _hailuo03_max_model_inputs(include_ratio=False)),
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_TURBO_MODEL, _hailuo03_max_model_inputs(include_ratio=False)
                        ),
                    ],
                    tooltip="Model to use for video generation.",
                ),
                IO.Image.Input(
                    "first_frame",
                    tooltip="First frame image for the video.",
                ),
                IO.Image.Input(
                    "last_frame",
                    tooltip="Optional last frame image for the video.",
                    optional=True,
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=4294967295,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Random seed. The same request with the same seed gives similar, "
                    "but not guaranteed identical, results.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AIGC watermark to the video.",
                    advanced=True,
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


def _hailuo03_reference_inputs():
    return [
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
            tooltip="Subject or style reference images, referred to in the prompt "
            "as @Image1..@Image9 in connection order. Up to 9 images.",
        ),
        IO.Autogrow.Input(
            "reference_videos",
            template=IO.Autogrow.TemplateNames(
                IO.Video.Input("reference_video"),
                names=["video_1", "video_2", "video_3"],
                min=0,
            ),
            tooltip="Motion or scene reference videos, referred to in the prompt "
            "as @Video1..@Video3 in connection order. Up to 3 videos, "
            "2-15 seconds each, 15 seconds in total.",
        ),
        IO.Autogrow.Input(
            "reference_audios",
            template=IO.Autogrow.TemplateNames(
                IO.Audio.Input("reference_audio"),
                names=["audio_1", "audio_2", "audio_3"],
                min=0,
            ),
            tooltip="Audio references, referred to in the prompt as "
            "@Audio1..@Audio3 in connection order. Up to 3 clips, "
            "2-15 seconds each, 15 seconds in total. Cannot be used without "
            "a reference image or video.",
        ),
    ]


class MinimaxHailuo03ReferenceNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03ReferenceNode",
            display_name="MiniMax H3 Reference to Video",
            category="partner/video/MiniMax",
            description="Generate video conditioned on reference images, videos, and audio using the "
            "MiniMax H3 models. Refer to the references in the prompt by their order: "
            "@Image1, @Image2, @Video1, @Audio1, and so on.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "MiniMax H3",
                            [*_hailuo03_model_inputs(), *_hailuo03_reference_inputs()],
                        ),
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                *_hailuo03_max_model_inputs(allow_adaptive=True),
                                IO.Combo.Input(
                                    "reference_detail",
                                    options=["high", "standard"],
                                    default="standard",
                                    tooltip="Detail level at which reference images are sent. 'high' sends them at "
                                    "the largest size the model uses (up to a 2048 pixel short side); "
                                    "'standard' downsizes them to at most 2048x1024 to reduce the reference cost.",
                                ),
                                *_hailuo03_reference_inputs(),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=4294967295,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Random seed. The same request with the same seed gives similar, "
                    "but not guaranteed identical, results.",
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AIGC watermark to the video.",
                    advanced=True,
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


class MinimaxHailuo03ContextIRNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03ContextIRNode",
            display_name="MiniMax H3 Context IR (Prompt Enhancer)",
            category="partner/video/MiniMax",
            description="Analyze text and media context with MiniMax H3 Context IR and produce an enhanced, "
            "structured video prompt. Feed the output into the prompt of a MiniMax H3 video node and attach "
            "the same media there in the same order, because the enhanced prompt refers to the attached "
            "media by position.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "MiniMax H3",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of the video you intend to generate.",
                                ),
                                IO.Int.Input(
                                    "duration",
                                    default=5,
                                    min=4,
                                    max=15,
                                    step=1,
                                    tooltip="Duration of the video you intend to generate, in seconds (4-15).",
                                    display_mode=IO.NumberDisplay.slider,
                                ),
                                IO.Combo.Input(
                                    "ratio",
                                    options=["adaptive", "16:9", "4:3", "1:1", "3:4", "9:16", "21:9"],
                                    default="adaptive",
                                    tooltip="Aspect ratio of the video you intend to generate. 'adaptive' "
                                    "requires at least one image, video, or audio input.",
                                ),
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
                                    tooltip="Subject or style reference images, referred to in the prompt "
                                    "as 'Image 1'..'Image 9' in connection order. Up to 9 images.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_videos",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Video.Input("reference_video"),
                                        names=["video_1", "video_2", "video_3"],
                                        min=0,
                                    ),
                                    tooltip="Motion or scene reference videos, referred to in the prompt "
                                    "as 'Video 1'..'Video 3' in connection order. Up to 3 videos, "
                                    "2-15 seconds each, 15 seconds in total.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_audios",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Audio.Input("reference_audio"),
                                        names=["audio_1", "audio_2", "audio_3"],
                                        min=0,
                                    ),
                                    tooltip="Audio references, referred to in the prompt as "
                                    "'Audio 1'..'Audio 3' in connection order. Up to 3 clips, "
                                    "2-15 seconds each, 15 seconds in total. Cannot be used without "
                                    "a reference image or video.",
                                ),
                            ],
                        )
                    ],
                    tooltip="Model to use for prompt enhancement.",
                ),
                IO.Image.Input(
                    "first_frame",
                    tooltip="First frame of the video you intend to generate. Cannot be combined with "
                    "reference media.",
                    optional=True,
                ),
                IO.Image.Input(
                    "last_frame",
                    tooltip="Last frame of the video you intend to generate. Cannot be combined with "
                    "reference media.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.String.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MinimaxHailuo03RegenerateNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03RegenerateNode",
            display_name="MiniMax H3 Regenerate to 2K",
            category="partner/video/MiniMax",
            description="Re-render a MiniMax H3 768P output at 2K resolution. Connect the unmodified 768P "
            "video and the exact prompt used to generate it; if the original generation used first/last "
            "frames or reference media, attach the same inputs.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "MiniMax H3",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="The exact prompt used to generate the source video.",
                                ),
                                IO.Combo.Input(
                                    "resolution",
                                    options=["2K"],
                                    tooltip="Resolution to re-render the source video at.",
                                ),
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
                                    tooltip="Reference images from the original generation, in the same "
                                    "order. Up to 9 images.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_videos",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Video.Input("reference_video"),
                                        names=["video_1", "video_2", "video_3"],
                                        min=0,
                                    ),
                                    tooltip="Reference videos from the original generation, in the same "
                                    "order. Up to 3 videos, 2-15 seconds each, 15 seconds in total.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_audios",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Audio.Input("reference_audio"),
                                        names=["audio_1", "audio_2", "audio_3"],
                                        min=0,
                                    ),
                                    tooltip="Audio references from the original generation, in the same "
                                    "order. Up to 3 clips, 2-15 seconds each, 15 seconds in total. "
                                    "Cannot be used without a reference image or video.",
                                ),
                            ],
                        )
                    ],
                    tooltip="Model to use for video regeneration.",
                ),
                IO.Video.Input(
                    "video",
                    tooltip="The MiniMax H3 768P output video to re-render. Connect the unmodified output "
                    "of a MiniMax H3 video node (24 FPS, 4-15 seconds). 2K outputs cannot be used.",
                ),
                IO.Image.Input(
                    "first_frame",
                    tooltip="First frame image from the original generation, if one was used.",
                    optional=True,
                ),
                IO.Image.Input(
                    "last_frame",
                    tooltip="Last frame image from the original generation, if one was used.",
                    optional=True,
                ),
                IO.Boolean.Input(
                    "watermark",
                    default=False,
                    tooltip="Whether to add an AIGC watermark to the video.",
                    advanced=True,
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


def _hailuo03_max_seed_input(max_seed: int):
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=max_seed,
        step=1,
        display_mode=IO.NumberDisplay.number,
        control_after_generate=True,
        tooltip="Random seed. The same request with the same seed gives similar, "
        "but not guaranteed identical, results.",
    )


class MinimaxHailuo03MaxRecastNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxRecastNode",
            display_name="MiniMax H3 Max Recast",
            category="partner/video/MiniMax",
            description="Replace the people in a video with the people from reference photos, keeping the "
            "motion, camera, cuts and sound of the source video.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                IO.Video.Input(
                                    "video",
                                    tooltip="Source video, 5 to 30 seconds long; every shot must be 15 seconds "
                                    "or shorter.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("reference_image"),
                                        names=["image_1", "image_2", "image_3", "image_4"],
                                        min=1,
                                    ),
                                    tooltip="1 to 4 photos, one per new person, at least 256x256 pixels. By default "
                                    "they replace the main people in the video from left to right.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional: who becomes whom, or what else to keep or change. "
                                    "Refer to the photos as @Image1..@Image4, e.g. 'the man becomes @Image2'.",
                                ),
                                IO.Combo.Input("resolution", options=["768P", "1080P"], default="768P"),
                                IO.Boolean.Input(
                                    "enhance_realism",
                                    default=False,
                                    tooltip="More natural skin textures and better blending of the new people "
                                    "into the scene.",
                                ),
                                _hailuo03_max_seed_input(4294967295),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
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


def _hailuo03_max_extend_inputs():
    return [
        IO.Video.Input(
            "video",
            tooltip="Video to extend, 1.625 to 60 seconds long, up to 50 MB, aspect ratio between 0.4 and 2.5.",
        ),
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="What happens next. Describe the continuation, not the source. "
            "Refer to the reference audios as @Audio1..@Audio3, e.g. '@Audio1 for the voice'.",
        ),
        IO.Autogrow.Input(
            "reference_audios",
            template=IO.Autogrow.TemplateNames(
                IO.Audio.Input("reference_audio"),
                names=["audio_1", "audio_2", "audio_3"],
                min=0,
            ),
            tooltip="Optional audio references for the new footage, at least 2 seconds each and "
            "14.5 seconds in total.",
        ),
        IO.Int.Input(
            "duration",
            default=5,
            min=1,
            max=15,
            step=1,
            tooltip="Seconds of new footage to add.",
            display_mode=IO.NumberDisplay.slider,
        ),
        IO.Combo.Input("resolution", options=["480P", "768P", "1080P", "2K"], default="768P"),
        IO.Combo.Input(
            "aspect_ratio",
            options=["auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"],
            default="auto",
            tooltip="'auto' follows the source video; other values crop the video to the selected ratio.",
        ),
        IO.Combo.Input(
            "output",
            options=["extended", "continuation"],
            default="extended",
            tooltip="'extended' returns the whole video, re-rendered at the selected resolution, with the new "
            "footage. 'continuation' returns only the new footage, starting with a 1.6 second repeat of the "
            "source ending.",
        ),
        IO.Boolean.Input(
            "prompt_expansion",
            default=True,
            tooltip="Rewrite the prompt using the source video to keep the continuation consistent. "
            "Turn it off to get reproducible results for the same seed.",
            advanced=True,
        ),
        _hailuo03_max_seed_input(4294967295),
    ]


class MinimaxHailuo03MaxExtendVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxExtendVideoNode",
            display_name="MiniMax H3 Max Extend Video",
            category="partner/video/MiniMax",
            description="Continue a video with new footage guided by a prompt and optional audio references.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(HAILUO_03_MAX_MODEL, _hailuo03_max_extend_inputs()),
                        IO.DynamicCombo.Option(HAILUO_03_MAX_TURBO_MODEL, _hailuo03_max_extend_inputs()),
                    ],
                    tooltip="Model to use for video generation.",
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


class MinimaxHailuo03MaxReframeVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxReframeVideoNode",
            display_name="MiniMax H3 Max Reframe Video",
            category="partner/video/MiniMax",
            description="Adapt a video to a new aspect ratio by fitting it on a new canvas and generating the "
            "surrounding areas. The timing and sound of the source video are kept.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                IO.Video.Input("video", tooltip="Source video, 0.5 to 300 seconds long."),
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=["16:9", "9:16", "1:1", "4:3", "3:4", "21:9", "9:21"],
                                    default="9:16",
                                ),
                                IO.Combo.Input("resolution", options=["480P", "768P", "1080P"], default="768P"),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional guidance for the generated surroundings.",
                                ),
                                _hailuo03_max_seed_input(4294967295),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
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


class MinimaxHailuo03MaxInsertVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxInsertVideoNode",
            display_name="MiniMax H3 Max Insert Video",
            category="partner/video/MiniMax",
            description="Replace the part of a video between the start and resume times with a newly generated "
            "scene, guided by a prompt and optional reference images and videos.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                IO.Video.Input(
                                    "video",
                                    tooltip="Source video, up to 60 seconds long, aspect ratio between 0.4 and 2.5.",
                                ),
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
                                    tooltip="Optional reference images for the new scene, referred to in the "
                                    "prompt as @Image1..@Image9 in connection order.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_videos",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Video.Input("reference_video"),
                                        names=["video_1", "video_2", "video_3"],
                                        min=0,
                                    ),
                                    tooltip="Optional reference videos for the new scene, referred to in the "
                                    "prompt as @Video1..@Video3 in connection order. 2-15 seconds each, "
                                    "15 seconds in total.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="The new scene. A prompt or at least one reference is required; "
                                    "references without a prompt are often ignored.",
                                ),
                                IO.Float.Input(
                                    "start_time",
                                    default=2.0,
                                    min=1.625,
                                    max=60.0,
                                    step=0.001,
                                    tooltip="Second where the source video stops and the new scene begins.",
                                ),
                                IO.Float.Input(
                                    "resume_time",
                                    default=3.0,
                                    min=1.625,
                                    max=60.0,
                                    step=0.001,
                                    tooltip="Second where the source video resumes after the new scene. Must be "
                                    "after start_time and at least 1.375 seconds before the end of the video. "
                                    "The source between start_time and resume_time is removed.",
                                ),
                                IO.Int.Input(
                                    "duration",
                                    default=5,
                                    min=5,
                                    max=13,
                                    step=1,
                                    tooltip="Length of the new scene in seconds.",
                                    display_mode=IO.NumberDisplay.slider,
                                ),
                                IO.Combo.Input("resolution", options=["480P", "768P"], default="768P"),
                                IO.Boolean.Input(
                                    "color_match",
                                    default=True,
                                    tooltip="Match the colors of the new scene to the source video.",
                                    advanced=True,
                                ),
                                IO.Boolean.Input(
                                    "prompt_expansion",
                                    default=True,
                                    tooltip="Rewrite the prompt using the source video. Turn it off to get "
                                    "reproducible results for the same seed.",
                                    advanced=True,
                                ),
                                _hailuo03_max_seed_input(2147483647),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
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


class MinimaxHailuo03MaxLipSyncNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxLipSyncNode",
            display_name="MiniMax H3 Max Lip Sync",
            category="partner/video/MiniMax",
            description="Animate an image so that its mouth movements follow the audio. The video is as long as "
            "the audio.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                IO.Image.Input(
                                    "image",
                                    tooltip="Image to animate, at least 256x256 pixels, aspect ratio between "
                                    "0.4 and 2.5.",
                                ),
                                IO.Audio.Input("audio", tooltip="Audio to lip-sync to, 5 to 899 seconds long."),
                                IO.Combo.Input(
                                    "resolution",
                                    options=["480P", "768P", "1080P", "2K"],
                                    default="768P",
                                    tooltip="Output resolution. The aspect ratio is the supported one nearest "
                                    "to the image.",
                                ),
                                IO.Boolean.Input(
                                    "transcription",
                                    default=False,
                                    tooltip="Transcribe the audio to guide the lip synchronization.",
                                    advanced=True,
                                ),
                                _hailuo03_max_seed_input(2147483647),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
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


class MinimaxHailuo03MaxCameraControlNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxHailuo03MaxCameraControlNode",
            display_name="MiniMax H3 Max Camera Control",
            category="partner/video/MiniMax",
            description="Generate a video that starts from the image and moves the camera to a new angle and "
            "distance around the subject.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            HAILUO_03_MAX_MODEL,
                            [
                                IO.Image.Input(
                                    "image",
                                    tooltip="First frame of the video, at least 256x256 pixels, aspect ratio "
                                    "between 0.4 and 2.5.",
                                ),
                                IO.Load3DCamera.Input(
                                    "camera_info",
                                    optional=True,
                                    tooltip="Optional end camera, e.g. from Create Camera Info or Compose Camera Angle "
                                    "Prompt, with the image as the front view. When connected, it sets the azimuth "
                                    "and elevation.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional. When empty, the scene stays frozen and only the camera moves.",
                                ),
                                IO.Int.Input(
                                    "azimuth",
                                    default=90,
                                    min=-360,
                                    max=360,
                                    step=1,
                                    tooltip="Horizontal orbit around the subject at the end of the video, in "
                                    "degrees from the image. Positive values move the camera to the right, so the "
                                    "subject turns toward the left of the frame. It is a target: a 90 degree orbit "
                                    "often lands between 30 and 90 degrees. Ignored when camera_info is connected.",
                                ),
                                IO.Int.Input(
                                    "elevation",
                                    default=0,
                                    min=-90,
                                    max=90,
                                    step=1,
                                    tooltip="Vertical camera angle at the end of the video, in degrees. Positive "
                                    "values look down from above, negative values look up from below. Ignored when "
                                    "camera_info is connected.",
                                ),
                                IO.Float.Input(
                                    "distance",
                                    default=1.0,
                                    min=0.1,
                                    max=10.0,
                                    step=0.05,
                                    tooltip="Camera distance at the end of the video relative to the image: "
                                    "1 keeps it, below 1 moves closer, above 1 pulls back.",
                                ),
                                IO.Int.Input(
                                    "duration",
                                    default=5,
                                    min=1,
                                    max=15,
                                    step=1,
                                    display_mode=IO.NumberDisplay.slider,
                                ),
                                IO.Combo.Input("resolution", options=["480P", "768P", "1080P"], default="768P"),
                                IO.Combo.Input(
                                    "prompt_expansion_mode",
                                    options=["disabled", "balanced", "quality"],
                                    default="balanced",
                                    tooltip="How much effort is spent rewriting the prompt before generation.",
                                ),
                                _hailuo03_max_seed_input(4294967295),
                            ],
                        ),
                    ],
                    tooltip="Model to use for video generation.",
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


H3_IMAGE_MODELS = ["MiniMax-H3-Image", "MiniMax-H3-Image-Highspeed"]
H3_IMAGE_ASPECT_RATIOS = [
    "auto", "1:1", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "16:9", "9:16", "2:1", "1:2", "21:9", "9:21", "3:1", "1:3"
]
H3_IMAGE_MAX_REFERENCES = 16


def _h3_image_aspect_ratio_input():
    return IO.Combo.Input(
        "aspect_ratio",
        options=H3_IMAGE_ASPECT_RATIOS,
        default="auto",
        tooltip="With 'auto', MiniMax picks the ratio from the prompt, or follows the reference image when one "
        "is connected. Text-to-image with enhance_prompt off needs a fixed ratio.",
    )


def _h3_image_side_input(name: str):
    return IO.Int.Input(
        name,
        default=2048,
        min=512,
        max=7680,
        step=16,
        tooltip="Width x height must be 655,360 to 20,000,000 pixels with an aspect ratio of at most 3:1.",
    )


class MinimaxH3ImageNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MinimaxH3ImageNode",
            display_name="MiniMax H3 Image",
            category="partner/image/MiniMax",
            description="Generate images from text, or edit and combine up to 16 reference images, "
            "with MiniMax H3-Image. Refer to the references in the prompt by their order: @Image1, @Image2, and so on.",
            inputs=[
                IO.Combo.Input("model", options=H3_IMAGE_MODELS, default=H3_IMAGE_MODELS[0]),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="With reference images connected, the prompt can be at most 8,000 characters.",
                ),
                IO.DynamicCombo.Input(
                    "size",
                    options=[
                        IO.DynamicCombo.Option("2K", [_h3_image_aspect_ratio_input()]),
                        IO.DynamicCombo.Option("4K", [_h3_image_aspect_ratio_input()]),
                        IO.DynamicCombo.Option("custom", [_h3_image_side_input("width"), _h3_image_side_input("height")]),
                    ],
                    tooltip="2K and 4K derive the size from the aspect ratio; custom sets an exact width and height.",
                ),
                IO.Boolean.Input(
                    "enhance_prompt",
                    default=True,
                    tooltip="MiniMax rewrites the prompt into a detailed scene description before generating. "
                    "Image edits are always enhanced. When off, pick an aspect ratio or a custom size.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; "
                    "results are non-deterministic regardless of seed.",
                ),
                IO.Autogrow.Input(
                    "images",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("image"),
                        names=[f"image_{i}" for i in range(1, H3_IMAGE_MAX_REFERENCES + 1)],
                        min=0,
                    ),
                    optional=True,
                    tooltip="Optional reference images to edit or combine, referred to in the prompt as "
                    "@Image1..@Image16 in connection order. Up to 16.",
                ),
            ],
            outputs=[
                IO.Image.Output(),
                IO.String.Output("revised_prompt"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MinimaxExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MinimaxTextToVideoNode,
            MinimaxImageToVideoNode,
            # MinimaxSubjectToVideoNode,
            MinimaxHailuoVideoNode,
            MinimaxHailuo03TextToVideoNode,
            MinimaxHailuo03FirstLastFrameNode,
            MinimaxHailuo03ReferenceNode,
            MinimaxHailuo03ContextIRNode,
            MinimaxHailuo03RegenerateNode,
            MinimaxHailuo03MaxRecastNode,
            MinimaxHailuo03MaxExtendVideoNode,
            MinimaxHailuo03MaxReframeVideoNode,
            MinimaxHailuo03MaxInsertVideoNode,
            MinimaxHailuo03MaxLipSyncNode,
            MinimaxHailuo03MaxCameraControlNode,
            MinimaxH3ImageNode,
        ]


async def comfy_entrypoint() -> MinimaxExtension:
    return MinimaxExtension()
