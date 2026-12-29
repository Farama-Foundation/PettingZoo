"""Load a local Hugging Face chat model for the LangChain tutorial.

The model is loaded once per process with ``transformers`` and wrapped in
LangChain's ``HuggingFacePipeline`` and ``ChatHuggingFace``. Generation settings
and ``skip_prompt`` are bound at call time with ``.bind(...)``: the
``HuggingFacePipeline`` constructor accepts ``pipeline_kwargs`` too, but those
values are ignored when the model is invoked, and without ``skip_prompt=True``
every reply comes back with the whole prompt in front of it.
"""

import functools
import os

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import torch
import transformers
from langchain_huggingface import ChatHuggingFace, HuggingFacePipeline

MODEL_ID = os.environ.get("PETTINGZOO_LLM_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")


@functools.cache
def _pipeline():
    """Build the text-generation pipeline once; later calls return the same one."""
    transformers.logging.set_verbosity_error()
    use_cuda = torch.cuda.is_available()
    return transformers.pipeline(
        "text-generation",
        model=MODEL_ID,
        dtype=torch.float16 if use_cuda else torch.float32,
        device=0 if use_cuda else -1,
    )


def load_chat_model(max_new_tokens=8):
    """Return a chat model that replies with at most ``max_new_tokens`` tokens."""
    chat = ChatHuggingFace(llm=HuggingFacePipeline(pipeline=_pipeline()))
    return chat.bind(
        pipeline_kwargs={"max_new_tokens": max_new_tokens, "do_sample": False},
        skip_prompt=True,
    )


# To run the model on Hugging Face's servers instead of locally, set the
# HF_TOKEN environment variable and replace the body of load_chat_model with:
#
#     from langchain_huggingface import HuggingFaceEndpoint
#     llm = HuggingFaceEndpoint(repo_id=MODEL_ID, max_new_tokens=max_new_tokens)
#     return ChatHuggingFace(llm=llm)
