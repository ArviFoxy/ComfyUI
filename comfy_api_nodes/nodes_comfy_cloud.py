from typing import ClassVar


from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.comfy_cloud import (
    ComfyCloudWorkflow,
)


def _with_input_sockets(inputs: list[IO.Input]) -> list[IO.Input]:
    for input_spec in inputs:
        if isinstance(input_spec, IO.WidgetInput):
            input_spec.socketless = False
    return inputs


def _cloud_schema(
    node_id: str,
    display_name: str,
    summary: str,
    category: str,
    inputs: list[IO.Input],
    output: IO.Output,
) -> IO.Schema:
    """Every Comfy Cloud node is the same schema but for its id, name, blurb, category,
    inputs and output type, so they are all built here."""
    return IO.Schema(
        node_id=node_id,
        display_name=display_name,
        category=category,
        description=summary,
        inputs=_with_input_sockets(inputs),
        outputs=[output],
        hidden=[IO.Hidden.unique_id],
    )


_ASPECT_RATIOS = ["1:1", "3:4", "2:3", "3:2", "4:3", "16:9", "9:16", "21:9"]
_VIDEO_RESOLUTIONS = ["480p", "720p"]
_MINIMAX_MUSIC3_QUALITIES = ["V0", "128k", "320k"]
_UINT64_MAX = 0xFFFFFFFFFFFFFFFF
_NEGATIVE_PROMPT_TOOLTIP = "Leave empty to keep the negative prompt this pipeline was tuned with."


def _prompt_input(name: str = "prompt") -> IO.String.Input:
    return IO.String.Input(name, multiline=True, default="")


def _negative_prompt_input() -> IO.String.Input:
    return IO.String.Input(
        "negative_prompt", multiline=True, default="", tooltip=_NEGATIVE_PROMPT_TOOLTIP
    )


def _aspect_ratio_input(default: str = "1:1") -> IO.Combo.Input:
    return IO.Combo.Input("aspect_ratio", options=_ASPECT_RATIOS, default=default)


def _megapixels_input() -> IO.Float.Input:
    # Resolution Selector graphs take a ratio and pixel budget rather than raw dimensions.
    return IO.Float.Input(
        "megapixels", default=1.0, min=0.1, max=16.0, step=0.1,
        tooltip="Total pixel budget. 1.0 is about 1024x1024 at a square ratio.",
    )


def _seed_input(maximum: int = _UINT64_MAX) -> IO.Int.Input:
    return IO.Int.Input("seed", default=42, min=0, max=maximum, control_after_generate=True)


def _video_resolution_input(advanced: bool = True) -> IO.Combo.Input:
    return IO.Combo.Input(
        "resolution",
        options=_VIDEO_RESOLUTIONS,
        default="480p",
        advanced=advanced,
        tooltip="Frame size budget. 720p costs roughly twice the GPU-seconds of 480p.",
    )


def _image_schema(cls: type[IO.ComfyNode], inputs: list[IO.Input]) -> IO.Schema:
    return _cloud_schema(
        cls.node_id, cls.display_name, cls.summary, "comfy cloud/image", inputs, IO.Image.Output()
    )


class ComfyCloudFlux2TextToImageNode(IO.ComfyNode):
    node_id = "ComfyCloudFlux2TextToImageNode"
    display_name = "Comfy Cloud Flux 2 Text to Image"
    summary = (
        "Generates an image from a text prompt with Flux 2 dev. Turbo swaps in the chosen LoRA "
        "and a short schedule, trading a little fidelity for a much quicker run; switch it off "
        "for the full-length dev pass with no LoRA."
    )

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _image_schema(
            cls,
            [
                _prompt_input(),
                _seed_input(),
                _aspect_ratio_input(),
                _megapixels_input(),
                IO.Boolean.Input(
                    "turbo",
                    default=True,
                    tooltip="Run the Turbo LoRA on a short schedule, trading a little fidelity "
                            "for a much quicker run. Off runs the full dev pass with no LoRA.",
                ),
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ComfyCloudZImageTurboNode(IO.ComfyNode):
    node_id = "ComfyCloudZImageTurboNode"
    display_name = "Comfy Cloud Z-Image Turbo Text to Image"
    summary = (
        "Generates an image from a text prompt with Z-Image Turbo in 8 steps. One of the "
        "quickest and cheapest nodes here, which makes it the one to iterate on."
    )

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _image_schema(
            cls,
            [
                _prompt_input(),
                _seed_input(),
                _aspect_ratio_input(),
                _megapixels_input(),
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class _ComfyCloudMageFlowNode(IO.ComfyNode):
    """Mage-Flow text to image. The base and turbo graphs are the same pipeline at
    two schedule lengths, so they differ only in their step and cfg defaults and
    which checkpoints load."""

    workflow: ClassVar[ComfyCloudWorkflow]
    node_id: ClassVar[str]
    display_name: ClassVar[str]
    summary: ClassVar[str]

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _image_schema(
            cls,
            [
                _prompt_input(),
                _negative_prompt_input(),
                _seed_input(),
                _aspect_ratio_input(),
                _megapixels_input(),
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ComfyCloudMageFlowTextToImageNode(_ComfyCloudMageFlowNode):
    workflow = "mage-flow/text-to-image"
    node_id = "ComfyCloudMageFlowTextToImageNode"
    display_name = "Comfy Cloud Mage Flow Text to Image"
    summary = (
        "Generates an image from a text prompt with Mage-Flow over a full 30-step pass. "
        "It takes a negative prompt, which the distilled turbo variant cannot use well."
    )


class ComfyCloudMageFlowTurboTextToImageNode(_ComfyCloudMageFlowNode):
    workflow = "mage-flow-turbo/text-to-image"
    node_id = "ComfyCloudMageFlowTurboTextToImageNode"
    display_name = "Comfy Cloud Mage Flow Turbo Text to Image"
    summary = (
        "Generates an image from a text prompt with distilled Mage-Flow in 4 steps at cfg 1. "
        "Roughly a seventh of the GPU time of the full pass, which makes it the one to iterate on."
    )


class ComfyCloudMiniMaxMusic3TextToAudioNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _cloud_schema(
            "ComfyCloudMiniMaxMusic3TextToAudioNode",
            "Comfy Cloud MiniMax Music 3 Text to Audio",
            (
                "Generates a full song from a description with MiniMax Music 3. The prompt "
                "carries the style, instrumentation and mood; lyrics are sung rather than "
                "described, and an empty lyric leaves the track instrumental."
            ),
            "comfy cloud/audio",
            [
                _prompt_input(),
                IO.String.Input(
                    "lyrics", multiline=True, default="",
                    tooltip="Words to sing. Leave empty for an instrumental.",
                ),
                # SeedNode caps at int64, below the uint64 the other graphs take.
                _seed_input(0x7FFFFFFFFFFFFFFF),
                IO.Float.Input(
                    "max_duration", default=120.0, min=0.04, max=360.0, step=0.04,
                    tooltip="Longest the track may run. The model can end the song earlier.",
                ),
                IO.Combo.Input(
                    "audio_quality",
                    options=_MINIMAX_MUSIC3_QUALITIES,
                    default=_MINIMAX_MUSIC3_QUALITIES[0],
                    tooltip="mp3 bitrate. V0 is variable and the highest quality of the three.",
                ),
            ],
            IO.Audio.Output(),
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _video_schema(node_id: str, display_name: str, summary: str, inputs: list[IO.Input]) -> IO.Schema:
    return _cloud_schema(
        node_id, display_name, summary, "comfy cloud/video", inputs, IO.Video.Output()
    )


def _minimax_h3_inputs(default_ratio: str, plain: list[IO.Input] | None = None) -> list[IO.Input]:
    """Everything the three fl2va/ref2va graphs expose past their media inputs.

    The turbo LoRA branch those templates carry is not here: its weights have
    catalog entries but no bytes in the mirror, so cloud's frozen graphs leave
    the branch out until they are uploaded.
    """
    return [
        _prompt_input(),
        _seed_input(),
        _aspect_ratio_input(default_ratio),
        _video_resolution_input(advanced=False),
        IO.Int.Input(
            "duration_seconds",
            default=5,
            min=5,
            max=15,
            display_mode=IO.NumberDisplay.slider,
            tooltip=(
                "Length in seconds. The pipeline quantises to 17-frame steps at 24fps, "
                "so the clip lands within about two thirds of a second of this."
            ),
        ),
        *(plain or []),
    ]


class ComfyCloudMiniMaxH3TextToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _video_schema(
            "ComfyCloudMiniMaxH3TextToVideoNode",
            "Comfy Cloud MiniMax H3 Text to Video",
            (
                "Generates a video with a matching soundtrack from a text prompt, using MiniMax "
                "H3. Picture and audio come out of the same pass rather than being dubbed on "
                "afterwards."
            ),
            _minimax_h3_inputs("16:9"),
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


# MiniMax H3's two Qwen3-VL encoder precisions. Keys, not filenames: cloud holds
# the file each one maps to.
class ComfyCloudMiniMaxH3FirstLastFrameToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _video_schema(
            "ComfyCloudMiniMaxH3FirstLastFrameToVideoNode",
            "Comfy Cloud MiniMax H3 First-Last Frame to Video",
            (
                "Generates the motion between two keyframes, with a matching soundtrack, using "
                "MiniMax H3. Give it the opening and closing frames and the model fills in the "
                "shot between them. The last frame is optional: leave it out and the motion runs "
                "away from the first frame instead."
            ),
            [
                IO.Image.Input("first_frame"),
                IO.Image.Input("last_frame", optional=True),
                *_minimax_h3_inputs("1:1"),
            ],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ComfyCloudMiniMaxH3ImageToVideoNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return _video_schema(
            "ComfyCloudMiniMaxH3ImageToVideoNode",
            "Comfy Cloud MiniMax H3 Image to Video",
            (
                "Animates a still into a video with a matching soundtrack, using MiniMax H3. "
                "Feed it a clip's closing frame and it continues the sequence, so chaining "
                "several builds a longer shot."
            ),
            [IO.Image.Input("first_frame"), *_minimax_h3_inputs("1:1")],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class ComfyCloudExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            ComfyCloudMiniMaxH3TextToVideoNode,
            ComfyCloudMiniMaxH3FirstLastFrameToVideoNode,
            # ComfyCloudMiniMaxH3ReferenceToVideoNode,  # Disabled until the server-side issue is fixed.
            ComfyCloudMiniMaxH3ImageToVideoNode,
            ComfyCloudMiniMaxMusic3TextToAudioNode,
            ComfyCloudFlux2TextToImageNode,
            ComfyCloudZImageTurboNode,
            ComfyCloudMageFlowTextToImageNode,
            ComfyCloudMageFlowTurboTextToImageNode,
        ]


async def comfy_entrypoint() -> ComfyCloudExtension:
    return ComfyCloudExtension()
