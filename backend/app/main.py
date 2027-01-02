from fastapi import FastAPI

app = FastAPI(title="Observatório Ambiental API")


@app.get("/saude")
def saude():
    return {"status": "ok"}