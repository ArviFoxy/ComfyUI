from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

MIRELO_MODELS = ["sfx-2.0"]


class MireloVideoToSFX(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MireloVideoToSFX",
            display_name="Mirelo Video to SFX",
            category="partner/audio/Mirelo",
            description="Generate sound effects synced to a video with Mirelo SFX.",
            search_aliases=["sound effects", "foley", "video to audio"],
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            model_id,
                            [
                                IO.Video.Input(
                                    "video",
                                    tooltip="Sound is generated for the whole video, 1 to 600 seconds.",
                                ),
                                IO.Audio.Input(
                                    "audio",
                                    optional=True,
                                    tooltip="Dialogue track to use instead of the video's own soundtrack "
                                    "for preserve_speech and the speech output.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Optional. The model describes the video itself "
                                    "and does not always follow the prompt.",
                                ),
                                IO.String.Input(
                                    "negative_prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Sounds to avoid, as a short comma-separated list.",
                                ),
                                IO.Boolean.Input(
                                    "preserve_speech",
                                    default=True,
                                    tooltip="Keep the dialogue mixed under the generated sound. "
                                    "Off returns sound effects only.",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=4294967295,
                                    control_after_generate=True,
                                ),
                                IO.Boolean.Input(
                                    "auto_downscale",
                                    default=True,
                                    optional=True,
                                    tooltip="Automatically downscale videos whose shorter side is above 2160 pixels. "
                                    "Aspect ratio is preserved; smaller videos are untouched.",
                                ),
                            ],
                        )
                        for model_id in MIRELO_MODELS
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Audio.Output(display_name="audio"),
                IO.Audio.Output(
                    display_name="speech",
                    tooltip="The dialogue separated from the soundtrack; silent when no speech is found.",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MireloTextToSFX(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MireloTextToSFX",
            display_name="Mirelo Text to SFX",
            category="partner/audio/Mirelo",
            description="Generate sound effects from a text description with Mirelo SFX.",
            search_aliases=["sound effects", "foley", "text to audio"],
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            model_id,
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Describe the sound, not the picture.",
                                ),
                                IO.String.Input(
                                    "negative_prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Sounds to avoid, as a short comma-separated list.",
                                ),
                                IO.Float.Input(
                                    "duration",
                                    default=5.0,
                                    min=0.1,
                                    max=600.0,
                                    step=0.1,
                                    tooltip="Length of the sound in seconds.",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=4294967295,
                                    control_after_generate=True,
                                ),
                            ],
                        )
                        for model_id in MIRELO_MODELS
                    ],
                    tooltip="Model to use.",
                ),
            ],
            outputs=[
                IO.Audio.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class MireloExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MireloVideoToSFX,
            MireloTextToSFX,
        ]


async def comfy_entrypoint() -> MireloExtension:
    return MireloExtension()
