
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import APP_ENV, HOST, LIVE_UI_DIST, PORT
from app.routers import workouts

app = FastAPI(title="LifeOS Dashboard")

@app.get("/api/health")
def health():
    return {"status": "ok"}

app.include_router(workouts.router)

if APP_ENV != "DEV" and LIVE_UI_DIST.exists():
  # Mount Svelte Frontend Static Build at /
  app.mount("/", StaticFiles(directory=str(LIVE_UI_DIST), html=True), name="ui")


if __name__ == "__main__":
  import uvicorn
  uvicorn.run("app.app:app", host=HOST, port=PORT, reload=(APP_ENV == "dev"))
