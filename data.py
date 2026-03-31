from faker import Faker
from pydantic import BaseModel
from typing import List, Optional
import random

fake = Faker()
random.seed(42)

# Data Models
class Patient(BaseModel):
    patient_id: str
    name: str
    age: int
    diagnosis: str
    medications: List[str]
    allergies: List[str]
    prior_treatments: List[str]

class ClinicalTrial(BaseModel):
    trial_id: str
    name: str
    target_diagnosis: str
    min_age: int
    max_age: int
    excluded_medications: List[str]
    excluded_allergies: List[str]
    required_prior_treatments: List[str]
    difficulty: str

# Lists to pick from
DIAGNOSES = [
    "Type 2 Diabetes", "Hypertension", "Breast Cancer",
    "Lung Cancer", "Alzheimer's Disease", "Rheumatoid Arthritis",
    "Asthma", "Depression"
]

MEDICATIONS = [
    "Metformin", "Insulin", "Aspirin",
    "Lisinopril", "Warfarin", "Ibuprofen",
    "Prednisone", "Chemotherapy", "Methotrexate"
]

ALLERGIES = [
    "Penicillin", "Sulfa", "Aspirin",
    "Latex", "Iodine", "None"
]

TREATMENTS = [
    "Chemotherapy", "Radiation", "Physical Therapy",
    "Surgery", "Immunotherapy", "None"
]

# Generator functions
def generate_patient(patient_id: str) -> Patient:
    return Patient(
        patient_id=patient_id,
        name=fake.name(),
        age=random.randint(18, 80),
        diagnosis=random.choice(DIAGNOSES),
        medications=random.sample(MEDICATIONS, k=random.randint(1, 3)),
        allergies=random.sample(ALLERGIES, k=random.randint(1, 2)),
        prior_treatments=random.sample(TREATMENTS, k=random.randint(1, 2))
    )

def generate_trial(trial_id: str, difficulty: str) -> ClinicalTrial:
    diagnosis = random.choice(DIAGNOSES)
    return ClinicalTrial(
        trial_id=trial_id,
        name=f"Trial-{fake.bothify(text='??-###').upper()}",
        target_diagnosis=diagnosis,
        min_age=random.choice([18, 25, 30]),
        max_age=random.choice([60, 70, 80]),
        excluded_medications=random.sample(MEDICATIONS, k=random.randint(1, 2)),
        excluded_allergies=random.sample(ALLERGIES, k=random.randint(1, 2)),
        required_prior_treatments=random.sample(TREATMENTS, k=1),
        difficulty=difficulty
    )

def generate_dataset():
    patients = [generate_patient(f"P{str(i).zfill(3)}") for i in range(1, 21)]
    easy_trials = [generate_trial(f"T00{i}", "easy") for i in range(1, 4)]
    medium_trials = [generate_trial(f"T00{i}", "medium") for i in range(4, 7)]
    hard_trials = [generate_trial(f"T00{i}", "hard") for i in range(7, 10)]
    trials = easy_trials + medium_trials + hard_trials
    return patients, trials