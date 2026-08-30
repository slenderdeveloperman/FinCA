# api/main.py
"""
FinCA – FastAPI Backend Entry Point
"""

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.contracts import QueryRequest, QueryResponse, QueryValidationError, route_request

app = FastAPI(
    title="FinCA API",
    description="Multi-Agent Generative AI for CA Task Automation",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Welcome to FinCA API", "version": "0.2.0", "status": "development"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
async def query(payload: dict[str, Any]) -> dict[str, object]:
    """Validate and route a query without executing a specialist agent yet."""

    try:
        request = QueryRequest.from_payload(payload)
    except QueryValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "invalid_request", "message": str(exc)},
        ) from exc
    return route_request(request).to_dict()


# TODO: Add routers
# from api.routes import tax, gst, audit, compliance, advisory
# app.include_router(tax.router, prefix="/tax", tags=["Tax"])
# app.include_router(gst.router, prefix="/gst", tags=["GST"])
# app.include_router(audit.router, prefix="/audit", tags=["Audit"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
