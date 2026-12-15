from typing_extensions import override
from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.pixverse import (
    PixverseAspectRatio,
    PixverseQuality,
    PixverseDuration,
    PixverseMotionMode,
    PixverseV6AspectRatio,
    PixverseV6Style,
    PixverseIO,
    pixverse_templates,
)


V6_MIN_DURATION = 1
V6_MAX_DURATION = 15
V6_MAX_SUBJECTS = 8
V6_MAX_BACKGROUNDS = 2
V6_MAX_REFERENCE_VIDEOS = 2


class PixverseTemplateNode(IO.ComfyNode):
    """
    Select template for PixVerse Video generation.
    """

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseTemplateNode",
            display_name="PixVerse Template",
            category="partner/video/PixVerse",
            inputs=[
                IO.Combo.Input("template", options=list(pixverse_templates.keys())),
            ],
            outputs=[IO.Custom(PixverseIO.TEMPLATE).Output(display_name="pixverse_template")],
        )

    @classmethod
    def execute(cls, template: str) -> IO.NodeOutput:
        template_id = pixverse_templates.get(template, None)
        if template_id is None:
            raise Exception(f"Template '{template}' is not recognized.")
        return IO.NodeOutput(template_id)


class PixverseTextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseTextToVideoNode",
            display_name="PixVerse Text to Video",
            category="partner/video/PixVerse",
            description="Generates videos based on prompt and output_size.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the video generation",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=PixverseAspectRatio,
                ),
                IO.Combo.Input(
                    "quality",
                    options=PixverseQuality,
                    default=PixverseQuality.res_540p,
                ),
                IO.Combo.Input(
                    "duration_seconds",
                    options=PixverseDuration,
                ),
                IO.Combo.Input(
                    "motion_mode",
                    options=PixverseMotionMode,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed for video generation.",
                ),
                IO.String.Input(
                    "negative_prompt",
                    default="",
                    multiline=True,
                    tooltip="An optional text description of undesired elements on an image.",
                    optional=True,
                ),
                IO.Custom(PixverseIO.TEMPLATE).Input(
                    "pixverse_template",
                    tooltip="An optional template to influence style of generation, created by the PixVerse Template node.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseImageToVideoNode",
            display_name="PixVerse Image to Video",
            category="partner/video/PixVerse",
            description="Generates videos based on prompt and output_size.",
            inputs=[
                IO.Image.Input("image"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the video generation",
                ),
                IO.Combo.Input(
                    "quality",
                    options=PixverseQuality,
                    default=PixverseQuality.res_540p,
                ),
                IO.Combo.Input(
                    "duration_seconds",
                    options=PixverseDuration,
                ),
                IO.Combo.Input(
                    "motion_mode",
                    options=PixverseMotionMode,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed for video generation.",
                ),
                IO.String.Input(
                    "negative_prompt",
                    default="",
                    multiline=True,
                    tooltip="An optional text description of undesired elements on an image.",
                    optional=True,
                ),
                IO.Custom(PixverseIO.TEMPLATE).Input(
                    "pixverse_template",
                    tooltip="An optional template to influence style of generation, created by the PixVerse Template node.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseTransitionVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseTransitionVideoNode",
            display_name="PixVerse Transition Video",
            category="partner/video/PixVerse",
            description="Generates videos based on prompt and output_size.",
            inputs=[
                IO.Image.Input("first_frame"),
                IO.Image.Input("last_frame"),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Prompt for the video generation",
                ),
                IO.Combo.Input(
                    "quality",
                    options=PixverseQuality,
                    default=PixverseQuality.res_540p,
                ),
                IO.Combo.Input(
                    "duration_seconds",
                    options=PixverseDuration,
                ),
                IO.Combo.Input(
                    "motion_mode",
                    options=PixverseMotionMode,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed for video generation.",
                ),
                IO.String.Input(
                    "negative_prompt",
                    default="",
                    multiline=True,
                    tooltip="An optional text description of undesired elements on an image.",
                    optional=True,
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _pixverse6_inputs(
    *,
    aspect_ratio_options: list | None = None,
    with_multi_clip: bool = False,
    with_style: bool = True,
    prompt_tooltip: str = "Prompt for the video generation.",
    quality_tooltip: str = "Output resolution. The exact frame size depends on the aspect ratio, "
    "e.g. 720p is 1280x720 at 16:9 and 960x960 at 1:1.",
) -> list:
    inputs = [
        IO.String.Input("prompt", multiline=True, default="", tooltip=prompt_tooltip),
    ]
    if aspect_ratio_options is not None:
        inputs.append(
            IO.Combo.Input(
                "aspect_ratio",
                options=aspect_ratio_options,
                tooltip="Output aspect ratio.",
            )
        )
    inputs += [
        IO.Combo.Input(
            "quality",
            options=PixverseQuality,
            default=PixverseQuality.res_720p,
            tooltip=quality_tooltip,
        ),
        IO.Int.Input(
            "duration_seconds",
            default=5,
            min=V6_MIN_DURATION,
            max=V6_MAX_DURATION,
            tooltip="Length of the generated video in seconds.",
        ),
        IO.Boolean.Input(
            "generate_audio",
            default=True,
            tooltip="Generate a native audio track together with the video.",
        ),
    ]
    if with_multi_clip:
        inputs.append(
            IO.Boolean.Input(
                "multi_clip",
                default=False,
                tooltip="Let the model cut the video into several shots instead of one continuous take.",
            )
        )
    inputs += [
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            control_after_generate=True,
            tooltip="Seed for video generation. PixVerse records it but does not reproduce a run from it.",
        ),
        IO.String.Input(
            "negative_prompt",
            default="",
            multiline=True,
            optional=True,
            tooltip="An optional text description of undesired elements in the video.",
        ),
    ]
    if with_style:
        inputs.append(
            IO.Combo.Input(
                "style",
                options=PixverseV6Style,
                default=PixverseV6Style.none,
                optional=True,
                tooltip="An optional visual style applied to the whole video.",
            )
        )
    return inputs


def _pixverse_model_input(**kwargs) -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        "model",
        options=[IO.DynamicCombo.Option("PixVerse V6", _pixverse6_inputs(**kwargs))],
        tooltip="Model and generation settings.",
    )


class PixverseV6TextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseV6TextToVideoNode",
            display_name="PixVerse V6 Text to Video",
            category="partner/video/PixVerse",
            description="Generates a video from a text prompt with PixVerse, optionally with native audio.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "PixVerse V6",
                            _pixverse6_inputs(aspect_ratio_options=PixverseV6AspectRatio, with_multi_clip=True),
                        ),
                        IO.DynamicCombo.Option(
                            "PixVerse V6 Max",
                            _pixverse6_inputs(
                                aspect_ratio_options=PixverseV6AspectRatio,
                                with_multi_clip=True,
                                with_style=False,
                            ),
                        ),
                    ],
                    tooltip="Model and generation settings.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseV6ImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseV6ImageToVideoNode",
            display_name="PixVerse V6 Image to Video",
            category="partner/video/PixVerse",
            description="Animates an image with PixVerse, optionally with native audio. "
            "The output keeps the aspect ratio of the input image.",
            inputs=[
                IO.Image.Input("image"),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("PixVerse V6", _pixverse6_inputs(with_multi_clip=True)),
                        IO.DynamicCombo.Option("PixVerse V6 Max", _pixverse6_inputs(with_style=False)),
                    ],
                    tooltip="Model and generation settings.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseV6FirstLastFrameNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseV6FirstLastFrameNode",
            display_name="PixVerse V6 First-Last-Frame to Video",
            category="partner/video/PixVerse",
            description="Generates a video that transitions from a first frame to a last frame with PixVerse, "
            "optionally with native audio. The output keeps the aspect ratio of the first frame.",
            inputs=[
                IO.Image.Input("first_frame"),
                IO.Image.Input("last_frame"),
                _pixverse_model_input(prompt_tooltip="Prompt describing the transition."),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseV6ExtendVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseV6ExtendVideoNode",
            display_name="PixVerse V6 Extend Video",
            category="partner/video/PixVerse",
            description="Continues an existing video with PixVerse, optionally with native audio. The source must "
            "be under 40 seconds and at most 1920px on either side. The output keeps the source's resolution, so "
            "quality sets how well the continuation is rendered rather than the frame size.",
            inputs=[
                IO.Video.Input("video", tooltip="Video to continue."),
                _pixverse_model_input(
                    prompt_tooltip="Prompt describing how the video should continue.",
                    quality_tooltip="Render quality of the generated continuation: 1080p looks markedly better than "
                    "540p or 360p. It never resizes - the output keeps the source video's resolution.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixverseV6FusionVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="PixverseV6FusionVideoNode",
            display_name="PixVerse V6 Fusion (Reference to Video)",
            category="partner/video/PixVerse",
            description="Composes a video from reference subjects, backgrounds and videos with PixVerse. "
            "Place a reference in the scene by naming it in the prompt, for example "
            "'@Subject1 walks through @Background1'. Connecting a reference video switches the model to Omni mode, "
            "where the output length matches the longest reference video.",
            inputs=[
                IO.Autogrow.Input(
                    "subjects",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("subject"),
                        names=[f"subject{i}" for i in range(1, V6_MAX_SUBJECTS + 1)],
                        min=0,
                    ),
                    tooltip="Reference images of the subjects to place in the scene.",
                ),
                IO.Autogrow.Input(
                    "backgrounds",
                    template=IO.Autogrow.TemplateNames(
                        IO.Image.Input("background"),
                        names=[f"background{i}" for i in range(1, V6_MAX_BACKGROUNDS + 1)],
                        min=0,
                    ),
                    tooltip="Reference images of the scene the subjects are placed into.",
                ),
                IO.Autogrow.Input(
                    "videos",
                    template=IO.Autogrow.TemplateNames(
                        IO.Video.Input("video"),
                        names=[f"video{i}" for i in range(1, V6_MAX_REFERENCE_VIDEOS + 1)],
                        min=0,
                    ),
                    tooltip="Reference videos to borrow subjects, motion, framing or style from. "
                    "At most two, at most 15 seconds in total.",
                ),
                _pixverse_model_input(
                    aspect_ratio_options=[*[ratio.value for ratio in PixverseV6AspectRatio], "auto"],
                    prompt_tooltip="Prompt for the video generation. Refer to connected references as "
                    "@Subject1, @Background1, @Video1.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class PixVerseExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            PixverseTextToVideoNode,
            PixverseImageToVideoNode,
            PixverseTransitionVideoNode,
            PixverseTemplateNode,
            PixverseV6TextToVideoNode,
            PixverseV6ImageToVideoNode,
            PixverseV6FirstLastFrameNode,
            PixverseV6ExtendVideoNode,
            PixverseV6FusionVideoNode,
        ]


async def comfy_entrypoint() -> PixVerseExtension:
    return PixVerseExtension()
