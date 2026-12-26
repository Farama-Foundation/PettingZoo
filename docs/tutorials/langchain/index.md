---
title: "LangChain"
---

# LangChain Tutorial

This tutorial provides an example of using [LangChain](https://github.com/langchain-ai/langchain) to create LLM agents that can interact with PettingZoo environments:

* [LangChain: Creating LLM Agents](/tutorials/langchain/langchain.md): _Create LLM Agents using LangChain_


## LangChain Overview

[LangChain](https://github.com/langchain-ai/langchain) is a framework for building applications on top of language models. Its core package provides a common chat model interface, message types for conversations, and integrations with many model providers.

This tutorial uses that interface with an open-source model from the Hugging Face Hub running on your own machine, through the `langchain-huggingface` integration. No API key is needed, which also lets the tutorial run in PettingZoo's continuous integration.


```{toctree}
:hidden:
:caption: LangChain

langchain
```
