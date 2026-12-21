# Job 0000: exit code check

This job exists to test the runner, not to do work. It is started with a model name that does not exist, so Codex is expected to fail before reading this text. The runner must then record the job as `failed`.

If you are reading this, the model name was accepted after all. In that case reply with the single word `ok` and do nothing else.
