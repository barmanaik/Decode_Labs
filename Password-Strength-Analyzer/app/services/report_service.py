from __future__ import annotations
import json
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from app.security.dictionary_checker import DictionaryResult
from app.security.leak_checker import LeakResult
from app.security.pattern_checker import PatternResult
from app.security.password_policy import PolicyResult
from app.services.entropy_service import EntropyResult
from app.services.scoring_service import ScoreResult
from app.utils.helpers import mask_password
REPORTS_DIR = Path(__file__).resolve().parent.parent.parent / "reports"

class ReportService:
    def build(
        self,
        password: str,
        policy: PolicyResult,
        pattern: PatternResult,
        dictionary: DictionaryResult,
        leak: LeakResult,
        entropy: EntropyResult,
        score: ScoreResult,
        recommendations: list[str],
    ) -> dict:
        return {
            "id": str(uuid.uuid4()),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "password_preview": mask_password(password),
            "strength": score.strength,
            "score": score.score,
            "policy": asdict(policy),
            "pattern": asdict(pattern),
            "dictionary": asdict(dictionary),
            "leak": asdict(leak),
            "entropy": asdict(entropy),
            "recommendations": recommendations,
        }

    def save(self, report: dict) -> Path:
        """Persists the (already-anonymized) report as a JSON file."""
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"{report['id']}.json"
        path = REPORTS_DIR / filename
        with path.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
        return path
