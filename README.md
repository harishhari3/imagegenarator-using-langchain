## AI Image Generator (LangChain + DALL·E)

FastAPI backend that refines prompts with LangChain and generates images using OpenAI's Images API (gpt-image-1). A minimal HTML/CSS/JS frontend is served from the same app.

### Prerequisites
- Python 3.10+
- An OpenAI API key

### Setup
1. Create and populate `.env`:
   ```bash
   copy env.sample .env  # Windows PowerShell users can also use: cp env.sample .env
   ```
   Edit `.env` and set `OPENAI_API_KEY`.

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Run the server:
   ```bash
   uvicorn server:app --host 0.0.0.0 --port 8090 --reload
   ```

4. Open your browser at `http://localhost:8090`.

### How it works
- Frontend posts your prompt to `/api/generate-image`.
- Backend optionally refines the prompt via LangChain (`gpt-4o-mini`).
- Refined text is sent to OpenAI Images (`gpt-image-1`) and returns a base64 image.

### Configuration
- Default size is `1024x1024`. You can choose `256x256`, `512x512`, or `1024x1024` from the UI.
- Set `refine_prompt` to disable LangChain refinement if desired.

### Notes
- Keep your `OPENAI_API_KEY` private; never commit `.env`.
- If you see CORS issues, the server already allows `*` by default; adjust in `server.py` for stricter policies.


