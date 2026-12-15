from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


class SyncLipSyncNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="SyncLipSyncNode",
            display_name="sync.so Lip Sync",
            category="partner/video/sync.so",
            description=(
                "Re-sync mouth movement in a video to new speech audio using sync.so. "
                "Handles close-ups, profiles and obstructions automatically while preserving "
                "the speaker's expression. Cost scales with output duration."
            ),
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Footage of the speaker to re-sync. Up to 4K (4096x2160); "
                    "a constant frame rate of 24/25/30 fps works best.",
                ),
                IO.Audio.Input(
                    "audio",
                    tooltip="Speech audio to sync the mouth to.",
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
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "sync-3",
                            [
                                IO.Combo.Input(
                                    "sync_mode",
                                    options=["bounce", "cut_off", "loop", "silence", "remap"],
                                    default="bounce",
                                    tooltip=(
                                        "How to handle a duration mismatch between video and audio; "
                                        "this also sets the output length. "
                                        "bounce: video plays forward then backward until the audio ends "
                                        "(output = audio length). "
                                        "loop: video restarts until the audio ends (output = audio length). "
                                        "remap: video is time-stretched to match the audio (output = audio length). "
                                        "cut_off: the longer track is trimmed (output = shorter length). "
                                        "silence: nothing is trimmed; the shorter track is padded "
                                        "(output = longer length)."
                                    ),
                                ),
                                IO.Combo.Input(
                                    "speaker_selection",
                                    options=["default", "auto-detect", "coordinates"],
                                    default="default",
                                    tooltip=(
                                        "Which face to lipsync when several people are visible. "
                                        "default: let the model decide. "
                                        "auto-detect: detect and follow the active speaker. "
                                        "coordinates: target the face at pixel (speaker_x, speaker_y) "
                                        "in the frame chosen by speaker_frame."
                                    ),
                                ),
                                IO.Int.Input(
                                    "speaker_frame",
                                    default=0,
                                    min=0,
                                    max=1_000_000,
                                    advanced=True,
                                    tooltip="Video frame used to locate the speaker. "
                                    "Only used when speaker_selection is 'coordinates'.",
                                ),
                                IO.Int.Input(
                                    "speaker_x",
                                    default=0,
                                    min=0,
                                    max=4096,
                                    advanced=True,
                                    tooltip="X pixel coordinate of the speaker's face. "
                                    "Only used when speaker_selection is 'coordinates'.",
                                ),
                                IO.Int.Input(
                                    "speaker_y",
                                    default=0,
                                    min=0,
                                    max=4096,
                                    advanced=True,
                                    tooltip="Y pixel coordinate of the speaker's face. "
                                    "Only used when speaker_selection is 'coordinates'.",
                                ),
                            ],
                        )
                    ],
                    tooltip="sync.so generation model.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class SyncTalkingImageNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="SyncTalkingImageNode",
            display_name="sync.so Talking Image",
            category="partner/video/sync.so",
            description=(
                "Animate a still portrait into a talking video driven by speech audio, "
                "using sync.so's sync-3 model. The output duration matches the audio. "
                "Cost scales with output duration."
            ),
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="A single image with a clearly visible face, up to 4K (4096x2160).",
                ),
                IO.Audio.Input(
                    "audio",
                    tooltip="Speech audio driving the talking video; the output duration matches it. "
                    "Chain any TTS node here to drive the animation from text.",
                ),
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Optional guidance for how the portrait comes to life, e.g. "
                    "'make the subject smile and look at the camera'. "
                    "Leave empty for natural talking motion.",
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
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "sync-3",
                            [
                                IO.Combo.Input(
                                    "speaker_selection",
                                    options=["default", "coordinates"],
                                    default="default",
                                    tooltip=(
                                        "Which face to animate when several people are visible. "
                                        "default: let the model decide. "
                                        "coordinates: target the face at pixel (speaker_x, speaker_y) "
                                        "in the image. Auto-detection is not supported for images."
                                    ),
                                ),
                                IO.Int.Input(
                                    "speaker_x",
                                    default=0,
                                    min=0,
                                    max=4096,
                                    advanced=True,
                                    tooltip="X pixel coordinate of the speaker's face. "
                                    "Only used when speaker_selection is 'coordinates'.",
                                ),
                                IO.Int.Input(
                                    "speaker_y",
                                    default=0,
                                    min=0,
                                    max=4096,
                                    advanced=True,
                                    tooltip="Y pixel coordinate of the speaker's face. "
                                    "Only used when speaker_selection is 'coordinates'.",
                                ),
                                IO.Boolean.Input(
                                    "auto_downscale",
                                    default=True,
                                    advanced=True,
                                    tooltip="Automatically downscale the image if it exceeds the 4K "
                                    "(4096x2160) input limit; speaker coordinates are scaled to match. "
                                    "When disabled, an oversized image raises an error instead.",
                                ),
                            ],
                        )
                    ],
                    tooltip="sync.so generation model. Image input is exclusive to sync-3.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class SyncExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            SyncLipSyncNode,
            SyncTalkingImageNode,
        ]


async def comfy_entrypoint() -> SyncExtension:
    return SyncExtension()
