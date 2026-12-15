from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


def _alpha_mode_input(*, video: bool) -> IO.DynamicCombo.Input:
    """Build the alpha_mode DynamicCombo with mode-specific extra inputs."""
    select_keyframe_tooltip = (
        "First-frame keyframe mask. Beeble propagates this across the video." if video else "Grayscale keyframe mask."
    )
    custom_tooltip = (
        "Per-frame grayscale mask covering the entire video. "
        "Must have the same frame count as the source. "
        "Connect a MASK output from SAM3_TrackToMask or similar."
        if video
        else "Grayscale mask to apply."
    )
    return IO.DynamicCombo.Input(
        "alpha_mode",
        tooltip=(
            "Controls how SwitchX decides what to keep vs. regenerate. "
            "'auto' isolates the main subject automatically. "
            "'fill' regenerates the entire frame while preserving geometry. "
            "'select' propagates a first-frame keyframe across the clip. "
            "'custom' uses a per-frame alpha matte you provide."
        ),
        options=[
            IO.DynamicCombo.Option("auto", []),
            IO.DynamicCombo.Option("fill", []),
            IO.DynamicCombo.Option(
                "select",
                [IO.Mask.Input("alpha_keyframe", tooltip=select_keyframe_tooltip)],
            ),
            IO.DynamicCombo.Option(
                "custom",
                [IO.Mask.Input("alpha_mask", tooltip=custom_tooltip)],
            ),
        ],
    )


def _common_inputs(*, source: IO.Input, video: bool) -> list[IO.Input]:
    return [
        source,
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip=(
                "Text description of the desired output (max 2000 chars). "
                "At least one of 'prompt' or 'reference_image' is required."
            ),
        ),
        IO.Image.Input(
            "reference_image",
            optional=True,
            tooltip=(
                "Reference image whose look (background, lighting, costume) the result "
                "should adopt. At least one of 'reference_image' or 'prompt' is required."
            ),
        ),
        _alpha_mode_input(video=video),
        IO.Combo.Input(
            "max_resolution",
            options=["1080p", "720p"],
            default="1080p",
            tooltip="Maximum output resolution.",
        ),
        IO.Int.Input(
            "seed",
            default=0,
            min=0,
            max=2147483647,
            control_after_generate=True,
            tooltip=(
                "Seed controls whether the node should re-run; " "results are non-deterministic regardless of seed."
            ),
        ),
    ]


class BeebleSwitchXVideoEdit(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BeebleSwitchXVideoEdit",
            display_name="Beeble SwitchX Video Edit",
            category="partner/video/Beeble",
            description=(
                "Edit a video with Beeble SwitchX. Switches anything in the scene (background, "
                "lighting, costume) while preserving the original subject's pixels and motion. "
                "Provide a reference image and/or text prompt to describe the new look. "
                "Max 240 frames, max ~2.77MP per frame."
            ),
            inputs=_common_inputs(source=IO.Video.Input("video"), video=True),
            outputs=[
                IO.Video.Output(display_name="video"),
                IO.Video.Output(
                    display_name="alpha",
                    tooltip="The alpha matte Beeble used. Empty for 'fill' mode, which has no separate matte.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BeebleSwitchXImageEdit(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="BeebleSwitchXImageEdit",
            display_name="Beeble SwitchX Image Edit",
            category="partner/image/Beeble",
            description=(
                "Edit a single image with Beeble SwitchX. Switches anything in the scene "
                "(background, lighting, costume) while preserving the original subject's pixels. "
                "Provide a reference image and/or text prompt to describe the new look. "
                "Max ~2.77MP."
            ),
            inputs=_common_inputs(source=IO.Image.Input("image"), video=False),
            outputs=[
                IO.Image.Output(display_name="image"),
                IO.Mask.Output(
                    display_name="alpha",
                    tooltip="The alpha matte Beeble used. Empty for 'fill' mode, which has no separate matte.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class BeebleExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            BeebleSwitchXVideoEdit,
            BeebleSwitchXImageEdit,
        ]


async def comfy_entrypoint() -> BeebleExtension:
    return BeebleExtension()
