import json
import mimetypes
import os
import urllib.request
import uuid

HOST = "https://tencent-hunyuan3d-2-1.hf.space"
IMG_PATH = r"Site de escalada\public\images\apex-1.jpg"
OUT_GLB = r"Site de escalada\assets_src\hunyuan21_apex.glb"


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

    # Try both /upload and /gradio_api/upload
    for ep in ("/upload", "/gradio_api/upload"):
        try:
            req = urllib.request.Request(
                f"{HOST}{ep}",
                data=body,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                print(f"UPLOADED ({ep}):", res)
                return res[0]
        except Exception as e:
            print(f"Upload attempt {ep} failed: {e}")
    raise RuntimeError("Could not upload file")


def call_gradio(endpoint: str, payload: list):
    body = json.dumps({"data": payload}).encode("utf-8")
    for prefix in ("/call", "/gradio_api/call"):
        try:
            req = urllib.request.Request(
                f"{HOST}{prefix}/{endpoint}",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                ev = json.loads(resp.read().decode("utf-8"))
            event_id = ev["event_id"]
            print(f"CALLED {prefix}/{endpoint} -> event_id={event_id}", flush=True)

            stream_url = f"{HOST}{prefix}/{endpoint}/{event_id}"
            req2 = urllib.request.Request(stream_url, method="GET")
            last_event = None
            with urllib.request.urlopen(req2, timeout=360) as resp:
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    if line.startswith("event:"):
                        last_event = line.split(":", 1)[1].strip()
                        print(f"  [SSE] {last_event}", flush=True)
                    elif line.startswith("data:"):
                        val = line.split(":", 1)[1].strip()
                        if last_event == "complete":
                            return json.loads(val)
                        elif last_event == "error":
                            raise RuntimeError(f"Gradio error on {endpoint}: {val}")
            raise RuntimeError("Stream closed without complete")
        except urllib.error.HTTPError as he:
            if he.code == 404:
                continue
            raise
    raise RuntimeError("No valid Gradio call prefix found")


def main():
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    uploaded_path = upload_file(IMG_PATH)
    file_obj = {
        "path": uploaded_path,
        "meta": {"_type": "gradio.FileData"},
    }

    print("RUNNING Hunyuan3D-2.1 /generation_all (full geometry + PBR texture)...", flush=True)
    res = call_gradio("generation_all", [
        file_obj,  # image
        None,      # mv_image_front
        None,      # mv_image_back
        None,      # mv_image_left
        None,      # mv_image_right
        30,        # steps
        5.5,       # guidance_scale
        42,        # seed
        384,       # octree_resolution (high detail!)
        True,      # check_box_rembg
        8000,      # num_chunks
        False,     # randomize_seed
    ])
    print("H3D RESULT:", json.dumps(res, indent=2)[:2000], flush=True)

    # Pick the textured GLB (usually the second file_out or any .glb with texture)
    glb_urls = []
    for item in res:
        if isinstance(item, dict):
            u = item.get("url")
            p = item.get("path")
            if u and u.lower().endswith(".glb"):
                glb_urls.append(u)
            elif p and p.lower().endswith(".glb"):
                glb_urls.append(f"{HOST}/file={p}")
    assert glb_urls, f"No GLB found in response: {res}"
    # Textured mesh is typically the last GLB in generation_all output
    best_url = glb_urls[-1]
    print("DOWNLOADING TEXTURED GLB:", best_url, flush=True)
    urllib.request.urlretrieve(best_url, OUT_GLB)
    print(f"SAVED {OUT_GLB} ({os.path.getsize(OUT_GLB)} bytes)", flush=True)


if __name__ == "__main__":
    main()
