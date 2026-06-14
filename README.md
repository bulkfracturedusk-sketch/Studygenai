# StudyGenieAI

StudyGenieAI is a Flask-based study assistant web app.
It supports PDF notes upload, audio transcription, image analysis, quiz generation, flashcards, and more.

## Deployment

### GitHub
1. Initialize git if needed:
   ```powershell
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin <YOUR_GITHUB_REPO_URL>
   git push -u origin main
   ```
2. Keep secrets out of source control:
   - Use `.env.example` as a template.
   - Do not commit `.env`.
   - Add `GEMINI_API_KEY` and `HF_TOKEN` in Render or GitHub Secrets.

### Render
1. Connect your GitHub repository to Render.
2. Use the existing `render.yaml` config.
3. Ensure the service is configured as:
   - Runtime: `python`
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
4. Add the following environment variables in Render:
   - `GEMINI_API_KEY`
   - `HF_TOKEN`
   - `SECRET_KEY` (Render can generate this automatically if not provided locally)

## Files
- `app.py` — Flask application entrypoint
- `render.yaml` — Render service configuration
- `requirements.txt` — Python dependencies
- `.env.example` — sample local environment variables

## Notes
- `streamlit_app.py` is a separate Streamlit interface and is not used by the current Render `gunicorn app:app` configuration.
- Make sure the `uploads/` and `upload/` directories are excluded in `.gitignore`.
