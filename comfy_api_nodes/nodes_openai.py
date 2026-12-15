import os
from enum import Enum

import torch
from typing_extensions import override

import folder_paths
from comfy_api.latest import IO, ComfyExtension
from comfy_api_nodes.apis.openai import (
    InputFileContent,
    InputImageContent,
    InputTextContent,
    ModelResponseProperties,
    OpenAIResponse,
    OutputContent,
    Reasoning,
)
from comfy_api_nodes.util import (
    tensor_to_base64_string,
    text_filepath_to_data_uri,
)


class SupportedOpenAIModel(str, Enum):
    gpt_6_2_astra = "gpt-6.2-astra"
    gpt_6_2_sol = "gpt-6.2-sol"
    gpt_6_astra = "gpt-6-astra"
    gpt_6_1_sol = "gpt-6.1-sol"
    gpt_6_1_terra = "gpt-6.1-terra"
    gpt_6_sol = "gpt-6-sol"
    gpt_6_luna = "gpt-6-luna"
    gpt_5_6_sol = "gpt-5.6-sol"
    gpt_5_6_terra = "gpt-5.6-terra"
    gpt_5_6_luna = "gpt-5.6-luna"
    gpt_5_5_pro = "gpt-5.5-pro"
    gpt_5_5 = "gpt-5.5"
    gpt_5 = "gpt-5"
    gpt_5_mini = "gpt-5-mini"
    gpt_5_nano = "gpt-5-nano"
    gpt_4_1 = "gpt-4.1"
    gpt_4_1_mini = "gpt-4.1-mini"
    o3 = "o3"


REASONING_EFFORT_OPTIONS = ["default", "none", "minimal", "low", "medium", "high", "xhigh", "max"]
_O_SERIES_EFFORTS = ("low", "medium", "high")
_GPT_5_EFFORTS = ("minimal", "low", "medium", "high")
_GPT_5_6_EFFORTS = ("none", "low", "medium", "high", "xhigh", "max")
SUPPORTED_REASONING_EFFORTS: dict[str, tuple[str, ...]] = {
    SupportedOpenAIModel.gpt_6_2_astra: ("low", "medium", "high", "xhigh", "max"),
    SupportedOpenAIModel.gpt_6_2_sol: ("low", "medium", "high", "xhigh", "max"),
    SupportedOpenAIModel.gpt_6_astra: ("low", "medium", "high", "xhigh", "max"),
    SupportedOpenAIModel.gpt_6_1_sol: ("low", "medium", "high", "xhigh", "max"),
    SupportedOpenAIModel.gpt_6_1_terra: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_6_sol: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_6_luna: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_5_6_sol: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_5_6_terra: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_5_6_luna: _GPT_5_6_EFFORTS,
    SupportedOpenAIModel.gpt_5_5_pro: ("medium", "high", "xhigh"),
    SupportedOpenAIModel.gpt_5_5: ("none", "low", "medium", "high", "xhigh"),
    SupportedOpenAIModel.gpt_5: _GPT_5_EFFORTS,
    SupportedOpenAIModel.gpt_5_mini: _GPT_5_EFFORTS,
    SupportedOpenAIModel.gpt_5_nano: _GPT_5_EFFORTS,
    SupportedOpenAIModel.gpt_4_1: (),
    SupportedOpenAIModel.gpt_4_1_mini: (),
    SupportedOpenAIModel.o3: _O_SERIES_EFFORTS,
}


class OpenAIGPTImage1(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIGPTImage1",
            display_name="OpenAI GPT Image 2",
            category="partner/image/OpenAI",
            description="Generates images synchronously via OpenAI's GPT Image endpoint.",
            is_deprecated=True,
            inputs=[
                IO.String.Input(
                    "prompt",
                    default="",
                    multiline=True,
                    tooltip="Text prompt for GPT Image",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2**31 - 1,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="not implemented yet in backend",
                    optional=True,
                ),
                IO.Combo.Input(
                    "quality",
                    default="low",
                    options=["low", "medium", "high"],
                    tooltip="Image quality, affects cost and generation time.",
                    optional=True,
                ),
                IO.Combo.Input(
                    "background",
                    default="auto",
                    options=["auto", "opaque"],
                    tooltip="Return image with or without background",
                    optional=True,
                ),
                IO.Combo.Input(
                    "size",
                    default="auto",
                    options=[
                        "auto",
                        "1024x1024",
                        "1024x1536",
                        "1536x1024",
                        "2048x2048",
                        "2048x1152",
                        "1152x2048",
                        "3840x2160",
                        "2160x3840",
                        "Custom",
                    ],
                    tooltip="Image size. Select 'Custom' to use the custom width and height.",
                    optional=True,
                ),
                IO.Int.Input(
                    "n",
                    default=1,
                    min=1,
                    max=8,
                    step=1,
                    tooltip="How many images to generate",
                    display_mode=IO.NumberDisplay.number,
                    optional=True,
                ),
                IO.Image.Input(
                    "image",
                    tooltip="Optional reference image for image editing.",
                    optional=True,
                ),
                IO.Mask.Input(
                    "mask",
                    tooltip="Optional mask for inpainting (white areas will be replaced)",
                    optional=True,
                ),
                IO.Combo.Input(
                    "model",
                    options=["gpt-image-2"],
                    default="gpt-image-2",
                    optional=True,
                ),
                IO.Int.Input(
                    "custom_width",
                    default=1024,
                    min=1024,
                    max=3840,
                    step=16,
                    tooltip="Used only when `size` is 'Custom'. Must be a multiple of 16.",
                    optional=True,
                ),
                IO.Int.Input(
                    "custom_height",
                    default=1024,
                    min=1024,
                    max=3840,
                    step=16,
                    tooltip="Used only when `size` is 'Custom'. Must be a multiple of 16.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.Image.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


GPT_IMAGE_QUALITIES = ("low", "medium", "high")
GPT_IMAGE_25_QUALITIES = ("low", "medium", "high", "xhigh", "max")
GPT_IMAGE_26_MODELS = ("gpt-image-2.6-flare", "gpt-image-2.6-sunburst")


def _gpt_image_shared_inputs(qualities: tuple[str, ...]):
    """Inputs shared by all GPT Image models (quality + reference images + mask)."""
    return [
        IO.Combo.Input(
            "quality",
            default="low",
            options=list(qualities),
            tooltip="Image quality, affects cost and generation time.",
        ),
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, 17)],
                min=0,
            ),
            tooltip="Optional reference image(s) for image editing. Up to 16 images.",
        ),
        IO.Mask.Input(
            "mask",
            optional=True,
            tooltip="Optional mask for inpainting (white areas will be replaced). "
            "Requires exactly one reference image.",
        ),
    ]


def _gpt_image_size_inputs():
    return [
        IO.Combo.Input(
            "size",
            default="auto",
            options=[
                "auto",
                "1024x1024",
                "1024x1536",
                "1536x1024",
                "2048x2048",
                "2048x1152",
                "1152x2048",
                "3840x2160",
                "2160x3840",
                "Custom",
            ],
            tooltip="Image size. Select 'Custom' to use the custom width and height.",
        ),
        IO.Int.Input(
            "custom_width",
            default=1024,
            min=480,
            max=3840,
            step=16,
            tooltip="Used only when `size` is 'Custom'. Must be a multiple of 16.",
        ),
        IO.Int.Input(
            "custom_height",
            default=1024,
            min=480,
            max=3840,
            step=16,
            tooltip="Used only when `size` is 'Custom'. Must be a multiple of 16.",
        ),
    ]


def _gpt_image_2_model_inputs(backgrounds: tuple[str, ...], qualities: tuple[str, ...]):
    return [
        *_gpt_image_size_inputs(),
        IO.Combo.Input(
            "background",
            default="auto",
            options=list(backgrounds),
            tooltip="Return image with or without background.",
        ),
        *_gpt_image_shared_inputs(qualities),
    ]


def _gpt_image_26_model_inputs():
    return [
        *_gpt_image_2_model_inputs(("auto", "opaque", "transparent"), GPT_IMAGE_25_QUALITIES),
        IO.Combo.Input(
            "complexity",
            default="high",
            options=["low", "medium", "high"],
            tooltip="How much the model plans the image before rendering.",
        ),
    ]


class OpenAIGPTImageNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIGPTImageNodeV2",
            display_name="OpenAI GPT Image",
            category="partner/image/OpenAI",
            description="Generates images via OpenAI's GPT Image endpoint.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    default="",
                    multiline=True,
                    tooltip="Text prompt for GPT Image",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option("gpt-image-2.6-flare", _gpt_image_26_model_inputs()),
                        IO.DynamicCombo.Option("gpt-image-2.6-sunburst", _gpt_image_26_model_inputs()),
                        IO.DynamicCombo.Option(
                            "gpt-image-2.5-flare",
                            _gpt_image_2_model_inputs(("auto", "opaque", "transparent"), GPT_IMAGE_25_QUALITIES),
                        ),
                        IO.DynamicCombo.Option(
                            "gpt-image-2.5-sunburst",
                            _gpt_image_2_model_inputs(("auto", "opaque", "transparent"), GPT_IMAGE_25_QUALITIES),
                        ),
                        IO.DynamicCombo.Option(
                            "gpt-image-2",
                            _gpt_image_2_model_inputs(("auto", "opaque"), GPT_IMAGE_QUALITIES),
                        ),
                    ],
                ),
                IO.Int.Input(
                    "n",
                    default=1,
                    min=1,
                    max=8,
                    step=1,
                    tooltip="How many images to generate",
                    display_mode=IO.NumberDisplay.number,
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    step=1,
                    display_mode=IO.NumberDisplay.number,
                    control_after_generate=True,
                    tooltip="not implemented yet in backend",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _gpt_image_v3_inputs(has_complexity: bool):
    complexity = [
        IO.Combo.Input(
            "complexity",
            default="high",
            options=["low", "medium", "high"],
            tooltip="How much the model plans the image before rendering.",
        ),
    ] if has_complexity else []
    return [
        IO.String.Input("prompt", default="", multiline=True),
        *_gpt_image_size_inputs(),
        IO.Combo.Input("background", default="auto", options=["auto", "opaque", "transparent"]),
        IO.Combo.Input("quality", default="low", options=list(GPT_IMAGE_25_QUALITIES)),
        *complexity,
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, 17)],
                min=0,
            ),
            optional=True,
            tooltip="Optional reference images. Up to 16.",
        ),
        IO.Image.Input(
            "markup",
            optional=True,
            tooltip="Annotations drawn over the first reference image, showing where to edit. "
            "Must match that image's size. Connect it together with markup_alpha.",
        ),
        IO.Mask.Input(
            "markup_alpha",
            optional=True,
            tooltip="White marks the annotations in markup. The Painter node's MASK output fits directly. "
            "A Load Image mask needs Invert Mask first.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
    ]


class OpenAIGPTImageNodeV3(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIGPTImageNodeV3",
            display_name="OpenAI GPT Image 2.6",
            category="partner/image/OpenAI",
            description="Generates and edits images via OpenAI's GPT Image endpoint, with annotation-guided edits.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        *[IO.DynamicCombo.Option(model_id, _gpt_image_v3_inputs(True)) for model_id in GPT_IMAGE_26_MODELS],
                        IO.DynamicCombo.Option("gpt-image-2.5-flare", _gpt_image_v3_inputs(False)),
                        IO.DynamicCombo.Option("gpt-image-2.5-sunburst", _gpt_image_v3_inputs(False)),
                    ],
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _gpt_image_gif_inputs():
    return [
        IO.String.Input("prompt", default="", multiline=True),
        IO.Combo.Input(
            "size",
            default="512x512",
            options=[
                "384x384",
                "512x512",
                "640x640",
                "720x720",
                "768x768",
                "960x960",
                "512x288",
                "288x512",
                "1024x576",
                "576x1024",
                "1280x720",
                "720x1280",
            ],
            tooltip="Size of each frame. Larger sizes only fit lower frame counts.",
        ),
        IO.Int.Input(
            "frame_count",
            default=9,
            min=2,
            max=16,
            tooltip="Frames are billed in steps: 2-8, 9, 10-12, 13-16.",
        ),
        IO.Int.Input("frame_duration_ms", default=200, min=20, max=2000, step=10),
        IO.Combo.Input(
            "background",
            default="opaque",
            options=["opaque", "transparent"],
            tooltip="Transparency is kept by Save WEBM with vp9, Save Animated WEBP and Save Animated PNG.",
        ),
        IO.Combo.Input("quality", default="low", options=list(GPT_IMAGE_25_QUALITIES)),
        IO.Combo.Input(
            "complexity",
            default="high",
            options=["low", "medium", "high"],
            tooltip="How much the model plans the animation before rendering.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
    ]


class OpenAIGPTImageGIFNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIGPTImageGIFNode",
            display_name="OpenAI GPT Image 2.6 GIF",
            category="partner/image/OpenAI",
            description="Generates an animated GIF via OpenAI's GPT Image endpoint and outputs its frames and frame rate.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[IO.DynamicCombo.Option(model_id, _gpt_image_gif_inputs()) for model_id in GPT_IMAGE_26_MODELS],
                ),
            ],
            outputs=[
                IO.Image.Output(display_name="frames"),
                IO.Float.Output(display_name="fps"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


def _gpt_image_svg_inputs():
    return [
        IO.String.Input("prompt", default="", multiline=True),
        IO.Combo.Input("size", default="1024x1024", options=["1024x1024", "1024x1536", "1536x1024"]),
        IO.Combo.Input("background", default="auto", options=["auto", "opaque", "transparent"]),
        IO.Combo.Input(
            "quality",
            default="low",
            options=list(GPT_IMAGE_25_QUALITIES),
            tooltip="Quality of the reference image the SVG is drawn from.",
        ),
        IO.Combo.Input(
            "complexity",
            default="high",
            options=["low", "medium", "high"],
            tooltip="How much the model plans the reference image before rendering.",
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            display_mode=IO.NumberDisplay.number,
            control_after_generate=True,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
    ]


class OpenAIGPTImageSVGNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIGPTImageSVGNode",
            display_name="OpenAI GPT Image 2.6 SVG",
            category="partner/image/OpenAI",
            description="Generates an SVG via OpenAI's GPT Image endpoint.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[IO.DynamicCombo.Option(model_id, _gpt_image_svg_inputs()) for model_id in GPT_IMAGE_26_MODELS],
                ),
            ],
            outputs=[IO.SVG.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class OpenAIChatNode(IO.ComfyNode):
    """
    Node to generate text responses from an OpenAI model.
    """

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIChatNode",
            display_name="OpenAI ChatGPT",
            category="partner/text/OpenAI",
            description="Generate text responses from an OpenAI model.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    default="",
                    multiline=True,
                    tooltip="Text inputs to the model, used to generate a response.",
                ),
                IO.Boolean.Input(
                    "persist_context",
                    default=False,
                    tooltip="This parameter is deprecated and has no effect.",
                    advanced=True,
                ),
                IO.Combo.Input(
                    "model",
                    options=SupportedOpenAIModel,
                    default=SupportedOpenAIModel.gpt_6_2_sol,
                    tooltip="The model used to generate the response",
                ),
                IO.Image.Input(
                    "images",
                    tooltip="Optional image(s) to use as context for the model. To include multiple images, you can use the Batch Images node.",
                    optional=True,
                ),
                IO.Custom("OPENAI_INPUT_FILES").Input(
                    "files",
                    optional=True,
                    tooltip="Optional file(s) to use as context for the model. Accepts inputs from the OpenAI Chat Input Files node.",
                ),
                IO.Custom("OPENAI_CHAT_CONFIG").Input(
                    "advanced_options",
                    optional=True,
                    tooltip="Optional configuration for the model. Accepts inputs from the OpenAI Chat Advanced Options node.",
                ),
            ],
            outputs=[
                IO.String.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def get_message_content_from_response(cls, response: OpenAIResponse) -> list[OutputContent]:
        """Extract message content from the API response."""
        for output in response.output:
            if output.type == "message" and output.phase != "commentary":
                return output.content
        raise TypeError("No output message found in response")

    @classmethod
    def get_text_from_message_content(cls, message_content: list[OutputContent]) -> str:
        """Extract text content from message content."""
        for content_item in message_content:
            if content_item.type == "output_text":
                return str(content_item.text)
        return "No text output found in response"

    @classmethod
    def tensor_to_input_image_content(cls, image: torch.Tensor, detail_level: str = "auto") -> InputImageContent:
        """Convert a tensor to an input image content object."""
        return InputImageContent(
            detail=detail_level,
            image_url=f"data:image/png;base64,{tensor_to_base64_string(image)}",
            type="input_image",
        )

    @classmethod
    def create_input_message_contents(
        cls,
        prompt: str,
        image: torch.Tensor | None = None,
        files: list[InputFileContent] | None = None,
    ) -> list[InputTextContent | InputImageContent | InputFileContent]:
        """Create a list of input message contents from prompt and optional image."""
        content_list: list[InputTextContent | InputImageContent | InputFileContent] = [
            InputTextContent(text=prompt, type="input_text"),
        ]
        if image is not None:
            for i in range(image.shape[0]):
                content_list.append(
                    InputImageContent(
                        detail="auto",
                        image_url=f"data:image/png;base64,{tensor_to_base64_string(image[i].unsqueeze(0))}",
                        type="input_image",
                    )
                )
        if files is not None:
            content_list.extend(files)
        return content_list

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


OPENAI_CHAT_V2_DEFAULT_EFFORT: dict[str, str] = {
    "gpt-6.2-sol": "medium",
    "gpt-6.2-astra": "medium",
    "gpt-6-astra": "medium",
    "gpt-6.1-sol": "medium",
    "gpt-6.1-terra": "medium",
    "gpt-6-sol": "medium",
    "gpt-6-luna": "medium",
    "gpt-5.6-sol": "medium",
    "gpt-5.6-terra": "medium",
    "gpt-5.6-luna": "medium",
    "gpt-5.5-pro": "high",
    "gpt-5.5": "medium",
}


def _openai_chat_v2_model_inputs(model_id: str, default_effort: str):
    return [
        IO.String.Input(
            "prompt",
            multiline=True,
            default="",
            tooltip="Text input to the model.",
        ),
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, 17)],
                min=0,
            ),
            tooltip="Optional image(s) to use as context for the model.",
        ),
        IO.Custom("OPENAI_INPUT_FILES").Input(
            "files",
            optional=True,
            tooltip="Optional file(s) to use as context for the model. "
            "Accepts inputs from the OpenAI ChatGPT Input Files node.",
        ),
        IO.Combo.Input(
            "reasoning_effort",
            options=list(SUPPORTED_REASONING_EFFORTS[model_id]),
            default=default_effort,
            tooltip="How much the model reasons before answering. Higher levels use more tokens and take longer.",
        ),
        IO.Int.Input(
            "max_output_tokens",
            default=32768,
            min=16,
            max=128000,
            tooltip="Maximum tokens to generate, including reasoning tokens. "
            "A low value with a high reasoning_effort can leave no room for the answer.",
            advanced=True,
        ),
        IO.Int.Input(
            "seed",
            default=42,
            min=0,
            max=2147483647,
            control_after_generate=True,
            tooltip="Seed controls whether the node should re-run; results are non-deterministic regardless of seed.",
        ),
        IO.String.Input(
            "system_prompt",
            multiline=True,
            default="",
            advanced=True,
            tooltip="Foundational instructions that dictate the model's behavior.",
        ),
    ]


class OpenAIChatNodeV2(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIChatNodeV2",
            display_name="OpenAI ChatGPT",
            category="partner/text/OpenAI",
            essentials_category="Text Generation",
            description="Generate text responses with OpenAI's GPT models. "
            "Provide a text prompt and, optionally, images or files as context.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(model_id, _openai_chat_v2_model_inputs(model_id, default_effort))
                        for model_id, default_effort in OPENAI_CHAT_V2_DEFAULT_EFFORT.items()
                    ],
                    tooltip="The model used to generate the response.",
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


class OpenAIInputFiles(IO.ComfyNode):
    """
    Loads and formats input files for OpenAI API.
    """

    @classmethod
    def define_schema(cls):
        """
        For details about the supported file input types, see:
        https://platform.openai.com/docs/guides/pdf-files?api-mode=responses
        """
        input_dir = folder_paths.get_input_directory()
        input_files = [
            f
            for f in os.scandir(input_dir)
            if f.is_file()
            and (f.name.endswith(".txt") or f.name.endswith(".pdf"))
            and f.stat().st_size < 32 * 1024 * 1024
        ]
        input_files = sorted(input_files, key=lambda x: x.name)
        input_files = [f.name for f in input_files]
        return IO.Schema(
            node_id="OpenAIInputFiles",
            display_name="OpenAI ChatGPT Input Files",
            category="partner/text/OpenAI",
            description="Loads and prepares input files (text, pdf, etc.) to include as inputs for the OpenAI Chat Node. The files will be read by the OpenAI model when generating a response. 🛈 TIP: Can be chained together with other OpenAI Input File nodes.",
            inputs=[
                IO.Combo.Input(
                    "file",
                    options=input_files,
                    default=input_files[0] if input_files else None,
                    tooltip="Input files to include as context for the model. Only accepts text (.txt) and PDF (.pdf) files for now.",
                ),
                IO.Custom("OPENAI_INPUT_FILES").Input(
                    "OPENAI_INPUT_FILES",
                    tooltip="An optional additional file(s) to batch together with the file loaded from this node. Allows chaining of input files so that a single message can include multiple input files.",
                    optional=True,
                ),
            ],
            outputs=[
                IO.Custom("OPENAI_INPUT_FILES").Output(),
            ],
        )

    @classmethod
    def create_input_file_content(cls, file_path: str) -> InputFileContent:
        return InputFileContent(
            file_data=text_filepath_to_data_uri(file_path),
            filename=os.path.basename(file_path),
            type="input_file",
        )

    @classmethod
    def execute(cls, file: str, OPENAI_INPUT_FILES: list[InputFileContent] = []) -> IO.NodeOutput:
        """
        Loads and formats input files for OpenAI API.
        """
        file_path = folder_paths.get_annotated_filepath(file)
        input_file_content = cls.create_input_file_content(file_path)
        files = [input_file_content] + OPENAI_INPUT_FILES
        return IO.NodeOutput(files)


class OpenAIChatConfig(IO.ComfyNode):
    """Allows setting additional configuration for the OpenAI Chat Node."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenAIChatConfig",
            display_name="OpenAI ChatGPT Advanced Options",
            category="partner/text/OpenAI",
            description="Allows specifying advanced configuration options for the OpenAI Chat Nodes.",
            inputs=[
                IO.Combo.Input(
                    "truncation",
                    options=["auto", "disabled"],
                    default="auto",
                    tooltip="The truncation strategy to use for the model response. auto: If the context of this response and previous ones exceeds the model's context window size, the model will truncate the response to fit the context window by dropping input items in the middle of the conversation.disabled: If a model response will exceed the context window size for a model, the request will fail with a 400 error",
                    advanced=True,
                ),
                IO.Int.Input(
                    "max_output_tokens",
                    min=16,
                    default=4096,
                    max=16384,
                    tooltip="An upper bound for the number of tokens that can be generated for a response, including visible output tokens and reasoning tokens",
                    optional=True,
                    advanced=True,
                ),
                IO.String.Input(
                    "instructions",
                    multiline=True,
                    optional=True,
                    tooltip="Instructions for the model on how to generate the response",
                ),
                IO.Combo.Input(
                    "reasoning_effort",
                    options=REASONING_EFFORT_OPTIONS,
                    default="default",
                    optional=True,
                    tooltip="Supported levels vary by model. An unsupported level stops the run and lists the valid ones. "
                    "'default' lets the model choose.",
                ),
            ],
            outputs=[
                IO.Custom("OPENAI_CHAT_CONFIG").Output(),
            ],
            is_deprecated=True,
        )

    @classmethod
    def execute(
        cls,
        truncation: bool,
        instructions: str | None = None,
        max_output_tokens: int | None = None,
        reasoning_effort: str | None = None,
    ) -> IO.NodeOutput:
        """
        Configure advanced options for the OpenAI Chat Node.

        Note:
            While `top_p` and `temperature` are listed as properties in the
            spec, they are not supported for all models (e.g., gpt-6.1-sol).
            They are not exposed as inputs at all to avoid having to manually
            remove depending on model choice.
        """
        return IO.NodeOutput(
            ModelResponseProperties(
                instructions=instructions,
                truncation=truncation,
                max_output_tokens=max_output_tokens,
                reasoning=None if reasoning_effort in (None, "default") else Reasoning(effort=reasoning_effort),
            )
        )


class OpenAIExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            OpenAIGPTImage1,
            OpenAIGPTImageNodeV2,
            OpenAIGPTImageNodeV3,
            OpenAIGPTImageGIFNode,
            OpenAIGPTImageSVGNode,
            OpenAIChatNode,
            OpenAIChatNodeV2,
            OpenAIInputFiles,
            OpenAIChatConfig,
        ]


async def comfy_entrypoint() -> OpenAIExtension:
    return OpenAIExtension()
