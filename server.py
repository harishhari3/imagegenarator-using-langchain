import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# LangChain for prompt refinement
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

# OpenAI Images API (DALL·E / gpt-image-1)
from openai import OpenAI


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    # Allow server start without key, but error on usage
    pass

app = FastAPI(title="AI Image Generator", version="1.0.0")

# CORS (adjust as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateImageRequest(BaseModel):
    prompt: str = Field(..., description="User prompt describing the image")
    size: str = Field("1024x1024", description="Image size: 256x256, 512x512, 1024x1024")
    quality: str = Field("standard", description="Image quality: standard or hd")
    refine_prompt: bool = Field(True, description="Whether to refine the prompt via LangChain")


class GenerateImageResponse(BaseModel):
    image_b64: str
    used_prompt: str


def build_prompt_refiner() -> PromptTemplate:
    return PromptTemplate.from_template(
        (
            "You are a creative visual prompt engineer.\n"
            "Rewrite the user's idea into a concise, vivid prompt for an image generator.\n"
            "Keep it to 1-2 sentences, focusing on visual details (style, lighting, composition).\n"
            "Avoid unsafe or copyrighted characters; generalize if needed.\n"
            "User idea: {user_prompt}\n"
            "Refined prompt:"
        )
    )


def refine_prompt_with_langchain(user_prompt: str) -> str:
    template = build_prompt_refiner()
    chat = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    chain = template | chat | StrOutputParser()
    refined: str = chain.invoke({"user_prompt": user_prompt}).strip()
    return refined or user_prompt


@app.post("/api/generate-image", response_model=GenerateImageResponse)
def generate_image(payload: GenerateImageRequest) -> GenerateImageResponse:
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=400, detail="OPENAI_API_KEY is not set on the server")

    # 1) Optionally refine prompt via LangChain
    used_prompt = (
        refine_prompt_with_langchain(payload.prompt) if payload.refine_prompt else payload.prompt
    )

    # 2) Generate image via OpenAI Images API
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        result = client.images.generate(
            model="gpt-image-1",
            prompt=used_prompt,
            size=payload.size,
            quality=payload.quality,
            response_format="b64_json",
        )
        image_b64 = result.data[0].b64_json
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {e}")

    return GenerateImageResponse(image_b64=image_b64, used_prompt=used_prompt)


# Serve static frontend from ./public
PUBLIC_DIR = os.path.join(os.path.dirname(__file__), "public")
if os.path.isdir(PUBLIC_DIR):
    app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")
else:
    @app.get("/")
    def root_placeholder():
        return {"message": "Frontend not found. Create a 'public' folder with index.html."}


@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8090, reload=True)


