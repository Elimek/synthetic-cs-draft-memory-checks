"""Deterministic stand-in for the 'Executor' model. No network, no real model.
Given the request text, returns scripted replies in order; records every prompt it saw,
so we can check whether repair feedback reached the retry."""
from mellea.backends.dummy import DummyBackend
from mellea.core import ModelOutputThunk
from mellea.core.base import GenerateLog

class ScriptedBackend(DummyBackend):
    def __init__(self, replies):
        super().__init__(list(replies))
        self.prompts = []

    async def _generate_from_context(self, action, ctx, **kw):
        try:
            self.prompts.append(str(action.format_for_llm()))
        except Exception:
            self.prompts.append(repr(action))
        mot, ctx2 = await super()._generate_from_context(action, ctx, **kw)
        # DummyBackend leaves _generate_log unset; sampling asserts it exists.
        mot._generate_log = GenerateLog(prompt=self.prompts[-1], backend="scripted-offline", result=mot)
        return mot, ctx2
