"""
Matching service for calculating CV-JD similarity.
"""
from typing import List, Set, Tuple
from loguru import logger

from backend.schemas.responses import Skill, MatchResult, ExtractedInfo, MatchDetail
from backend.utils.text_processing import normalize_skill_text
from backend.config import settings


class MatchingService:
    """Service for matching CV skills with JD requirements."""

    def __init__(self):
        """Initialize matching service."""
        self.similarity_threshold = settings.SIMILARITY_THRESHOLD
        logger.info("MatchingService initialized")

    def calculate_match(
        self,
        cv_info: ExtractedInfo,
        jd_info: ExtractedInfo,
        cv_filename: str = None,
        jd_filename: str = None
    ) -> MatchResult:
        """
        Calculate match between CV and JD.

        Args:
            cv_info: Extracted info from CV
            jd_info: Extracted info from JD
            cv_filename: CV filename
            jd_filename: JD filename

        Returns:
            MatchResult with detailed matching information
        """
        logger.info("Calculating CV-JD match...")

        cv_skills = cv_info.skills
        jd_skills = jd_info.skills

        # Normalize skills
        cv_skill_set = self._normalize_skills(cv_skills)
        jd_skill_set = self._normalize_skills(jd_skills)

        # Find matches
        matched, missing, extra = self._find_matches(cv_skill_set, jd_skill_set)

        # Calculate score
        match_score = self._calculate_score(matched, missing, len(jd_skill_set))

        # Create detailed match info
        match_details = self._create_match_details(cv_skill_set, jd_skill_set, matched)

        # Generate recommendations
        recommendations = self._generate_recommendations(missing, extra, match_score)

        # Map back to Skill objects
        matched_skills = self._map_to_skills(matched, cv_skills, jd_skills)
        missing_skills = self._map_to_skills(missing, cv_skills, jd_skills)
        extra_skills = self._map_to_skills(extra, cv_skills, jd_skills)

        logger.info(f"Match score: {match_score:.1f}%")

        return MatchResult(
            match_score=match_score,
            cv_skills=cv_skills,
            jd_requirements=jd_skills,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            extra_skills=extra_skills,
            match_details=match_details,
            recommendations=recommendations,
            cv_filename=cv_filename,
            jd_filename=jd_filename
        )

    def _normalize_skills(self, skills: List[Skill]) -> Set[str]:
        """Normalize skill names for comparison."""
        return {normalize_skill_text(skill.text) for skill in skills}

    def _find_matches(
        self,
        cv_skills: Set[str],
        jd_skills: Set[str]
    ) -> Tuple[Set[str], Set[str], Set[str]]:
        """
        Find matched, missing, and extra skills.

        Args:
            cv_skills: Skills from CV
            jd_skills: Skills from JD

        Returns:
            Tuple of (matched, missing, extra)
        """
        # Exact matches
        matched = cv_skills.intersection(jd_skills)

        # Missing: JD requires but CV doesn't have
        missing = jd_skills - cv_skills

        # Extra: CV has but JD doesn't require
        extra = cv_skills - jd_skills

        # Try fuzzy matching for missing skills
        fuzzy_matched = set()
        still_missing = set()

        for jd_skill in missing:
            found = False
            for cv_skill in extra:
                if self._is_similar(jd_skill, cv_skill):
                    fuzzy_matched.add(jd_skill)
                    found = True
                    break
            if not found:
                still_missing.add(jd_skill)

        matched.update(fuzzy_matched)
        missing = still_missing

        return matched, missing, extra

    def _is_similar(self, skill1: str, skill2: str, threshold: float = 0.8) -> bool:
        """Check if two skills are similar."""
        # Simple containment check
        if skill1 in skill2 or skill2 in skill1:
            return True

        # Jaccard similarity
        tokens1 = set(skill1.split())
        tokens2 = set(skill2.split())

        if not tokens1 or not tokens2:
            return False

        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)

        similarity = len(intersection) / len(union)

        return similarity >= threshold

    def _calculate_score(
        self,
        matched: Set[str],
        missing: Set[str],
        total_required: int
    ) -> float:
        """
        Calculate match score.

        Args:
            matched: Set of matched skills
            missing: Set of missing skills
            total_required: Total required skills

        Returns:
            Score from 0-100
        """
        if total_required == 0:
            return 100.0

        # Base score: percentage of requirements met
        base_score = (len(matched) / total_required) * 100

        # Penalty for missing critical skills
        penalty = len(missing) * 2

        final_score = max(0, min(100, base_score - penalty))

        return round(final_score, 2)

    def _create_match_details(
        self,
        cv_skills: Set[str],
        jd_skills: Set[str],
        matched: Set[str]
    ) -> List[MatchDetail]:
        """Create detailed match information."""
        all_skills = cv_skills.union(jd_skills)

        details = []
        for skill in sorted(all_skills):
            detail = MatchDetail(
                skill=skill,
                cv_has=skill in cv_skills,
                jd_requires=skill in jd_skills,
                similarity=1.0 if skill in matched else 0.0
            )
            details.append(detail)

        return details

    def _generate_recommendations(
        self,
        missing: Set[str],
        extra: Set[str],
        score: float
    ) -> List[str]:
        """Generate recommendations for improvement."""
        recommendations = []

        if score >= 80:
            recommendations.append("✅ Excellent match! Your skills align well with the job requirements.")
        elif score >= 60:
            recommendations.append("✓ Good match. Consider highlighting relevant skills in your CV.")
        else:
            recommendations.append("⚠ Low match. You may need to acquire more skills or adjust your CV.")

        if missing:
            top_missing = sorted(missing)[:5]
            recommendations.append(
                f"📚 Consider learning: {', '.join(top_missing)}"
            )

        if extra and score < 70:
            recommendations.append(
                "💡 Highlight your additional skills that may be valuable to the employer."
            )

        if len(missing) > len(extra):
            recommendations.append(
                "🎯 Focus on gaining skills specifically required for this role."
            )

        return recommendations

    def _map_to_skills(
        self,
        skill_names: Set[str],
        cv_skills: List[Skill],
        jd_skills: List[Skill]
    ) -> List[Skill]:
        """Map normalized skill names back to Skill objects."""
        result = []
        all_skills = cv_skills + jd_skills

        for skill_name in skill_names:
            # Find matching Skill object
            for skill in all_skills:
                if normalize_skill_text(skill.text) == skill_name:
                    result.append(skill)
                    break

        return result


# Global instance
matching_service = MatchingService()

