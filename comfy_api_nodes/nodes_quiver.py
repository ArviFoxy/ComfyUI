from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension

_ARROW_MODELS = ["arrow-2", "arrow-2-telos"]
_EFFORT_LEVELS = ["low", "medium", "high", "xhigh"]
_NO_SAMPLING_MODELS = ("arrow-2-telos",)
_REFERENCE_CAPS = {"arrow-2": 14, "arrow-2-telos": 14}


def _reasoning_effort_input():
    return IO.Combo.Input(
        "reasoning_effort",
        options=_EFFORT_LEVELS,
        default="high",
        optional=True,
        tooltip="How much reasoning the model spends before drawing. Higher levels improve "
        "detail and cost more tokens.",
    )


def _arrow_sampling_inputs():
    """Shared sampling inputs for all Arrow model variants."""
    return [
        IO.Float.Input(
            "temperature",
            default=1.0,
            min=0.0,
            max=2.0,
            step=0.1,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Randomness control. Higher values increase randomness.",
            advanced=True,
        ),
        IO.Float.Input(
            "top_p",
            default=1.0,
            min=0.05,
            max=1.0,
            step=0.05,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Nucleus sampling parameter.",
            advanced=True,
        ),
        IO.Float.Input(
            "presence_penalty",
            default=0.0,
            min=-2.0,
            max=2.0,
            step=0.1,
            display_mode=IO.NumberDisplay.slider,
            tooltip="Token presence penalty.",
            advanced=True,
        ),
    ]


def _v2_view_box_inputs():
    return [
        IO.Int.Input(
            "width",
            default=0,
            min=0,
            max=8192,
            tooltip="Width of the output SVG canvas (viewBox), in user units. Set both width and "
            "height to control the output size and aspect ratio; leave either at 0 to let the model "
            "choose, which usually gives a square canvas.",
            advanced=True,
        ),
        IO.Int.Input(
            "height",
            default=0,
            min=0,
            max=8192,
            tooltip="Height of the output SVG canvas (viewBox), in user units. Set both width and "
            "height to control the output size and aspect ratio; leave either at 0 to let the model "
            "choose, which usually gives a square canvas.",
            advanced=True,
        ),
    ]


def _v2_seed_input():
    return IO.Int.Input(
        "seed",
        default=42,
        min=0,
        max=2147483647,
        control_after_generate=True,
        tooltip="Seed to determine if node should re-run; "
        "actual results are nondeterministic regardless of seed.",
    )


def _v2_model_tail(model):
    inputs = [
        IO.Combo.Input(
            "reasoning_effort",
            options=_EFFORT_LEVELS,
            default="high",
            tooltip="How much reasoning the model spends before drawing. Higher levels improve "
            "detail and cost more tokens.",
        )
    ]
    if model not in _NO_SAMPLING_MODELS:
        inputs.extend(_arrow_sampling_inputs())
    inputs.extend(_v2_view_box_inputs())
    inputs.append(_v2_seed_input())
    return inputs


def _v2_text_option(model):
    cap = _REFERENCE_CAPS[model]
    return IO.DynamicCombo.Option(
        model,
        [
            IO.String.Input(
                "prompt",
                multiline=True,
                default="",
                tooltip="Text description of the desired SVG output.",
            ),
            IO.String.Input(
                "instructions",
                multiline=True,
                default="",
                tooltip="Additional style or formatting guidance.",
                optional=True,
                advanced=True,
            ),
            IO.Autogrow.Input(
                "reference_images",
                template=IO.Autogrow.TemplatePrefix(
                    IO.Image.Input("image"),
                    prefix="ref_",
                    min=0,
                    max=cap,
                ),
                tooltip=f"Up to {cap} reference images to guide the generation.",
                optional=True,
            ),
            *_v2_model_tail(model),
        ],
    )


def _v2_image_option(model):
    return IO.DynamicCombo.Option(
        model,
        [
            IO.Image.Input("image", tooltip="Input image to vectorize."),
            IO.Boolean.Input(
                "auto_crop",
                default=False,
                tooltip="Automatically crop to the dominant subject.",
                advanced=True,
            ),
            IO.Int.Input(
                "target_size",
                default=0,
                min=0,
                max=4096,
                tooltip="Square resize applied to the input image before vectorizing, in pixels, "
                "128 to 4096. 0 keeps the source size, which vectorizes more cleanly than forcing a "
                "resize. This does not set the output canvas; use width and height for that.",
                advanced=True,
            ),
            *_v2_model_tail(model),
        ],
    )


class QuiverTextToSVGNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QuiverTextToSVGNode",
            display_name="Quiver Text to SVG (Legacy)",
            category="partner/image/Quiver",
            description="Generate an SVG from a text prompt using Quiver AI.",
            inputs=[
                IO.String.Input(
                    "prompt",
                    multiline=True,
                    default="",
                    tooltip="Text description of the desired SVG output.",
                ),
                IO.String.Input(
                    "instructions",
                    multiline=True,
                    default="",
                    tooltip="Additional style or formatting guidance.",
                    optional=True,
                    advanced=True,
                ),
                IO.Autogrow.Input(
                    "reference_images",
                    template=IO.Autogrow.TemplatePrefix(
                        IO.Image.Input("image"),
                        prefix="ref_",
                        min=0,
                        max=4,
                    ),
                    tooltip="Up to 4 reference images to guide the generation.",
                    optional=True,
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[IO.DynamicCombo.Option(m, _arrow_sampling_inputs()) for m in _ARROW_MODELS],
                    tooltip="Model to use for SVG generation.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; "
                    "actual results are nondeterministic regardless of seed.",
                ),
                _reasoning_effort_input(),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QuiverImageToSVGNode(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QuiverImageToSVGNode",
            display_name="Quiver Image to SVG (Legacy)",
            category="partner/image/Quiver",
            description="Vectorize a raster image into SVG using Quiver AI.",
            inputs=[
                IO.Image.Input(
                    "image",
                    tooltip="Input image to vectorize.",
                ),
                IO.Boolean.Input(
                    "auto_crop",
                    default=False,
                    tooltip="Automatically crop to the dominant subject.",
                    advanced=True,
                ),
                IO.DynamicCombo.Input(
                    "model",
                    options=[
                        IO.DynamicCombo.Option(
                            m,
                            [
                                IO.Int.Input(
                                    "target_size",
                                    default=0,
                                    min=0,
                                    max=4096,
                                    tooltip="Square resize target in pixels, 128 to 4096. 0 keeps the source "
                                    "image size, which vectorizes more cleanly than forcing a resize.",
                                    advanced=True,
                                ),
                                *_arrow_sampling_inputs(),
                            ],
                        )
                        for m in _ARROW_MODELS
                    ],
                    tooltip="Model to use for SVG vectorization.",
                ),
                IO.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=2147483647,
                    control_after_generate=True,
                    tooltip="Seed to determine if node should re-run; "
                    "actual results are nondeterministic regardless of seed.",
                ),
                _reasoning_effort_input(),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
            is_deprecated=True,
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QuiverTextToSVGNodeV2(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QuiverTextToSVGNodeV2",
            display_name="Quiver Text to SVG",
            category="partner/image/Quiver",
            description="Generate an SVG from a text prompt using Quiver AI.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_v2_text_option(model) for model in _ARROW_MODELS],
                    tooltip="Model to use for SVG generation.",
                ),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QuiverImageToSVGNodeV2(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="QuiverImageToSVGNodeV2",
            display_name="Quiver Image to SVG",
            category="partner/image/Quiver",
            description="Vectorize a raster image into SVG using Quiver AI.",
            inputs=[
                IO.DynamicCombo.Input(
                    "model",
                    options=[_v2_image_option(model) for model in _ARROW_MODELS],
                    tooltip="Model to use for SVG vectorization.",
                ),
            ],
            outputs=[
                IO.SVG.Output(),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class QuiverExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            QuiverTextToSVGNode,
            QuiverImageToSVGNode,
            QuiverTextToSVGNodeV2,
            QuiverImageToSVGNodeV2,
        ]


async def comfy_entrypoint() -> QuiverExtension:
    return QuiverExtension()
