from __future__ import annotations
from app.security.dictionary_checker import DictionaryChecker
from app.security.leak_checker import LeakChecker
from app.security.pattern_checker import PatternChecker
from app.security.password_policy import PasswordPolicy
from app.services.entropy_service import EntropyService
from app.services.recommendation_service import RecommendationService
from app.services.report_service import ReportService
from app.services.scoring_service import ScoringService
from app.utils.helpers import mask_password
from app.utils.logger import get_logger

logger = get_logger()
class AnalysisService:
    def __init__(self) -> None:
        self._policy = PasswordPolicy()
        self._pattern_checker = PatternChecker()
        self._dictionary_checker = DictionaryChecker()
        self._leak_checker = LeakChecker()
        self._entropy_service = EntropyService()
        self._scoring_service = ScoringService()
        self._recommendation_service = RecommendationService()
        self._report_service = ReportService()

    def analyze(self, password: str, persist_report: bool = False) -> dict:
        if not isinstance(password, str):
            raise TypeError("password must be a string")

        logger.info("Analyzing password: %s", mask_password(password))

        policy_result = self._policy.evaluate(password)
        pattern_result = self._pattern_checker.check(password)
        dictionary_result = self._dictionary_checker.check(password)
        leak_result = self._leak_checker.check(password)
        entropy_result = self._entropy_service.calculate(password)

        score_result = self._scoring_service.score(
            policy=policy_result,
            pattern=pattern_result,
            dictionary=dictionary_result,
            leak=leak_result,
            entropy=entropy_result,
        )

        recommendations = self._recommendation_service.build(
            policy=policy_result,
            pattern=pattern_result,
            dictionary=dictionary_result,
            leak=leak_result,
        )

        report = self._report_service.build(
            password=password,
            policy=policy_result,
            pattern=pattern_result,
            dictionary=dictionary_result,
            leak=leak_result,
            entropy=entropy_result,
            score=score_result,
            recommendations=recommendations,
        )

        if persist_report:
            self._report_service.save(report)

        logger.info(
            "Analysis complete: strength=%s score=%s",
            score_result.strength,
            score_result.score,
        )

        return report
