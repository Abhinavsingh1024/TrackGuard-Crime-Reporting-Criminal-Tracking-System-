import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crcts_proj.settings")
django.setup()

from crimeapp.models import Criminal
import requests as req
import tempfile
from deepface import DeepFace

criminals = Criminal.objects.exclude(image_url__isnull=True).exclude(image_url='')
updated = 0
failed = []

for criminal in criminals:
    print(f"Processing {criminal.first_name} {criminal.last_name}")
    try:
        resp = req.get(criminal.image_url, timeout=15)
        if resp.status_code != 200:
            failed.append({"id": criminal.criminal_id, "error": f"Download failed: {resp.status_code}"})
            continue

        suffix = ".png" if ".png" in criminal.image_url.lower() else ".jpg"
        tmp_path = None
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(resp.content)
            tmp_path = tmp.name

        try:
            representations = DeepFace.represent(
                img_path=tmp_path,
                model_name="ArcFace",
                detector_backend="opencv",
                enforce_detection=False,
            )

            if representations:
                embedding = representations[0].get("embedding")
                if embedding:
                    criminal.face_encoding = embedding
                    criminal.save(update_fields=["face_encoding"])
                    updated += 1
                else:
                    failed.append({"id": criminal.criminal_id, "error": "No embedding extracted"})
            else:
                failed.append({"id": criminal.criminal_id, "error": "No face detected"})
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    except Exception as e:
        failed.append({"id": criminal.criminal_id, "error": str(e)})

print(f"Updated: {updated}, Failed: {len(failed)}")
print("Failed list:", failed)
