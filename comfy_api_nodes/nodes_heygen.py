from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.heygen import (
    HEYGEN_AVATAR_MAP,
    HEYGEN_AVATAR_OPTIONS,
    HEYGEN_TRANSLATE_LANGUAGES,
    HEYGEN_VOICE_GENERAL_OPTIONS,
    HEYGEN_VOICE_LANGUAGES,
    HEYGEN_VOICE_TTS_OPTIONS,
)


_DECISION_MODELS = ["heygen-decision-1", "heygen-decision-1-turbo"]
_DECISION_MAX_IMAGES = 4

_DEFAULT_VOICE_OPTION = "(avatar's default voice)"
_VOICE_LANGUAGE_OPTIONS = ["auto", *HEYGEN_VOICE_LANGUAGES]

_AVATARS_BY_ENGINE = {
    e: [label for label, (_aid, _atype, engines) in HEYGEN_AVATAR_MAP.items() if e in engines]
    for e in ("avatar_iv", "avatar_iii", "avatar_v")
}

_AVATAR6_MODELS = ["heygen-avatar-6", "heygen-avatar-6-turbo"]
_AVATAR6_LOOKS = [label for label, (_aid, _atype, engines) in HEYGEN_AVATAR_MAP.items() if "heygen-avatar-6" in engines]


class HeyGenTalkingPhotoNode(IO.ComfyNode):
    """Animate a still image of a person into a lip-synced talking video."""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenTalkingPhotoNode",
            display_name="HeyGen Talking Photo",
            category="partner/video/HeyGen",
            description="Animate any image of a person into a lip-synced talking video "
            "(HeyGen Avatar IV). Drive it with a text script or your own audio.",
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Image of a person to animate. Downscaled automatically if larger than 2K.",
                ),
                IO.DynamicCombo.Input(
                    "speech",
                    display_name="speech source",
                    options=[
                        IO.DynamicCombo.Option(
                            "script",
                            [
                                IO.String.Input(
                                    "text",
                                    multiline=True,
                                    default="",
                                    tooltip="Text for the avatar to speak (up to 5000 characters). "
                                    "The generated speech must be at least 1 second long.",
                                ),
                                IO.Combo.Input(
                                    "voice",
                                    options=HEYGEN_VOICE_GENERAL_OPTIONS,
                                    tooltip="Voice for the script (HeyGen's most popular voices).",
                                ),
                                IO.String.Input(
                                    "custom_voice_id",
                                    default="",
                                    optional=True,
                                    tooltip="Optional HeyGen voice ID. When set, overrides the voice selected above. "
                                    "Any voice from HeyGen's library (2000+) can be used.",
                                ),
                                IO.Float.Input(
                                    "voice_speed",
                                    default=1.0,
                                    min=0.5,
                                    max=1.5,
                                    step=0.05,
                                    optional=True,
                                    tooltip="Speech speed multiplier.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "audio",
                            [
                                IO.Audio.Input(
                                    "audio",
                                    tooltip="Audio for the avatar to lip-sync, up to 10 minutes.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Drive the avatar with a text script (HeyGen text-to-speech) or your own audio.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["720p", "1080p"],
                    default="1080p",
                    optional=True,
                    tooltip="Output video resolution.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["auto", "16:9", "9:16", "1:1", "4:5", "5:4"],
                    default="auto",
                    optional=True,
                    tooltip="Output aspect ratio. 'auto' follows the input image.",
                ),
                IO.Combo.Input(
                    "expressiveness",
                    options=["low", "medium", "high"],
                    default="low",
                    optional=True,
                    tooltip="How expressive the animated face and gestures are.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    optional=True,
                    tooltip="Not sent to HeyGen; change it to force a re-run.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenAvatarVideoNode(IO.ComfyNode):
    """Generate a presenter video from a HeyGen avatar look."""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenAvatarVideoNode",
            display_name="HeyGen Avatar Video",
            category="partner/video/HeyGen",
            description="Generate a talking-presenter video from a HeyGen avatar. "
            "Includes HeyGen's most popular public avatars; any look ID can be supplied as an override.",
            inputs=[
                IO.DynamicCombo.Input(
                    "engine",
                    options=[
                        IO.DynamicCombo.Option(
                            "auto",
                            [
                                IO.Combo.Input(
                                    "avatar",
                                    options=HEYGEN_AVATAR_OPTIONS,
                                    tooltip="Avatar look to present the video (curated from HeyGen's "
                                    "public library). The best engine the look supports is chosen "
                                    "automatically.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "avatar_iv",
                            [
                                IO.Combo.Input(
                                    "avatar",
                                    options=_AVATARS_BY_ENGINE["avatar_iv"],
                                    tooltip="Avatar looks that support the Avatar IV engine.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "avatar_iii",
                            [
                                IO.Combo.Input(
                                    "avatar",
                                    options=_AVATARS_BY_ENGINE["avatar_iii"],
                                    tooltip="Avatar looks that support the Avatar III engine.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "avatar_v",
                            [
                                IO.Combo.Input(
                                    "avatar",
                                    options=_AVATARS_BY_ENGINE["avatar_v"],
                                    tooltip="Avatar looks that support the Avatar V engine.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Rendering engine; each choice lists only the avatars that support it. "
                    "'auto' offers every avatar and picks its best engine (Avatar IV preferred). "
                    "Avatar V is highest fidelity, Avatar III is the most affordable.",
                ),
                IO.String.Input(
                    "custom_avatar_id",
                    default="",
                    optional=True,
                    tooltip="Optional HeyGen avatar look ID. When set, overrides the avatar selected above. "
                    "Any of HeyGen's 3000+ public looks (or your private avatars) can be used.",
                ),
                IO.DynamicCombo.Input(
                    "speech",
                    display_name="speech source",
                    options=[
                        IO.DynamicCombo.Option(
                            "script",
                            [
                                IO.String.Input(
                                    "text",
                                    multiline=True,
                                    default="",
                                    tooltip="Text for the avatar to speak (up to 5000 characters). "
                                    "The generated speech must be at least 1 second long.",
                                ),
                                IO.Combo.Input(
                                    "voice",
                                    options=[_DEFAULT_VOICE_OPTION] + HEYGEN_VOICE_GENERAL_OPTIONS,
                                    tooltip="Voice for the script. The default option uses the voice HeyGen assigned to the avatar.",
                                ),
                                IO.String.Input(
                                    "custom_voice_id",
                                    default="",
                                    optional=True,
                                    tooltip="Optional HeyGen voice ID. When set, overrides the voice selected above. "
                                    "Any voice from HeyGen's library (2000+) can be used.",
                                ),
                                IO.Float.Input(
                                    "voice_speed",
                                    default=1.0,
                                    min=0.5,
                                    max=1.5,
                                    step=0.05,
                                    optional=True,
                                    tooltip="Speech speed multiplier.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "audio",
                            [
                                IO.Audio.Input(
                                    "audio",
                                    tooltip="Audio for the avatar to lip-sync, up to 10 minutes.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Drive the avatar with a text script (HeyGen text-to-speech) or your own audio.",
                ),
                IO.Combo.Input(
                    "resolution",
                    options=["720p", "1080p"],
                    default="1080p",
                    optional=True,
                    tooltip="Output video resolution.",
                ),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["auto", "16:9", "9:16", "1:1", "4:5", "5:4"],
                    default="auto",
                    optional=True,
                    tooltip="Output aspect ratio. 'auto' follows the avatar's source footage.",
                ),
                IO.String.Input(
                    "background_color",
                    default="",
                    optional=True,
                    tooltip="Optional solid background color as a hex code (e.g. '#00ff00'). "
                    "Leave empty for the avatar's own background.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    optional=True,
                    tooltip="Not sent to HeyGen; change it to force a re-run.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenCreateAvatarNode(IO.ComfyNode):
    """Create a reusable HeyGen avatar from a photo or a text prompt."""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenCreateAvatarNode",
            display_name="HeyGen Create Avatar",
            category="partner/video/HeyGen",
            description="Create your own reusable HeyGen avatar from a photo of a person or "
            "from a text prompt (a generated character). Feed the resulting avatar_id into "
            "HeyGen Avatar Video's custom_avatar_id — and save the ID somewhere to reuse the "
            "avatar in future workflows.",
            inputs=[
                IO.DynamicCombo.Input(
                    "source",
                    options=[
                        IO.DynamicCombo.Option(
                            "prompt",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of the avatar to generate (up to 1000 characters).",
                                ),
                                IO.Autogrow.Input(
                                    "reference_images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("ref_image"),
                                        names=[f"ref_image_{i}" for i in range(1, 4)],
                                        min=0,
                                    ),
                                    tooltip="Up to 3 reference images guiding the generated look.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "photo",
                            [
                                IO.Image.Input(
                                    "identity_photo",
                                    tooltip="Photo of the person to turn into an avatar. "
                                    "Downscaled automatically if larger than 2K.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Generate a new character from a text prompt, or create the avatar "
                    "from a connected photo of a person.",
                ),
            ],
            outputs=[
                IO.String.Output(
                    display_name="avatar_id",
                    tooltip="Avatar look ID. Pass it to HeyGen Avatar Video's custom_avatar_id; "
                    "save it to reuse the avatar later.",
                ),
                IO.Image.Output(display_name="preview"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenVideoTranslateNode(IO.ComfyNode):
    """Translate a spoken video into another language with voice cloning and lip sync."""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenVideoTranslateNode",
            display_name="HeyGen Video Translate",
            category="partner/video/HeyGen",
            description="Translate a spoken video into another language. Clones the original "
            "speaker's voice and re-animates the mouth to match the translated speech.",
            inputs=[
                IO.Video.Input(
                    "video",
                    tooltip="Video with speech to translate.",
                ),
                IO.Combo.Input(
                    "output_language",
                    options=HEYGEN_TRANSLATE_LANGUAGES,
                    tooltip="Target language for the translated video.",
                ),
                IO.Combo.Input(
                    "mode",
                    options=["speed", "precision"],
                    default="speed",
                    tooltip="'speed' is faster; 'precision' produces higher-quality lip sync at a higher price.",
                ),
                IO.Boolean.Input(
                    "translate_audio_only",
                    default=False,
                    optional=True,
                    tooltip="Only swap the audio track, keeping the original mouth movements (no lip sync).",
                ),
                IO.Int.Input(
                    "speaker_count",
                    default=0,
                    min=0,
                    max=10,
                    optional=True,
                    tooltip="Number of speakers in the video. 0 = detect automatically.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    optional=True,
                    tooltip="Not sent to HeyGen; change it to force a re-run.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenTextToSpeechNode(IO.ComfyNode):
    """Synthesize speech audio from text with HeyGen's Starfish TTS engine."""

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenTextToSpeechNode",
            display_name="HeyGen Text to Speech",
            category="partner/audio/HeyGen",
            description="Generate speech audio from text using HeyGen's Starfish TTS engine. "
            "Includes HeyGen's most popular voices across 17 languages.",
            inputs=[
                IO.String.Input(
                    "text",
                    multiline=True,
                    default="",
                    tooltip="Text to synthesize (up to 5000 characters). The generated speech "
                    "must be at least 1 second long.",
                ),
                IO.Combo.Input(
                    "voice",
                    options=HEYGEN_VOICE_TTS_OPTIONS,
                    tooltip="Voice to use (curated from HeyGen's most popular Starfish-compatible voices).",
                ),
                IO.String.Input(
                    "custom_voice_id",
                    default="",
                    optional=True,
                    tooltip="Optional HeyGen voice ID. When set, overrides the voice selected above. "
                    "The voice must support the Starfish engine.",
                ),
                IO.Float.Input(
                    "speed",
                    default=1.0,
                    min=0.5,
                    max=2.0,
                    step=0.05,
                    optional=True,
                    tooltip="Speech speed multiplier.",
                ),
                IO.Boolean.Input(
                    "ssml",
                    default=False,
                    optional=True,
                    tooltip="Treat the text as SSML markup (for pauses, emphasis, and pronunciation control).",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    optional=True,
                    tooltip="Not sent to HeyGen; change it to force a re-run.",
                ),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenReferenceToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenReferenceToVideoNode",
            display_name="HeyGen Video 1.0 Reference to Video",
            category="partner/video/HeyGen",
            description="Generate a video with synchronized dialogue and sound from a text prompt using "
            "HeyGen Video 1.0. Optionally connect up to 15 reference images, videos, and audio clips and "
            "mention them in the prompt as @Image1, @Video1, @Audio1.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "heygen-video-1",
                            [
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of the video, including any dialogue. Refer to "
                                    "connected references as @Image1, @Video1, @Audio1, numbered per type "
                                    "in input order.",
                                ),
                                IO.Int.Input(
                                    "duration",
                                    default=5,
                                    min=5,
                                    max=30,
                                    step=1,
                                    display_mode=IO.NumberDisplay.slider,
                                    tooltip="Duration of the output video in seconds. More than 15 seconds "
                                    "is available only without reference images and videos.",
                                ),
                                IO.Combo.Input(
                                    "resolution",
                                    options=["768p", "480p", "1080p", "2k"],
                                    tooltip="Output resolution. 1080p and 2k require the 16:9 or 9:16 aspect "
                                    "ratio; 'auto' works at these resolutions only without references.",
                                ),
                                IO.Combo.Input(
                                    "aspect_ratio",
                                    options=["auto", "16:9", "9:16", "1:1", "4:3", "3:4", "21:9"],
                                    tooltip="Output aspect ratio. 'auto' is 16:9 without references and "
                                    "otherwise follows the first reference image (or the first reference "
                                    "video when no images are connected).",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=4294967295,
                                    control_after_generate=True,
                                    tooltip="Seed for the generation. Results can still vary between runs "
                                    "with the same seed.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_images",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Image.Input("reference_image"),
                                        names=[f"image_{i}" for i in range(1, 10)],
                                        min=0,
                                    ),
                                    tooltip="Up to 9 images of people, products, or places to use in the "
                                    "video; refer to them as @Image1, @Image2, ...",
                                ),
                                IO.Autogrow.Input(
                                    "reference_videos",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Video.Input("reference_video"),
                                        names=[f"video_{i}" for i in range(1, 4)],
                                        min=0,
                                    ),
                                    tooltip="Up to 3 videos to use as references; refer to them as "
                                    "@Video1, @Video2, ... At most 15 seconds of footage is used in total.",
                                ),
                                IO.Autogrow.Input(
                                    "reference_audios",
                                    template=IO.Autogrow.TemplateNames(
                                        IO.Audio.Input("reference_audio"),
                                        names=[f"audio_{i}" for i in range(1, 4)],
                                        min=0,
                                    ),
                                    tooltip="Up to 3 audio clips, such as a voice for a speaker; refer to "
                                    "them as @Audio1, @Audio2, ... Requires at least one reference image or "
                                    "video. A voice reference needs a few seconds of clean speech; clips "
                                    "shorter than about 2 seconds are usually ignored.",
                                ),
                                IO.Combo.Input(
                                    "auto_duration",
                                    options=["disabled", "enabled"],
                                    default="disabled",
                                    optional=True,
                                    tooltip="When enabled, the video length follows the quoted dialogue in "
                                    "the prompt (8 to 30 seconds, or 8 to 15 with reference images or videos) "
                                    "and duration is ignored.",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def validate_inputs(cls, **kwargs) -> bool:
        return True

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenImageToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenImageToVideoNode",
            display_name="HeyGen Video 1.0 Image to Video",
            category="partner/video/HeyGen",
            description="Animate an image into a video with synchronized dialogue and sound using "
            "HeyGen Video 1.0. The image is used as the first frame.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            "heygen-video-1",
                            [
                                IO.Image.Input(
                                    "image",
                                    tooltip="First frame of the video. The output keeps the aspect ratio "
                                    "of this image; crop it to change the shape of the video.",
                                ),
                                IO.String.Input(
                                    "prompt",
                                    multiline=True,
                                    default="",
                                    tooltip="Description of what happens in the video, including any dialogue.",
                                ),
                                IO.Int.Input(
                                    "duration",
                                    default=5,
                                    min=5,
                                    max=30,
                                    step=1,
                                    display_mode=IO.NumberDisplay.slider,
                                    tooltip="Duration of the output video in seconds.",
                                ),
                                IO.Combo.Input(
                                    "resolution",
                                    options=["768p", "480p", "1080p", "2k"],
                                    tooltip="Output resolution.",
                                ),
                                IO.Int.Input(
                                    "seed",
                                    default=42,
                                    min=0,
                                    max=4294967295,
                                    control_after_generate=True,
                                    tooltip="Seed for the generation. Results can still vary between runs "
                                    "with the same seed.",
                                ),
                                IO.Combo.Input(
                                    "auto_duration",
                                    options=["disabled", "enabled"],
                                    default="disabled",
                                    optional=True,
                                    tooltip="When enabled, the video length follows the quoted dialogue in "
                                    "the prompt (8 to 30 seconds) and duration is ignored.",
                                ),
                            ],
                        ),
                    ],
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def validate_inputs(cls, **kwargs) -> bool:
        return True

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenVoiceCloneNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenVoiceCloneNode",
            display_name="HeyGen Voice 1.0 Instant Clone",
            category="partner/audio/HeyGen",
            description="Clone a voice from a recording of one speaker with HeyGen Voice 1.0. Connect the voice_id "
            "to HeyGen Voice 1.0 Text to Speech, or to custom_voice_id in HeyGen Avatar Video and HeyGen Talking Photo.",
            inputs=[
                IO.Audio.Input(
                    "audio",
                    tooltip="Recording of one speaker. Use at least 10 seconds of clear speech; "
                    "only the first 3 minutes are used.",
                ),
                IO.Combo.Input(
                    "language",
                    options=_VOICE_LANGUAGE_OPTIONS,
                    tooltip="Language spoken in the recording.",
                ),
                IO.Combo.Input(
                    "similarity",
                    options=["medium", "high", "extra_high", "max"],
                    default="max",
                    tooltip="How closely the voice follows the recording.",
                ),
                IO.Boolean.Input("remove_background_noise", default=True),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=IO.ControlAfterGenerate.fixed,
                    tooltip="Change the seed to clone the recording again; each clone is a slightly different voice.",
                ),
            ],
            outputs=[IO.String.Output(display_name="voice_id")],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _speech_text_inputs() -> list:
    return [
        IO.String.Input(
            "text",
            multiline=True,
            default="",
            tooltip="Up to 5000 characters. Speech longer than about 12 minutes fails, "
            "so split very long Chinese or Japanese text.",
        ),
        IO.Combo.Input(
            "language",
            options=_VOICE_LANGUAGE_OPTIONS,
            tooltip="Language of the text. Set it for closely related languages such as Serbian or Malay, "
            "which auto-detection can confuse.",
        ),
        IO.Float.Input(
            "expressiveness_boost",
            default=0.5,
            min=0.0,
            max=1.0,
            step=0.05,
            tooltip="Higher values are more expressive; lower values stay closer to the original voice.",
        ),
    ]


def _voice_tts_inputs() -> list:
    return [
        IO.String.Input(
            "voice_id",
            default="",
            tooltip="ID of a HeyGen voice, for example from HeyGen's voice library.",
        ),
        *_speech_text_inputs(),
    ]


class HeyGenVoiceTextToSpeechNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenVoiceTextToSpeechNode",
            display_name="HeyGen Voice 1.0 Text to Speech",
            category="partner/audio/HeyGen",
            description="Speak text in a HeyGen voice with HeyGen Voice 1.0. "
            "To speak in a voice cloned from a recording, use HeyGen Voice 1.0 Instant Clone Text to Speech.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("heygen-voice-1", _voice_tts_inputs()),
                        IO.DynamicCombo.Option("heygen-voice-1-turbo", _voice_tts_inputs()),
                    ],
                ),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _clone_tts_inputs() -> list:
    return [
        IO.Audio.Input(
            "audio",
            tooltip="Recording of one speaker. Use at least 10 seconds of clear speech; "
            "only the first 3 minutes are used.",
        ),
        *_speech_text_inputs(),
        IO.Combo.Input(
            "recording_language",
            options=_VOICE_LANGUAGE_OPTIONS,
            tooltip="Language spoken in the recording.",
        ),
        IO.Combo.Input(
            "similarity",
            options=["medium", "high", "extra_high", "max"],
            default="max",
            tooltip="How closely the voice follows the recording.",
        ),
        IO.Boolean.Input("remove_background_noise", default=True),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            control_after_generate=IO.ControlAfterGenerate.fixed,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
    ]


class HeyGenVoiceCloneTextToSpeechNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenVoiceCloneTextToSpeechNode",
            display_name="HeyGen Voice 1.0 Instant Clone Text to Speech",
            category="partner/audio/HeyGen",
            description="Clone a voice from a recording of one speaker and speak text in it with HeyGen Voice 1.0.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("heygen-voice-1", _clone_tts_inputs()),
                        IO.DynamicCombo.Option("heygen-voice-1-turbo", _clone_tts_inputs()),
                    ],
                ),
            ],
            outputs=[IO.Audio.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _avatar6_reference_inputs() -> list:
    return [
        IO.Image.Input(
            "image",
            optional=True,
            tooltip="Photo of the person or character to animate. It sets the look and the scene; "
            "it is not used as the first frame.",
        ),
        IO.Video.Input(
            "video",
            optional=True,
            tooltip="Video of an animated or stylized character showing how it talks and moves, at least "
            "2 seconds; longer videos are trimmed to the first 30 seconds. Videos of realistic people are refused.",
        ),
        IO.Audio.Input(
            "audio",
            tooltip="Speech for the avatar, 1.5 seconds to 10 minutes. The video length follows the audio.",
        ),
        IO.Combo.Input("resolution", options=["1080p", "2k"]),
        IO.Combo.Input(
            "aspect_ratio",
            options=["auto", "16:9", "9:16", "1:1", "4:5", "5:4"],
            tooltip="'auto' keeps the shape of the image, or of the video when no image is connected. "
            "Other values re-frame the scene.",
        ),
        IO.String.Input(
            "motion_prompt",
            multiline=True,
            default="",
            tooltip="Gestures, expression, posture and camera movement, up to 1200 characters.",
        ),
        IO.Combo.Input(
            "motion_expressiveness",
            options=["less", "default"],
            default="default",
            tooltip="'less' gives fewer, smaller gestures. The motion prompt takes precedence where they overlap.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            control_after_generate=True,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
    ]


class HeyGenAvatar6ReferenceToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenAvatar6ReferenceToVideoNode",
            display_name="HeyGen Avatar 6 Reference to Video",
            category="partner/video/HeyGen",
            description="Make a person or character from a photo or a video speak the connected audio with "
            "HeyGen Avatar 6. Connect an image, a video, or both.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[IO.DynamicCombo.Option(m, _avatar6_reference_inputs()) for m in _AVATAR6_MODELS],
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenAvatar6IdentityToVideoNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenAvatar6IdentityToVideoNode",
            display_name="HeyGen Avatar 6 Identity to Video",
            category="partner/video/HeyGen",
            description="Generate a talking video of a HeyGen avatar with HeyGen Avatar 6, driven by a text script "
            "or your own audio.",
            inputs=[
                IO.Combo.Input("model", options=_AVATAR6_MODELS),
                IO.DynamicCombo.Input(
                    "avatar",
                    options=[
                        *[IO.DynamicCombo.Option(label, []) for label in _AVATAR6_LOOKS],
                        IO.DynamicCombo.Option(
                            "custom avatar",
                            [
                                IO.String.Input(
                                    "custom_avatar_id",
                                    default="",
                                    tooltip="HeyGen avatar look ID that supports Avatar 6, such as one made with "
                                    "HeyGen Create Avatar.",
                                ),
                            ],
                        ),
                    ],
                ),
                IO.DynamicCombo.Input(
                    "speech",
                    display_name="speech source",
                    options=[
                        IO.DynamicCombo.Option(
                            "script",
                            [
                                IO.String.Input(
                                    "text",
                                    multiline=True,
                                    default="",
                                    tooltip="Text for the avatar to speak (up to 5000 characters).",
                                ),
                                IO.Combo.Input(
                                    "voice",
                                    options=[_DEFAULT_VOICE_OPTION] + HEYGEN_VOICE_GENERAL_OPTIONS,
                                    tooltip="Voice for the script. The default option uses the voice HeyGen assigned "
                                    "to the avatar; avatars made with HeyGen Create Avatar have none, so pick a voice "
                                    "for them.",
                                ),
                                IO.String.Input(
                                    "custom_voice_id",
                                    default="",
                                    optional=True,
                                    tooltip="Optional HeyGen voice ID. When set, overrides the voice selected above.",
                                ),
                                IO.Float.Input(
                                    "voice_speed",
                                    default=1.0,
                                    min=0.5,
                                    max=1.5,
                                    step=0.05,
                                    optional=True,
                                    tooltip="Speech speed multiplier.",
                                ),
                            ],
                        ),
                        IO.DynamicCombo.Option(
                            "audio",
                            [
                                IO.Audio.Input(
                                    "audio",
                                    tooltip="Speech for the avatar, 0.5 seconds to 10 minutes.",
                                ),
                            ],
                        ),
                    ],
                    tooltip="Drive the avatar with a text script (HeyGen text-to-speech) or your own audio.",
                ),
                IO.Combo.Input("resolution", options=["1080p", "2k"]),
                IO.Combo.Input(
                    "aspect_ratio",
                    options=["auto", "16:9", "9:16", "1:1", "4:5", "5:4"],
                    tooltip="'auto' follows the avatar's source footage.",
                ),
                IO.String.Input(
                    "motion_prompt",
                    multiline=True,
                    default="",
                    tooltip="Gestures, expression, posture and camera movement.",
                ),
                IO.Combo.Input(
                    "motion_expressiveness",
                    options=["less", "default"],
                    default="default",
                    tooltip="'less' gives fewer, smaller gestures. The motion prompt takes precedence where they "
                    "overlap.",
                ),
                IO.Int.Input(
                    "seed",
                    default=42,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless "
                    "of seed.",
                ),
            ],
            outputs=[IO.Video.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _decision_inputs() -> list:
    return [
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, _DECISION_MAX_IMAGES + 1)],
                min=0,
            ),
            optional=True,
            tooltip="Up to 4 images in total, counting every frame of a batch. They are numbered "
            "image_1 to image_4 in order across the sockets, so a batch of 2 on the first socket is image_1 and image_2.",
        ),
        IO.Audio.Input("audio_1", optional=True, tooltip="Audio up to 30 minutes."),
        IO.Video.Input("video_1", optional=True, tooltip="Video up to 60 seconds."),
        IO.String.Input(
            "text",
            multiline=True,
            force_input=True,
            optional=True,
            tooltip="The text the question is about, such as a prompt or an LLM response.",
        ),
    ]


class HeyGenDecisionYesNo(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenDecisionYesNo",
            display_name="HeyGen Decision (Yes/No)",
            category="partner/text/HeyGen",
            description="Ask a yes/no question about text, images, audio or video. "
            "Connect `result` to an If/Else Switch node to choose between two paths.",
            search_aliases=["if", "condition", "check", "filter", "classify", "verify", "yes no", "boolean"],
            inputs=[
                IO.Combo.Input("model", options=_DECISION_MODELS),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="Is there a person in the image?",
                    tooltip="A question with a yes or no answer about what is connected. "
                    "Ask it so that yes is the case you act on. With several inputs, refer to them as "
                    "image_1, image_2, audio_1 or video_1, for example 'Does image_2 show the same person as image_1?'",
                ),
                IO.Float.Input(
                    "threshold",
                    default=0.5,
                    min=0.01,
                    max=0.99,
                    step=0.01,
                    tooltip="The answer is yes when the probability of yes is at least this value. "
                    "Clear answers are close to 0 or 1.",
                ),
                *_decision_inputs(),
            ],
            outputs=[
                IO.Boolean.Output(display_name="result"),
                IO.String.Output(display_name="answer"),
                IO.Float.Output(display_name="probability"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenDecisionChoice(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenDecisionChoice",
            display_name="HeyGen Decision (Choice)",
            category="partner/text/HeyGen",
            description="Pick one of your options for text, images, audio or video. "
            "Connect `choice` to a Branch node whose inputs carry the option names, or use `option_index`.",
            search_aliases=["classify", "category", "route", "select", "label", "choose"],
            inputs=[
                IO.Combo.Input("model", options=_DECISION_MODELS),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="What style is the image?",
                    tooltip="The question the options answer. With several inputs, refer to them as "
                    "image_1, image_2, audio_1 or video_1, for example 'Which season is shown in image_1?'",
                ),
                IO.String.Input(
                    "options",
                    multiline=True,
                    default="photo\nillustration\n3d render\nanime\nsketch\nother",
                    tooltip="One option per line, used exactly as typed. "
                    "Add an option such as `other` for inputs that fit none of them.",
                ),
                *_decision_inputs(),
            ],
            outputs=[
                IO.String.Output(display_name="choice"),
                IO.Int.Output(
                    display_name="option_index",
                    tooltip="Position of the chosen option in the options list, starting at 0.",
                ),
                IO.Float.Output(display_name="confidence"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenDecisionScore(IO.ComfyNode):

    @classmethod
    def define_schema(cls) -> IO.Schema:
        return IO.Schema(
            node_id="HeyGenDecisionScore",
            display_name="HeyGen Decision (Score)",
            category="partner/text/HeyGen",
            description="Rate text, images, audio or video from 1 to 10. "
            "Connect `result` to an If/Else Switch node to act on the score.",
            search_aliases=["rate", "rating", "quality", "grade", "judge", "evaluate"],
            inputs=[
                IO.Combo.Input("model", options=_DECISION_MODELS),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="Rate the technical quality of the image from 1 (worst) to 10 (best).",
                    tooltip="What to rate, on a scale from 1 to 10. Say what 1 and 10 mean, as in the example.",
                ),
                IO.Float.Input(
                    "threshold",
                    default=6.0,
                    min=1.0,
                    max=10.0,
                    step=0.1,
                    tooltip="`result` is true when the score is at least this value. "
                    "Clean, sharp images score about 7, badly damaged ones about 3 to 5.",
                ),
                *_decision_inputs(),
            ],
            outputs=[
                IO.Boolean.Output(display_name="result"),
                IO.Float.Output(display_name="score"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class HeyGenExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            HeyGenTalkingPhotoNode,
            HeyGenAvatarVideoNode,
            HeyGenCreateAvatarNode,
            HeyGenVideoTranslateNode,
            HeyGenTextToSpeechNode,
            HeyGenReferenceToVideoNode,
            HeyGenImageToVideoNode,
            HeyGenVoiceCloneNode,
            HeyGenVoiceTextToSpeechNode,
            HeyGenVoiceCloneTextToSpeechNode,
            HeyGenAvatar6ReferenceToVideoNode,
            HeyGenAvatar6IdentityToVideoNode,
            HeyGenDecisionYesNo,
            HeyGenDecisionChoice,
            HeyGenDecisionScore,
        ]


async def comfy_entrypoint() -> HeyGenExtension:
    return HeyGenExtension()
