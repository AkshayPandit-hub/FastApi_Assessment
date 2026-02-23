Quick Azure App Service deployment

Files added for direct zip-deploy to Azure App Service (Linux):

- `requirements.txt` — Python dependencies
- `Procfile` — instructs the platform to run Uvicorn
- `run.sh` — optional startup script

Deploy steps (zip and deploy via Azure Portal):

1. From your project root compress all files into a ZIP (include `posts.json` if you want sample data preserved):

```powershell
Compress-Archive -Path * -DestinationPath fastapi-app.zip
```

2. In Azure Portal create a Web App (Linux) with runtime `Python|3.11` (or supported Python version).

3. In the Web App "Deployment Center" choose ZIP deploy and upload `fastapi-app.zip`.

4. If the app does not start automatically, set the startup command to:

```
uvicorn main:app --host 0.0.0.0 --port 8000
```

Notes and recommendations:
- `posts.json` is file-based storage and may be lost or inconsistent in scale scenarios — use Azure Blob Storage or a managed DB for production.
- If you need a specific Python version or consistent environment, consider containerizing the app (I can add a Dockerfile).

