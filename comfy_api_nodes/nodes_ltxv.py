from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


def _v25_generation_inputs(
    durations: list[str], resolutions: list[str], fps_options: list[str], tooltip: str | None
) -> list:
    return [
        IO.Combo.Input(
            "duration",
            options=durations,
            default="8",
            tooltip=tooltip,
        ),
        IO.Combo.Input(
            "resolution",
            options=resolutions,
            default="1920x1080",
        ),
        IO.Combo.Input("fps", options=fps_options, default="25"),
        IO.Boolean.Input(
            "generate_audio",
            default=True,
            tooltip="When true, the generated video will include AI-generated audio matching the scene.",
            advanced=True,
        ),
    ]


def _v25_model_combo() -> IO.DynamicCombo.Input:
    return IO.DynamicCombo.Input(
        "model",
        options=[
            IO.DynamicCombo.Option(
                "LTX-2.5 (Fast)",
                _v25_generation_inputs(
                    ["2", "3", "4", "5", "6", "8", "10", "12", "14", "16", "18", "20"],
                    [
                        "1280x720",
                        "720x1280",
                        "1920x1080",
                        "1080x1920",
                        "2560x1440",
                        "1440x2560",
                        "3840x2160",
                        "2160x3840",
                    ],
                    ["24", "25", "48", "50"],
                    "Video duration in seconds. Durations over 10s require a 720p/1080p resolution and 24/25 FPS.",
                ),
            ),
            IO.DynamicCombo.Option(
                "LTX-2.5 (Pro)",
                _v25_generation_inputs(
                    ["2", "3", "4", "5", "6", "8", "10"],
                    ["1280x720", "720x1280", "1920x1080", "1080x1920"],
                    ["24", "25", "50"],
                    "Video duration in seconds.",
                ),
            ),
        ],
    )


def _v25_seed_input() -> IO.Int.Input:
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=0xFFFFFFFF,
        control_after_generate=True,
        tooltip="Seed to determine if node should re-run; "
        "actual results are nondeterministic regardless of seed.",
    )


class Ltx25TextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApi25TextToVideo",
            display_name="LTX 2.5 Text To Video",
            category="partner/video/LTXV",
            description="Professional-quality videos with customizable duration and resolution.",
            inputs=[
                _v25_model_combo(),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class Ltx25ImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApi25ImageToVideo",
            display_name="LTX 2.5 Image To Video",
            category="partner/video/LTXV",
            description="Professional-quality videos with customizable duration and resolution based on start image.",
            inputs=[
                IO.Image.Input("image", tooltip="First frame to be used for the video."),
                _v25_model_combo(),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                ),
                _v25_seed_input(),
                IO.Image.Input(
                    "last_frame",
                    optional=True,
                    tooltip="Last frame to be used for the video.",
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


class Ltx25AudioToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApi25AudioToVideo",
            display_name="LTX 2.5 Audio To Video",
            category="partner/video/LTXV",
            description="Generate a video driven by an audio track, with an optional first frame image.",
            inputs=[
                IO.Audio.Input(
                    "audio",
                    tooltip="Audio track driving the video. Its length (2-20 seconds) sets the video duration.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "LTX-2.5 (Fast)",
                            [IO.Combo.Input("resolution", options=["1920x1080", "1080x1920"])],
                        ),
                        IO.DynamicCombo.Option(
                            "LTX-2.5 (Pro)",
                            [IO.Combo.Input("resolution", options=["1920x1080", "1080x1920"])],
                        ),
                    ],
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                ),
                _v25_seed_input(),
                IO.Image.Input(
                    "image",
                    optional=True,
                    tooltip="Optional first frame to be used for the video.",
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


class LtxVideoAlphaGenNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoAlphaGen",
            display_name="LTX Video AlphaGen",
            category="partner/video/LTXV",
            description="Extract a grayscale alpha matte (white is foreground) that matches the input video "
            "frame for frame. Use Get Video Components and Image To Mask to turn it into a mask. Audio is not kept.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Up to 10 seconds, at most 3840x2160 in either orientation.",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(display_name="matte"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LtxVideoSdrToHdrNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoSdrToHdr",
            display_name="LTX Video SDR to HDR",
            category="partner/video/LTXV",
            description="Convert an SDR video into a 10-bit HDR video (BT.2020, HLG) at the same resolution. "
            "Audio is not kept.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="At most 3840x2160 in either orientation. "
                    "Up to 273 frames at 1080p, 193 frames at 1440p and 65 frames at 4K.",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LtxVideoReframeNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoReframe",
            display_name="LTX Video Reframe",
            category="partner/video/LTXV",
            description="Reframe a video to a new resolution and aspect ratio. "
            "The areas outside the original video are generated to match it.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Up to 60 seconds and 1800 frames, each side 64-4096 pixels.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=[
                        "(720p) 720x720 (1:1)",
                        "(720p) 720x900 (4:5)",
                        "(720p) 900x720 (5:4)",
                        "(720p) 720x1280 (9:16)",
                        "(720p) 1280x720 (16:9)",
                        "(1080p) 1080x1080 (1:1)",
                        "(1080p) 1080x1350 (4:5)",
                        "(1080p) 1350x1080 (5:4)",
                        "(1080p) 1080x1920 (9:16)",
                        "(1080p) 1920x1080 (16:9)",
                    ],
                    default="(1080p) 1080x1920 (9:16)",
                ),
                IO.DynamicCombo.Input(
                    "placement",
                    options=[
                        IO.DynamicCombo.Option("center", []),
                        IO.DynamicCombo.Option("top", []),
                        IO.DynamicCombo.Option("bottom", []),
                        IO.DynamicCombo.Option("left", []),
                        IO.DynamicCombo.Option("right", []),
                        IO.DynamicCombo.Option(
                            "custom",
                            [
                                IO.Float.Input(
                                    "x",
                                    default=0.25,
                                    min=0.0,
                                    max=0.99,
                                    step=0.01,
                                    tooltip="Left edge of the video as a fraction of the output width.",
                                ),
                                IO.Float.Input(
                                    "y",
                                    default=0.25,
                                    min=0.0,
                                    max=0.99,
                                    step=0.01,
                                    tooltip="Top edge of the video as a fraction of the output height.",
                                ),
                                IO.Float.Input(
                                    "width",
                                    default=0.5,
                                    min=0.01,
                                    max=1.0,
                                    step=0.01,
                                    tooltip="Width of the video as a fraction of the output width; "
                                    "the height follows the video's aspect ratio. "
                                    "The video must stay inside the frame and can be enlarged at most 2x.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Where the original video sits in the new frame. "
                    "The video always fills one side of the frame, so an anchor moves it along the other side only.",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LtxVideoUpscaleNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoUpscale",
            display_name="LTX Video Upscale",
            category="partner/video/LTXV",
            description="Upscale a video to 1080p, 4K or 8K, keeping its aspect ratio, frame rate and audio.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Short side at least 480 pixels, at most 7680x4320 in either orientation. "
                    "Up to 2401 frames for 1080p, 601 frames for 4k and 241 frames for 8k.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["1080p", "4k", "8k"],
                    default="4k",
                    tooltip="The output is as large as fits in 1920x1080, 3840x2160 or 7680x4320 "
                    "(turned for portrait videos).",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LtxVideoCompositingNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoCompositing",
            display_name="LTX Video Compositing",
            category="partner/video/LTXV",
            description="Blend an element pasted over footage into the shot: LTX matches its light and color, "
            "softens the edges and adds contact shadows and reflections. "
            "Keeps the size, frame rate, frame count and audio.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="The rough composite: the element already placed over the footage. "
                    "20 to 60 fps, up to 20 seconds, at least 448x256 and at most 3840x2176 in either orientation. "
                    "Up to 761 frames at 1080p, 417 frames at 1440p and 185 frames at 4K.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional. Describe the finished shot: the pasted element and where it sits, "
                    "where the light comes from, and the shadows or reflections you want. "
                    "Naming another object or position makes LTX add one.",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _shot_edit_still_inputs(count: int) -> list:
    inputs = []
    for i in range(1, count + 1):
        inputs.extend(
            [
                IO.Image.Input(
                    f"image_{i}",
                    tooltip="A frame of the video with the edit painted in. Show every edit in every still.",
                ),
                IO.Int.Input(
                    f"frame_{i}",
                    default=0,
                    min=0,
                    max=240,
                    tooltip="The video frame this still was made from, counted from 0, "
                    "as in Get Image from Batch's batch_index.",
                ),
            ]
        )
    return inputs


class LtxVideoShotEditNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="LtxApiVideoShotEdit",
            display_name="LTX Video Shot Edit",
            category="partner/video/LTXV",
            description="Edit a shot from edited frames: LTX carries the change shown in the stills "
            "(recolor, remove, replace, add, relight, restyle) through the whole clip. "
            "Keeps the size, frame rate, frame count and audio.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="20 to 30 fps, up to 241 frames, at most 1920x1080 in either orientation.",
                ),
                IO.DynamicCombo.Input(
                    "stills",
                    options=[IO.DynamicCombo.Option(str(n), _shot_edit_still_inputs(n)) for n in range(1, 11)],
                    tooltip="How many edited stills to pin to the clip. One at frame 0 is enough for a continuous "
                    "shot; add one right after each cut and one where a pan reveals new content.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="Apply the edit.",
                    tooltip="Describe the edit. The stills drive the result, so the default works "
                    "when they show the edit.",
                ),
                IO.Float.Input(
                    "edit_strength",
                    default=1.0,
                    min=0.5,
                    max=1.5,
                    step=0.05,
                    display_mode=IO.NumberDisplay.number,
                    tooltip="How firmly the edit holds across the clip. Below about 0.85 edits fade back toward "
                    "the source; raise it when a relight or restyle fades.",
                ),
                _v25_seed_input(),
            ],
            outputs=[
                IO.Video.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class LtxvApiExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            Ltx25TextToVideoNode,
            Ltx25ImageToVideoNode,
            Ltx25AudioToVideoNode,
            LtxVideoAlphaGenNode,
            LtxVideoSdrToHdrNode,
            LtxVideoReframeNode,
            LtxVideoUpscaleNode,
            LtxVideoCompositingNode,
            LtxVideoShotEditNode,
        ]


async def comfy_entrypoint() -> LtxvApiExtension:
    return LtxvApiExtension()
