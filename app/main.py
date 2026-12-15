from fastapi import FastAPI

app = FastAPI(
    title="SkillConnect API",
    description="API for connecting customers with service providers.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SkillConnect API!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }