from pydantic import BaseModel
from typing import List, Tuple, Dict, Any, Optional
from data import Patient, ClinicalTrial, generate_dataset

# ─── Action & Observation Models ───────────────────────────

class Action(BaseModel):
    patient_id: str
    trial_id: str

class Observation(BaseModel):
    patient: Patient
    trials: List[ClinicalTrial]
    current_step: int
    max_steps: int
    task_difficulty: str

class StepResult(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, Any]

# ─── The Environment ────────────────────────────────────────

class ClinicalTrialMatchEnv:
    def __init__(self, difficulty: str = "easy"):
        self.difficulty = difficulty
        self.current_step = 0
        self.max_steps = 10
        self.patients, self.trials = generate_dataset()
        self.current_patient = None
        self.available_trials = []
        self.done = False

    def reset(self) -> Observation:
        """Reset environment to initial state"""
        self.current_step = 0
        self.done = False

        # Filter trials by difficulty
        self.available_trials = [
            t for t in self.trials
            if t.difficulty == self.difficulty
        ]

        # Pick a random patient
        import random
        self.current_patient = random.choice(self.patients)

        return Observation(
            patient=self.current_patient,
            trials=self.available_trials,
            current_step=self.current_step,
            max_steps=self.max_steps,
            task_difficulty=self.difficulty
        )

    def step(self, action: Action) -> StepResult:
        """Take a step — agent picks a trial for the patient"""
        if self.done:
            raise ValueError("Episode is done. Call reset() first.")

        self.current_step += 1

        # Find the chosen trial
        chosen_trial = next(
            (t for t in self.available_trials if t.trial_id == action.trial_id),
            None
        )

        # Grade the match
        reward, info = self._compute_reward(
            self.current_patient, chosen_trial
        )

        # Check if episode is done
        self.done = (
            self.current_step >= self.max_steps or
            info.get("perfect_match", False)
        )

        # Pick next patient if not done
        if not self.done:
            import random
            self.current_patient = random.choice(self.patients)

        observation = Observation(
            patient=self.current_patient,
            trials=self.available_trials,
            current_step=self.current_step,
            max_steps=self.max_steps,
            task_difficulty=self.difficulty
        )

        return StepResult(
            observation=observation,
            reward=reward,
            done=self.done,
            info=info
        )

    def state(self) -> Dict[str, Any]:
        """Return current state of environment"""
        return {
            "current_patient": self.current_patient.dict()
            if self.current_patient else None,
            "available_trials": [t.dict() for t in self.available_trials],
            "current_step": self.current_step,
            "max_steps": self.max_steps,
            "difficulty": self.difficulty,
            "done": self.done
        }

    def _compute_reward(
        self,
        patient: Patient,
        trial: Optional[ClinicalTrial]
    ) -> Tuple[float, Dict]:
        """Calculate reward based on how good the match is"""

        # No valid trial chosen
        if trial is None:
            return 0.0, {
                "reason": "Invalid trial selected",
                "perfect_match": False
            }

        reward = 0.0
        info = {}

        # ✅ Diagnosis matches (+0.4)
        if patient.diagnosis == trial.target_diagnosis:
            reward += 0.4
            info["diagnosis_match"] = True
        else:
            info["diagnosis_match"] = False

        # ✅ Age is within range (+0.2)
        if trial.min_age <= patient.age <= trial.max_age:
            reward += 0.2
            info["age_match"] = True
        else:
            info["age_match"] = False

        # ✅ No excluded medications (+0.2)
        med_conflict = any(
            m in trial.excluded_medications
            for m in patient.medications
        )
        if not med_conflict:
            reward += 0.2
            info["medication_safe"] = True
        else:
            reward -= 0.1
            info["medication_safe"] = False

        # ✅ No excluded allergies (+0.2)
        allergy_conflict = any(
            a in trial.excluded_allergies
            for a in patient.allergies
        )
        if not allergy_conflict:
            reward += 0.2
            info["allergy_safe"] = True
        else:
            reward -= 0.1
            info["allergy_safe"] = False

        # Perfect match bonus
        info["perfect_match"] = (reward >= 1.0)
        info["final_reward"] = round(reward, 2)

        return round(reward, 2), info