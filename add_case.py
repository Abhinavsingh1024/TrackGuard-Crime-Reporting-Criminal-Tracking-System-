import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crcts_proj.settings')
django.setup()

from crimeapp.models import Criminal, FIR, Court, CaseRecord, CaseCriminal
from django.utils import timezone
import random

c = Criminal.objects.filter(criminal_id=2).first()
if not c:
    print("Abhinav Singh not found")
    exit()

fir = FIR.objects.first()
court = Court.objects.first()

if not fir or not court:
    print("Need FIR and Court to create case")
    exit()

# Get max ids
max_case_id = CaseRecord.objects.order_by('-case_id').first().case_id + 1 if CaseRecord.objects.exists() else 1
max_case_criminal_id = CaseCriminal.objects.order_by('-case_criminal_id').first().case_criminal_id + 1 if CaseCriminal.objects.exists() else 1

cr = CaseRecord.objects.create(
    case_id=max_case_id,
    fir=fir,
    court=court,
    start_date=timezone.now().date(),
    status="Under Investigation",
    verdict="Pending"
)

cc = CaseCriminal.objects.create(
    case_criminal_id=max_case_criminal_id,
    case=cr,
    criminal=c,
    role_in_case="Prime Suspect"
)

print(f"Added case {cr.case_id} for {c.first_name} {c.last_name}")
