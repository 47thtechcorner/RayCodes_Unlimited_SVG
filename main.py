"""Production pipeline for Baidu Unlimited-SVG (baidu/Unlimited-SVG)."""

import re
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import torch  # pyright: ignore
from PIL import Image, ImageOps  # pyright: ignore
from transformers import AutoModel, AutoTokenizer  # pyright: ignore

MODEL_ID = "baidu/Unlimited-SVG"
PROMPT_CONTRACT = "<image> SVG:"
REPORT_PATH = Path("outputs/generation_benchmark_report.md")


def flatten_alpha(image: Image.Image) -> Image.Image:
    """Composite transparent pixels onto white so alpha channels do not turn black."""
    if image.mode not in ("RGBA", "LA", "PA") and "transparency" not in image.info:
        return image.convert("RGB")
    rgba = image.convert("RGBA")
    white = Image.new("RGB", rgba.size, (255, 255, 255))
    white.paste(rgba, mask=rgba.getchannel("A"))
    return white


def prepare_canvas(image_path: Path, dest_path: Path) -> None:
    """Resize long edge to 2048px and pad onto a neutral gray 2048x2048 canvas."""
    with Image.open(image_path) as image:
        normalized = flatten_alpha(ImageOps.exif_transpose(image))
        padded = ImageOps.pad(
            normalized,
            (2048, 2048),
            method=Image.Resampling.BICUBIC,
            color=(127, 127, 127),
        )
        padded.save(dest_path)


def extract_valid_svg(raw_text: str) -> str:
    """Extract and XML-validate the generated <svg>...</svg> payload."""
    match = re.search(r"<svg\b.*?</svg>", raw_text, re.DOTALL)
    if match is None:
        raise ValueError("Model output did not contain a complete <svg> element.")
    svg_code = match.group()
    ElementTree.fromstring(svg_code)
    return svg_code


def load_runtime():
    """Load Unlimited-SVG tokenizer and model weights."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    model = AutoModel.from_pretrained(
        MODEL_ID,
        trust_remote_code=True,
        use_safetensors=True,
        torch_dtype=dtype,
        device_map="auto" if device == "cuda" else None,
        attn_implementation="eager",
    ).eval()
    return tokenizer, model


def run_svg_task(tokenizer, model, input_path: Path, output_path: Path, temperature: float) -> dict:
    """Execute a single image-to-SVG conversion and record generation metrics."""
    with TemporaryDirectory() as tmp_dir:
        prepared = Path(tmp_dir) / "canvas_2048.png"
        prepare_canvas(input_path, prepared)

        orig_generate = model.generate

        def configured_generate(*args, **kwargs):
            kwargs.update(
                max_new_tokens=16384,
                no_repeat_ngram_size=0,
                do_sample=temperature > 0.0,
                repetition_penalty=1.0,
            )
            if temperature > 0.0:
                kwargs["temperature"] = temperature
            else:
                kwargs.pop("temperature", None)
            return orig_generate(*args, **kwargs)

        model.generate = configured_generate
        start = time.perf_counter()
        with torch.inference_mode():
            raw_output = model.infer(
                tokenizer,
                prompt=PROMPT_CONTRACT,
                image_file=str(prepared),
                output_path=tmp_dir,
                base_size=2048,
                image_size=2048,
                crop_mode=False,
                eval_mode=True,
            )
        elapsed = max(time.perf_counter() - start, 0.01)

    svg_code = extract_valid_svg(raw_output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg_code, encoding="utf-8")

    token_count = len(tokenizer.encode(svg_code))
    footprint_gb = round(sum(p.numel() * p.element_size() for p in model.parameters()) / (1024**3), 2)
    return {
        "deliverable": str(output_path).replace("\\", "/"),
        "tokens": token_count,
        "elapsed": round(elapsed, 2),
        "speed": round(token_count / elapsed, 2),
        "footprint": f"{footprint_gb} GB",
    }


def task_1_ui_component(tokenizer, model) -> dict:
    """Task 1: Convert a UI screenshot into layered editable SVG components."""
    return run_svg_task(
        tokenizer, model, Path("inputs/1_ui_component.png"), Path("outputs/1_ui_component.svg"), temperature=0.0
    )


def task_2_research_chart(tokenizer, model) -> dict:
    """Task 2: Digitize a raster research chart with preserved text labels."""
    return run_svg_task(
        tokenizer, model, Path("inputs/2_research_chart.png"), Path("outputs/2_research_chart.svg"), temperature=0.0
    )


def task_3_brand_logo(tokenizer, model) -> dict:
    """Task 3: Vectorize a transparent brand logo with occlusion-aware geometry."""
    return run_svg_task(
        tokenizer, model, Path("inputs/3_brand_logo.png"), Path("outputs/3_brand_logo.svg"), temperature=0.1
    )


TASKS = [
    ("UI Screenshot-to-Editable Vector", task_1_ui_component),
    ("Scanned Research Chart Digitizer", task_2_research_chart),
    ("Transparent Brand Logo Vectorizer", task_3_brand_logo),
]


def update_benchmark_report(rows: list[dict]) -> None:
    """Write modality-matched generation benchmarks to outputs/generation_benchmark_report.md."""
    lines = [
        "# Unlimited-SVG Generation Benchmark Report",
        "",
        "| Task | Deliverable | Tokens Generated | Time (sec) | Speed (tok/s) | Model Memory Footprint |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        lines.append(
            f"| {r['task']} | {r['deliverable']} | {r['tokens']:,} | {r['elapsed']:.2f} | {r['speed']:.2f} | {r['footprint']} |"
        )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Run all registered Unlimited-SVG workflows and record performance metrics."""
    print(f"Loading {MODEL_ID}...")
    try:
        tokenizer, model = load_runtime()
    except Exception as exc:
        print(f"Runtime not ready ({exc}). Follow README.md setup steps to download weights.")
        return

    results = []
    for label, task_fn in TASKS:
        print(f"Running: {label}...")
        metrics = task_fn(tokenizer, model)
        metrics["task"] = label
        results.append(metrics)
        print(f"  -> Saved {metrics['deliverable']} ({metrics['tokens']} tokens in {metrics['elapsed']}s)")

    update_benchmark_report(results)
    print(f"Benchmark report updated: {REPORT_PATH}")


if __name__ == "__main__":
    main()

