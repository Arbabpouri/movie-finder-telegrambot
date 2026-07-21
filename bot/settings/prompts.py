from settings.config import settings


__all__ = ['prompts']


class _Prompts:
    
    def openai_prompt_find_movie(self, text: str) -> str:
        return settings.OPENAI_PROMPT_FIND_MOVIE.format(text=text)
    
    def openai_prompt_movie_info(self, movie_name: str) -> str:
        return settings.OPENAI_PROMPT_MOVIE_INFO.format(movie_name=movie_name)
    
    def gemini_prompt_find_movie_more_12_word(self, text: str) -> str:
        return settings.GEMINI_PROMPT_FIND_MOVIE_MORE_12_WORD.format(text=text)
    
    def gemini_prompt_find_movie_less_12_word(self, text: str) -> str:
        return settings.GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD.format(text=text)
    
    def gemini_prompt_find_movie_less_12_word_round2(self, text: str) -> str:
        return settings.GEMINI_PROMPT_FIND_MOVIE_LESS_12_WORD_ROUND2.format(text=text)
    
    def gemini_prompt_find_movie_with_caption(self, text: str) -> str:
        return settings.GEMINI_PROMPT_FIND_MOVIE_WITH_CAPTION.format(text=text)
    
    def gemini_prompt_movie_info(self, movie_name: str) -> str:
        return settings.GEMINI_PROMPT_MOVIE_INFO.format(movie_name=movie_name)

prompts: _Prompts = _Prompts()
