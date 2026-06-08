class GrokAIClient:
    """Interface for future xAI Grok API calls."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def generate_movie_script(
        self,
        media_urls: list[str],
        mood: str,
        title_hint: str | None,
        duration_sec: int,
    ) -> dict:
        raise NotImplementedError("xAI Grok API integration is not implemented yet.")
