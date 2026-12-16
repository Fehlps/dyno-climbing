import json
import mimetypes
import os
import sys
import urllib.request
import urllib.error
import uuid

HOST = "https://microsoft-trellis-2.hf.space"
IMG_PATH = r"Site de escalada\public\images\apex-1.jpg"
OUT_GLB = r"Site de escalada\assets_src\trellis2_apex.glb"


def upload_file(filepath: str) -> str:
    boundary = "----DYNO" + uuid.uuid4().hex
    filename = os.path.basename(filepath)
    ctype = mimetypes.guess_type(filepath)[0] or "image/jpeg"
    with open(filepath, "rb") as f:
        data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="files"; filename="{filename}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode("utf-8") + data + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(
        f"{HOST}/gradio_api/upload",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print("UPLOADED:", res)
        return res[0]


def call_gradio(endpoint: str, payload: list):
    body = json.dumps({"data": payload}).encode("utf-8")
    req = urllib.request.Request(
        f"{HOST}/gradio_api/call/{endpoint}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        ev = json.loads(resp.read().decode("utf-8"))
    event_id = ev["event_id"]
    print(f"CALLED /{endpoint} -> event_id={event_id}")

    stream_url = f"{HOST}/gradio_api/call/{endpoint}/{event_id}"
    req2 = urllib.request.Request(stream_url, method="GET")
    last_event = None
    with urllib.request.urlopen(req2, timeout=300) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            if line.startswith("event:"):
                last_event = line.split(":", 1)[1].strip()
                print(f"  [SSE event] {last_event}", flush=True)
            elif line.startswith("data:"):
                val = line.split(":", 1)[1].strip()
                if last_event == "complete":
                    return json.loads(val)
                elif last_event == "error":
                    raise RuntimeError(f"Gradio error on /{endpoint}: {val}")
    raise RuntimeError(f"Stream ended without complete event on /{endpoint}")


def main():
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    uploaded_path = upload_file(IMG_PATH)
    file_obj = {
        "path": uploaded_path,
        "meta": {"_type": "gradio.FileData"},
    }

    print("STEP 1: /preprocess_image ...")
    pre = call_gradio("preprocess_image", [file_obj])
    print("PREPROCESS RESULT:", pre)
    pre_img = pre[0]

    print("STEP 2: /generate_glb (resolution=1024, decimation_target=300000, texture_size=4096) ...")
    gen = call_gradio("generate_glb", [
        pre_img,   # image
        42,        # seed
        "1024",    # resolution
        7.5,       # ss_guidance_strength
        0.7,       # ss_guidance_rescale
        12,        # ss_sampling_steps
        5.0,       # ss_rescale_t
        7.5,       # shape_slat_guidance_strength
        0.5,       # shape_slat_guidance_rescale
        12,        # shape_slat_sampling_steps
        3.0,       # shape_slat_rescale_t
        1.0,       # tex_slat_guidance_strength
        0.0,       # tex_slat_guidance_rescale
        12,        # tex_slat_sampling_steps
        3.0,       # tex_slat_rescale_t
        300000,    # decimation_target
        2048,      # texture_size
    ])
    print("GENERATE RESULT:", gen)

    # Extract download URL from result
    glb_url = None
    for item in gen:
        if isinstance(item, dict) and item.get("url"):
            glb_url = item["url"]
            break
        if isinstance(item, dict) and item.get("path"):
            glb_url = f"{HOST}/gradio_api/file={item['path']}"
            break
    assert glb_url, f"No GLB URL in response: {gen}"

    print("DOWNLOADING GLB:", glb_url)
    urllib.request.urlretrieve(glb_url, OUT_GLB)
    print(f"SAVED {OUT_GLB} ({os.path.getsize(OUT_GLB)} bytes)")


if __name__ == "__main__":
    main()
