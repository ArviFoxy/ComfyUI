"""API Nodes for OpenRouter chat completions: LLM text generation and image generation."""

from dataclasses import dataclass
from typing import Literal

from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension


Profile = Literal["standard", "reasoning", "frontier_reasoning", "always_reasoning", "perplexity", "perplexity_reasoning"]


@dataclass(frozen=True)
class _ModelSpec:
    slug: str  # exact OpenRouter model id
    profile: Profile
    price_in: float  # USD per token (prompt)
    price_out: float  # USD per token (completion)
    max_images: int = 0  # 0 = no image input; otherwise max URL-passed images supported
    max_videos: int = 0  # 0 = no video input; otherwise max URL-passed videos supported
    min_video_duration: int = 0
    max_video_bytes: int = 0
    min_image_side: int = 0
    min_image_pixels: int = 0
    max_image_aspect: int = 0


MODELS: list[_ModelSpec] = [
    _ModelSpec("anthropic/claude-opus-5", "frontier_reasoning", 0.00000715, 0.00003575, max_images=20),
    _ModelSpec("anthropic/claude-opus-4.8", "frontier_reasoning", 0.00000715, 0.00003575, max_images=20),
    _ModelSpec("anthropic/claude-opus-4.7", "frontier_reasoning", 0.00000715, 0.00003575, max_images=20),
    _ModelSpec("anthropic/claude-fable-5", "frontier_reasoning", 0.0000143, 0.0000715, max_images=20),
    _ModelSpec("anthropic/claude-sonnet-5", "frontier_reasoning", 0.00000286, 0.0000143, max_images=20),
    _ModelSpec("anthropic/claude-haiku-4.5", "frontier_reasoning", 0.00000143, 0.00000715, max_images=20),
    _ModelSpec("openai/gpt-5.6-sol-pro", "frontier_reasoning", 0.00000715, 0.0000429, max_images=20),
    _ModelSpec("openai/gpt-5.6-sol", "frontier_reasoning", 0.00000715, 0.0000429, max_images=20),
    _ModelSpec("openai/gpt-5.6-terra-pro", "frontier_reasoning", 0.000003575, 0.00002145, max_images=20),
    _ModelSpec("openai/gpt-5.6-terra", "frontier_reasoning", 0.000003575, 0.00002145, max_images=20),
    _ModelSpec("openai/gpt-5.6-luna-pro", "frontier_reasoning", 0.00000143, 0.00000858, max_images=20),
    _ModelSpec("openai/gpt-5.6-luna", "frontier_reasoning", 0.00000143, 0.00000858, max_images=20),
    _ModelSpec("openai/gpt-5.5-pro", "frontier_reasoning", 0.0000429, 0.0002574, max_images=20),
    _ModelSpec("openai/gpt-5.5", "frontier_reasoning", 0.00000715, 0.0000429, max_images=20),
    _ModelSpec("google/gemini-3.5-flash", "reasoning", 0.000002145, 0.00001287, max_images=20, max_videos=4),
    _ModelSpec("x-ai/grok-4.5", "reasoning", 0.00000286, 0.00000858, max_images=20, min_image_side=8, min_image_pixels=512),
    _ModelSpec("x-ai/grok-4.20", "reasoning", 0.0000017875, 0.000003575, max_images=20, min_image_side=8, min_image_pixels=512),
    _ModelSpec("x-ai/grok-4.3", "reasoning", 0.0000017875, 0.000003575, max_images=20, min_image_side=8, min_image_pixels=512),
    _ModelSpec("meta/muse-wonder", "always_reasoning", 0.00000572, 0.0000286, max_images=50, max_videos=5, max_video_bytes=50 * 1024 * 1024),
    _ModelSpec("meta/muse-spark-1.3", "always_reasoning", 0.0000017875, 0.0000060775, max_images=50, max_videos=5, max_video_bytes=50 * 1024 * 1024),
    _ModelSpec("meta/muse-ember", "always_reasoning", 0.000000143, 0.000000715, max_images=50, max_videos=5, max_video_bytes=50 * 1024 * 1024),
    _ModelSpec("deepseek/deepseek-v4-pro", "reasoning", 0.00000062205, 0.0000012441),
    _ModelSpec("deepseek/deepseek-v4-flash", "reasoning", 0.00000016016, 0.00000032032),
    _ModelSpec("deepseek/deepseek-v3.2", "reasoning", 0.00000036036, 0.00000054054),
    _ModelSpec("qwen/qwen3.6-plus", "reasoning", 0.00000046475, 0.0000027885, max_images=10, max_videos=4, min_video_duration=2, min_image_side=10, max_image_aspect=200),
    _ModelSpec("qwen/qwen3.6-flash", "reasoning", 0.000000268125, 0.00000160875, max_images=10, max_videos=4, min_video_duration=2, min_image_side=10, max_image_aspect=200),
    _ModelSpec("mistralai/mistral-large-2512", "standard", 0.000000715, 0.000002145, max_images=8),
    _ModelSpec("mistralai/mistral-medium-3-5", "reasoning", 0.000002145, 0.000010725, max_images=8),
    _ModelSpec("z-ai/glm-4.6", "reasoning", 0.0000006149, 0.0000024882),
    _ModelSpec("z-ai/glm-5", "reasoning", 0.000000858, 0.0000027456),
    _ModelSpec("moonshotai/kimi-k3", "reasoning", 0.00000429, 0.00002145, max_images=10),
    _ModelSpec("moonshotai/kimi-k2.6", "reasoning", 0.0000010439, 0.0000049907, max_images=10),
    _ModelSpec("perplexity/sonar-pro", "perplexity", 0.00000429, 0.00002145),
    _ModelSpec("perplexity/sonar-reasoning-pro", "perplexity_reasoning", 0.00000286, 0.00001144),
    _ModelSpec("perplexity/sonar-deep-research", "perplexity_reasoning", 0.00000286, 0.00001144),
]

_REASONING_EFFORTS = ["off", "low", "medium", "high"]
_ALWAYS_REASONING_EFFORTS = ["minimal", "low", "medium", "high"]
_SEARCH_CONTEXT_SIZES = ["low", "medium", "high"]


def _reasoning_extra_inputs() -> list:
    return [
        IO.Combo.Input(
            "reasoning_effort",
            options=_REASONING_EFFORTS,
            default="off",
            tooltip="Reasoning effort. 'off' disables reasoning entirely.",
            advanced=True,
        ),
    ]


def _always_reasoning_extra_inputs() -> list:
    return [
        IO.Combo.Input(
            "reasoning_effort",
            options=_ALWAYS_REASONING_EFFORTS,
            default="minimal",
            tooltip="Reasoning effort. These models always reason; 'minimal' is the lowest level.",
            advanced=True,
        ),
    ]


def _perplexity_extra_inputs() -> list:
    return [
        IO.Combo.Input(
            "search_context_size",
            options=_SEARCH_CONTEXT_SIZES,
            default="medium",
            tooltip="How much web search context to retrieve. Larger = more grounded but slower/pricier.",
            advanced=True,
        ),
    ]


def _profile_inputs(profile: Profile) -> list:
    if profile == "standard":
        return []
    if profile in ("reasoning", "frontier_reasoning"):
        return _reasoning_extra_inputs()
    if profile == "always_reasoning":
        return _always_reasoning_extra_inputs()
    if profile == "perplexity":
        return _perplexity_extra_inputs()
    if profile == "perplexity_reasoning":
        return _perplexity_extra_inputs() + _reasoning_extra_inputs()
    raise ValueError(f"Unknown profile: {profile}")


def _media_inputs(spec: _ModelSpec) -> list:
    extras: list = []
    if spec.max_images > 0:
        extras.append(
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplateNames(
                    IO.Image.Input("image"),
                    names=[f"image_{i}" for i in range(1, spec.max_images + 1)],
                    min=0,
                ),
                tooltip=f"Optional reference image(s) — up to {spec.max_images}. Sent as URLs.",
            )
        )
    if spec.max_videos > 0:
        extras.append(
            IO.Autogrow.Input(
                "videos",
                template=IO.Autogrow.TemplateNames(
                    IO.Video.Input("video"),
                    names=[f"video_{i}" for i in range(1, spec.max_videos + 1)],
                    min=0,
                ),
                tooltip=f"Optional reference video(s) — up to {spec.max_videos}. Sent as URLs.",
            )
        )
    return extras


def _inputs_for_model(spec: _ModelSpec) -> list:
    return _profile_inputs(spec.profile) + _media_inputs(spec)


def _build_model_options() -> list[IO.DynamicCombo.Option]:
    return [IO.DynamicCombo.Option(spec.slug, _inputs_for_model(spec)) for spec in MODELS]


class OpenRouterLLMNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenRouterLLMNode",
            display_name="OpenRouter LLM",
            category="partner/text/OpenRouter",
            essentials_category="Text Generation",
            description=(
                "Generate text responses through OpenRouter. Routes to a curated set of popular "
                "models from Anthropic (Claude), OpenAI (GPT), Google (Gemini), xAI (Grok), Meta (Muse), "
                "DeepSeek, Qwen, Mistral, Z.AI (GLM), Moonshot (Kimi), and Perplexity Sonar."
            ),
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text input to the model.",
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=_build_model_options(),
                    tooltip="The OpenRouter model used to generate the response.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed for sampling. Set to 0 to omit. Most models treat this as a hint only.",
                ),
                IO.String.Input(
                    "system_prompt",
                    multiline=True,
                    default="",
                    optional=True,
                    advanced=True,
                    tooltip="Foundational instructions that dictate the model's behavior.",
                ),
            ],
            outputs=[IO.String.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


@dataclass(frozen=True)
class _ImageModelSpec:
    slug: str
    price_text: float
    price_image_in: float
    price_image_out: float


IMAGE_MODELS: list[_ImageModelSpec] = [
    _ImageModelSpec("microsoft/mai-image-2.6", 0.000005, 0.000008, 0.000038),
    _ImageModelSpec("microsoft/mai-image-2.6-flash", 0.00000175, 0.0000025, 0.000019),
]

_IMAGE_SIZES: dict[str, dict[str, tuple[int, int]]] = {
    "1K": {
        "1:1": (1024, 1024),
        "16:9": (1360, 768),
        "9:16": (768, 1360),
        "3:2": (1152, 768),
        "2:3": (768, 1152),
        "4:3": (1024, 768),
        "3:4": (768, 1024),
    },
    "1.5K": {
        "1:1": (1536, 1536),
        "16:9": (2048, 1152),
        "9:16": (1152, 2048),
        "3:2": (1872, 1248),
        "2:3": (1248, 1872),
        "4:3": (1760, 1312),
        "3:4": (1312, 1760),
    },
}
_IMAGE_AUTO_ASPECT_RATIO = "auto"
_IMAGE_ASPECT_RATIOS = [*_IMAGE_SIZES["1K"], _IMAGE_AUTO_ASPECT_RATIO]
_IMAGE_PROMPT_MAX_CHARS = 20000
_IMAGE_MAX_REFERENCES = 5


def _image_model_option(spec: _ImageModelSpec) -> IO.DynamicCombo.Option:
    return IO.DynamicCombo.Option(
        spec.slug,
        [
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Describes the image to generate, or the edit to apply to the reference images. "
                f"Up to {_IMAGE_PROMPT_MAX_CHARS} characters.",
            ),
            IO.Combo.Input(
                "aspect_ratio",
                options=_IMAGE_ASPECT_RATIOS,
                default="1:1",
                tooltip="Aspect ratio of the generated image, also applied when reference images are connected. "
                "'auto' lets the model choose the ratio for text to image (rendered at the 1.5K size) and keeps "
                "the aspect ratio of the first reference image when editing.",
            ),
            IO.Combo.Input(
                "resolution",
                options=list(_IMAGE_SIZES),
                default="1K",
                tooltip="Output size tier. 1K is about 1 megapixel (1:1 is 1024x1024, 16:9 is 1360x768); "
                "1.5K is about 2.3 megapixels (1:1 is 1536x1536, 16:9 is 2048x1152). Ignored when aspect_ratio is 'auto'.",
            ),
            IO.Autogrow.Input(
                "images",
                template=IO.Autogrow.TemplateNames(
                    IO.Image.Input("image"),
                    names=[f"image_{i}" for i in range(1, _IMAGE_MAX_REFERENCES + 1)],
                    min=0,
                ),
                tooltip=f"Up to {_IMAGE_MAX_REFERENCES} reference images for image-guided editing; "
                "a batched input counts once per image.",
            ),
            IO.Int.Input(
                "seed",
                default=42,
                min=0,
                max=2147483647,
                step=1,
                display_mode=IO.NumberDisplay.number,
                control_after_generate=True,
                tooltip="Seed to determine if node should re-run; the API has no seed, "
                "so actual results are nondeterministic regardless of this value.",
            ),
        ],
    )


class OpenRouterImageNode(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="OpenRouterImageNode",
            display_name="OpenRouter Image",
            category="partner/image/OpenRouter",
            description=(
                "Generate or edit images through OpenRouter with Microsoft's MAI-Image-2.6 models: "
                "text to image, or image-guided editing with up to five reference images, "
                "in seven aspect ratios at 1K or 1.5K."
            ),
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_image_model_option(spec) for spec in IMAGE_MODELS],
                    tooltip="The OpenRouter image model used to generate the image.",
                ),
            ],
            outputs=[IO.Image.Output()],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class OpenRouterExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [OpenRouterLLMNode, OpenRouterImageNode]


async def comfy_entrypoint() -> OpenRouterExtension:
    return OpenRouterExtension()
