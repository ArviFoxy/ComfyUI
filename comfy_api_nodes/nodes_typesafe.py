from typing_extensions import override

from comfy_api.latest import IO, ComfyExtension, Input

JEV_MAX_IMAGES = 32


def _jev_inputs() -> list[Input]:
    return [
        IO.Autogrow.Input(
            "images",
            template=IO.Autogrow.TemplateNames(
                IO.Image.Input("image"),
                names=[f"image_{i}" for i in range(1, JEV_MAX_IMAGES + 1)],
                min=0,
            ),
            optional=True,
            tooltip=f"The images the question is about. Up to {JEV_MAX_IMAGES} images in total; "
            "more than 4 are sent at a smaller size.",
        ),
        IO.String.Input(
            "text",
            multiline=True,
            force_input=True,
            optional=True,
            tooltip="The text the question is about, such as a prompt or an LLM response.",
        ),
    ]


class TypeSafeJevYesNo(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TypeSafeJevYesNo",
            display_name="TypeSafe Jev (Yes/No)",
            category="partner/text/TypeSafe",
            description="Ask a yes/no question about text or images. "
            "Connect `result` to an If/Else Switch node to choose between two paths.",
            search_aliases=["if", "condition", "check", "filter", "classify", "verify", "yes no", "boolean"],
            inputs=[
                IO.Combo.Input("model", options=["jev-1.14.0"]),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="Is there a person in the image?",
                    tooltip="A question with a yes or no answer about what is connected. "
                    "Ask it so that yes is the case you act on. With several inputs, use the socket names, "
                    "for example 'Does image_2 show the same person as image_1?'",
                ),
                IO.Float.Input(
                    "threshold",
                    default=0.5,
                    min=0.01,
                    max=0.99,
                    step=0.01,
                    tooltip="The answer is yes when the probability of yes is at least this value.",
                ),
                *_jev_inputs(),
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


class TypeSafeJevChoice(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TypeSafeJevChoice",
            display_name="TypeSafe Jev (Choice)",
            category="partner/text/TypeSafe",
            description="Pick one of your options for text or images. "
            "Connect `choice` to a Branch node whose inputs carry the option names, or use `option_index`.",
            search_aliases=["classify", "category", "route", "select", "label", "choose"],
            inputs=[
                IO.Combo.Input("model", options=["jev-1.14.0"]),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="What style is the image?",
                    tooltip="The question the options answer. With several inputs, use the socket names, "
                    "for example 'Which season is shown in image_1?'",
                ),
                IO.String.Input(
                    "options",
                    multiline=True,
                    default="photo\nillustration\n3d render\nanime\nsketch\nother",
                    tooltip="One option per line. "
                    "Add an option such as `other` for inputs that fit none of them.",
                ),
                *_jev_inputs(),
            ],
            outputs=[
                IO.String.Output(display_name="choice"),
                IO.Int.Output(
                    display_name="option_index",
                    tooltip="Position of the chosen option in the options list, starting at 0.",
                ),
                IO.Float.Output(
                    display_name="confidence",
                    tooltip="How sure Jev is, from 0 (no clear winner) to 1 (certain).",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TypeSafeJevPickImage(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TypeSafeJevPickImage",
            display_name="TypeSafe Jev (Pick Image)",
            category="partner/text/TypeSafe",
            description="Pick one image from a batch. Connect `index` to Get Image from Batch to keep the picked image.",
            search_aliases=["pick best", "best image", "select image", "best of", "rank images"],
            inputs=[
                IO.Combo.Input("model", options=["jev-1.14.0"]),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="Which image best matches the prompt in text? "
                    "If there is no text, which image has the best quality?",
                    tooltip="Which image to pick. Connect the prompt to `text` to pick the image that matches it best.",
                ),
                IO.Image.Input("images", tooltip=f"The images to choose from, 2 to {JEV_MAX_IMAGES}."),
                IO.String.Input(
                    "text",
                    multiline=True,
                    force_input=True,
                    optional=True,
                    tooltip="The text the question is about, such as the prompt the images were made from.",
                ),
            ],
            outputs=[
                IO.Int.Output(
                    display_name="index",
                    tooltip="Position of the picked image in the batch, starting at 0.",
                ),
                IO.Float.Output(
                    display_name="confidence",
                    tooltip="How sure Jev is, from 0 (no clear winner) to 1 (certain).",
                ),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    @classmethod
    def execute(cls, *args, **kwargs):
        raise NotImplementedError(f"{cls.__name__} has no direct provider implementation.")


class TypeSafeJevScore(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TypeSafeJevScore",
            display_name="TypeSafe Jev (Score)",
            category="partner/text/TypeSafe",
            description="Rate text or images from 1 to 10. Connect `result` to an If/Else Switch node to act on the score.",
            search_aliases=["rate", "rating", "quality", "grade", "judge", "evaluate"],
            inputs=[
                IO.Combo.Input("model", options=["jev-1.14.0"]),
                IO.String.Input(
                    "question",
                    multiline=True,
                    default="Rate the technical quality of the image from 1 (worst) to 10 (best).",
                    tooltip="What to rate, on a scale from 1 to 10. Say what 1 and 10 mean, as in the example.",
                ),
                IO.Float.Input(
                    "threshold",
                    default=5.0,
                    min=1.0,
                    max=10.0,
                    step=0.1,
                    tooltip="`result` is true when the score is at least this value.",
                ),
                *_jev_inputs(),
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


class TypeSafeExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            TypeSafeJevYesNo,
            TypeSafeJevChoice,
            TypeSafeJevPickImage,
            TypeSafeJevScore,
        ]


async def comfy_entrypoint() -> TypeSafeExtension:
    return TypeSafeExtension()
