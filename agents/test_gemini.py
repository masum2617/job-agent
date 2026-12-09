"""Standalone diagnostic script to test direct Gemini Developer API connectivity."""

import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types


def classify_api_error(err: errors.APIError) -> str:
    """Classify Gemini API HTTP status codes into actionable categories."""
    code = getattr(err, 'code', None)
    if code == 400:
        return '400 Bad Request: Invalid request or model configuration.'
    if code in (401, 403):
        return f'{code} Auth/Permission Error: Check GOOGLE_API_KEY and API access.'
    if code == 404:
        return '404 Not Found: Model ID or endpoint not found.'
    if code == 429:
        return '429 Rate Limit/Quota Exceeded: Back off or check quota.'
    if code in (500, 503):
        return f'{code} Server/Availability Error: Transient server-side or high-demand issue.'
    return f'HTTP {code}: Unexpected API error.'


def main() -> int:
    load_dotenv()

    api_key = os.environ.get('GOOGLE_API_KEY')
    if not api_key:
        print('ERROR: GOOGLE_API_KEY is not set in environment or .env.', file=sys.stderr)
        return 1

    model_id = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    print(f'Testing direct Gemini Developer API with model: {model_id}')

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(
                attempts=3,
                initial_delay=1.0,
                max_delay=10.0,
                exp_base=2.0,
                jitter=1.0,
                http_status_codes=[500, 503],
            )
        ),
    )

    try:
        response = client.models.generate_content(
            model=model_id,
            contents='Say hello in one sentence.',
        )
        print('SUCCESS:', response.text.strip())
        return 0
    except errors.APIError as err:
        print('API ERROR:', classify_api_error(err), file=sys.stderr)
        return 2
    except Exception as err:
        print(f'UNEXPECTED ERROR: {type(err).__name__}: {err}', file=sys.stderr)
        return 3


if __name__ == '__main__':
    raise SystemExit(main())
