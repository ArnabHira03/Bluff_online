import os


def main() -> None:
    import uvicorn

    uvicorn.run(
        "bluff.server:create_app",
        factory=True,
        host=os.environ.get("BLUFF_HOST", "127.0.0.1"),
        port=int(os.environ.get("BLUFF_PORT", "8000")),
    )
