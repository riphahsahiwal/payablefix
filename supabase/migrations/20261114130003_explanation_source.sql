-- Corrective migration 20261114130003: add explanation_source to exceptions.
-- API.md §5 shows `explanation_source` ("llm" | "template") on exception
-- detail, but v1 never created the column, so the API could not return it.
-- v1 stays frozen; this migration only adds the column.
-- Backfill: every explanation produced so far ran with LLM_PROVIDER=none,
-- i.e. the graph's template drafting path, so 'template' is correct.
ALTER TABLE public.exceptions
  ADD COLUMN IF NOT EXISTS explanation_source TEXT NOT NULL DEFAULT 'template'
    CHECK (explanation_source IN ('llm', 'template'));

COMMENT ON COLUMN public.exceptions.explanation_source IS
  'Where the agent_explanation text came from: llm (LangGraph draft node) or template (LLM_PROVIDER=none).';
