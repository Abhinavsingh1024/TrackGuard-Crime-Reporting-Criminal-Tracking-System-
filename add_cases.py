import os
import django
import random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crcts_proj.settings')
django.setup()

from crimeapp.models import Criminal, FIR, Court, CaseRecord, CaseCriminal
from django.utils import timezone

def add_cases_to_criminal(criminal, num_cases=12):
    firs = list(FIR.objects.all()[:50])
    courts = list(Court.objects.all()[:10])
    
    if not firs or not courts:
        print("Not enough FIRs or Courts to create cases.")
        return

    # Get max case_id
    last_case = CaseRecord.objects.order_by('-case_id').first()
    max_case_id = last_case.case_id if last_case else 0
    
    # Get max case_criminal_id
    last_cc = CaseCriminal.objects.order_by('-case_criminal_id').first()
    max_cc_id = last_cc.case_criminal_id if last_cc else 0

    added = 0
    for i in range(num_cases):
        max_case_id += 1
        max_cc_id += 1
        
        fir = random.choice(firs)
        court = random.choice(courts)
        
        cr = CaseRecord.objects.create(
            case_id=max_case_id,
            fir=fir,
            court=court,
            start_date=timezone.now().date() - timedelta(days=random.randint(1, 1000)),
            status=random.choice(["Under Investigation", "Closed", "On Trial"]),
            verdict=random.choice(["Pending", "Guilty", "Not Guilty"])
        )
        
        CaseCriminal.objects.create(
            case_criminal_id=max_cc_id,
            case=cr,
            criminal=criminal,
            role_in_case=random.choice(["Prime Suspect", "Accomplice", "Mastermind", "Witness"])
        )
        added += 1
    
    print(f"Successfully added {added} cases to {criminal.first_name} {criminal.last_name} (ID: {criminal.criminal_id})")

def main():
    # 1. Restore Akshit Pant
    akshit, created = Criminal.objects.get_or_create(
        criminal_id=1,
        defaults={
            'first_name': 'Akshit',
            'last_name': 'Pant',
            'dob': '2000-01-01',
            'gender': 'Male',
            'address': 'Unknown',
            'aadhaar_number': '123456789012'
        }
    )
    if created:
        print("Restored Akshit Pant (ID: 1)")
    else:
        print("Akshit Pant (ID: 1) already exists.")

    # 2. Add 12 cases to Akshit Pant
    print("Adding cases to Akshit Pant...")
    add_cases_to_criminal(akshit, 12)

    # 3. Add 12 cases to Abhinav Singh (ID: 2)
    abhinav = Criminal.objects.filter(criminal_id=2).first()
    if abhinav:
        print("Adding cases to Abhinav Singh...")
        add_cases_to_criminal(abhinav, 12)
    else:
        print("Abhinav Singh (ID: 2) not found!")

if __name__ == '__main__':
    main()
