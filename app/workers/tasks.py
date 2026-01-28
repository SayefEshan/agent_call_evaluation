from app.workers.celery_app import celery_app


@celery_app.task(bind=True)
def process_evaluation(self, evaluation_id: str):
    """
    Process a call evaluation.

    Steps:
    1. Load audio file
    2. Transcribe with whisperX (if enabled)
    3. Translate if non-English
    4. Evaluate with LLM
    5. Calculate scores
    6. Save results
    """
    # TODO: Implement in Phase 7
    pass
