import re
import json
import logging
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.exceptions import TranscriptsDisabled, NoTranscriptFound

logger = logging.getLogger(__name__)

class YouTubeReader:
    def extract_video_id(self, url):
        """
        Extracts the 11-character YouTube video ID reliably from various URL formats.
        Supports standard watch URLs, youtu.be short links, and embed URLs.
        """
        # Robust regex for identifying the 11-character ID
        pattern = r'(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?)\/|\S*?[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
        match = re.search(pattern, url)
        
        if match:
            return match.group(1)
        else:
            raise ValueError(f"Could not extract a valid 11-character YouTube video ID from URL: {url}")

    def fetch_raw_transcript(self, video_id):
        """
        Fetches the transcript for the given video ID using youtube-transcript-api.
        Falls back through English ('en'), Romanian ('ro'), and Spanish ('es').
        """
        try:
            transcript_data = YouTubeTranscriptApi.get_transcript(video_id, languages=['en', 'ro', 'es'])
            return transcript_data
        except TranscriptsDisabled:
            return "ERROR: The creator has explicitly disabled transcripts/subtitles for this video."
        except NoTranscriptFound:
            return "ERROR: No valid transcript found. The video might not have English, Romanian, or Spanish subtitles available."
        except Exception as e:
            return f"ERROR: An unexpected network or API error occurred: {str(e)}"

    def get_clean_transcript(self, url):
        """
        Extracts the video ID, fetches the raw transcript, formats it into a single clean string,
        and applies a strict 20,000 character limit to protect the LLM's context window.
        """
        try:
            # 1. Extract Video ID
            video_id = self.extract_video_id(url)
            
            # 2. Fetch Raw Transcript Data
            raw_data = self.fetch_raw_transcript(video_id)
            
            # 3. Check for explicitly trapped errors
            if isinstance(raw_data, str) and raw_data.startswith("ERROR:"):
                return raw_data
                
            # 4. Concatenate the text values
            clean_text_parts = [segment['text'] for segment in raw_data if 'text' in segment]
            final_string = " ".join(clean_text_parts)
            
            # 5. Memory Guardrail: Context window overflow protection
            if len(final_string) > 20000:
                final_string = final_string[:20000] + '\n\n[WARNING: TRANSCRIPT TRUNCATED DUE TO LENGTH LIMITS]'
                
            return final_string
            
        except ValueError as e:
            # Catch regex ID extraction failures
            return f"ERROR: {str(e)}"
        except Exception as e:
            return f"ERROR: Failed to process transcript: {str(e)}"
