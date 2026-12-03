"""Pydantic schemas for API request/response models"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


# Article schemas
class ArticleBase(BaseModel):
    source: str
    title: str
    url: str
    timestamp: datetime
    summary: str | None = None


class FactCheckFlag(BaseModel):
    """Represents a specific claim that failed fact-checking"""

    claim: str
    verdict: str  # 'false', 'disputed', 'misleading'
    evidence_source: str
    evidence_url: str | None = None
    explanation: str
    confidence: float
    claim_context: str | None = None  # Surrounding sentences for transparency
    claim_location: str | None = None  # "headline", "lead", "body"


class FlaggedArticle(BaseModel):
    """Article that failed fact-checking"""

    id: int
    source: str
    title: str
    url: str
    timestamp: datetime
    fact_check_status: str
    fact_check_flags: list[FactCheckFlag]

    class Config:
        from_attributes = True


class SourceErrorStats(BaseModel):
    """Error statistics for a news source"""

    domain: str
    flagged_count: int
    false_count: int
    disputed_count: int
    total_articles: int
    error_rate: float


class InternationalSource(BaseModel):
    """International news source"""

    domain: str
    country: str
    region: str
    political_bias: dict[str, float]
    article_count: int


class InternationalCoverage(BaseModel):
    """International coverage analysis"""

    has_international: bool
    source_count: int
    sources: list[InternationalSource]
    regional_breakdown: dict[str, int]
    political_distribution: dict[str, float]
    differs_from_us: bool
    coverage_gap_score: float


class FlaggedArticlesResponse(BaseModel):
    """Response for flagged articles endpoint"""

    total: int
    limit: int
    offset: int
    articles: list[FlaggedArticle]
    source_stats: list[SourceErrorStats]
    summary: dict[str, int]


class ArticleDetail(ArticleBase):
    id: int
    language: str | None = None
    text_snippet: str | None = None
    entities: list[str] | None = None
    fact_check_status: str | None = None
    fact_check_flags: list[FactCheckFlag] | None = None

    class Config:
        from_attributes = True


# Event schemas
class EventSource(BaseModel):
    domain: str
    title: str
    url: str | None = None
    political_bias: dict[str, float] | None = None  # {"left": 0.3, "center": 0.6, "right": 0.1}


class ScoringBreakdown(BaseModel):
    source_diversity: dict[str, Any]
    geo_diversity: dict[str, Any]
    primary_evidence: dict[str, Any]
    official_match: dict[str, Any]


class ConflictDetail(BaseModel):
    has_conflict: bool
    severity: str
    coherence_score: float
    embedding_similarity: float | None = None
    entity_overlap: float | None = None
    title_consistency: float | None = None


class ArticleExcerpt(BaseModel):
    """Represents a key excerpt from an article showing perspective differences"""

    source: str
    title: str
    url: str
    excerpt: str
    relevance_score: float


class NarrativePerspective(BaseModel):
    """Represents a narrative perspective within a conflicting event"""

    sources: list[str]
    article_count: int
    representative_title: str
    key_entities: list[str]
    sentiment: str
    focus_keywords: list[str]
    political_leaning: str | None = None
    representative_excerpts: list[ArticleExcerpt] | None = None


class ConflictClassification(BaseModel):
    """Classification of conflict type"""

    conflict_type: str  # "numerical", "attribution", "framing", "facts", "interpretation"
    is_factual_dispute: bool
    is_framing_difference: bool
    confidence: float


class ConflictExplanation(BaseModel):
    """Explains why sources present different narratives"""

    perspectives: list[NarrativePerspective]
    key_difference: str
    difference_type: str
    classification: ConflictClassification | None = None
    keyword_overlap: float | None = None  # 0-1, higher = more similar perspectives


class BiasCompass(BaseModel):
    """Source bias distribution across four dimensions"""

    geographic: dict[str, float]
    political: dict[str, float]
    tone: dict[str, float]
    detail: dict[str, float]


class InternationalSourceResponse(BaseModel):
    """Represents an international news source"""

    domain: str
    country: str
    region: str
    article_count: int
    political_bias: dict[str, float] | None = None  # {"left": 0.3, "center": 0.6, "right": 0.1}


class InternationalCoverageResponse(BaseModel):
    """Coverage metrics for international sources of an event"""

    has_international: bool
    source_count: int = 0
    sources: list[InternationalSourceResponse] = []
    regional_breakdown: dict[str, int] = {}  # {"Europe": 5, "Asia": 3}
    political_distribution: dict[str, float] = {}  # {"left": 0.3, "center": 0.5, "right": 0.2}
    coverage_gap_score: float = 0.0  # 0-1, higher = more difference between US and international
    differs_from_us: bool = False


class EventBase(BaseModel):
    id: int
    summary: str
    articles_count: int
    unique_sources: int
    truth_score: float
    confidence_tier: str
    has_conflict: bool = False
    conflict_severity: str | None = None
    conflict_explanation: ConflictExplanation | None = None
    bias_compass: BiasCompass | None = None
    category: str | None = None
    category_confidence: float | None = None
    importance_score: float | None = None  # Multi-factor importance score (0-100)
    international_coverage: InternationalCoverageResponse | None = None
    first_seen: datetime
    last_seen: datetime


class EventList(EventBase):
    """Event summary for list views"""

    sources: list[EventSource] | None = None

    class Config:
        from_attributes = True


class EventDetail(EventBase):
    """Detailed event with all articles and scoring breakdown"""

    geo_diversity: float | None
    evidence_flag: bool
    official_match: bool
    languages: list[str] | None = None
    articles: list[ArticleDetail] = []
    scoring_breakdown: ScoringBreakdown | None = None

    class Config:
        from_attributes = True


# Response schemas
class EventsResponse(BaseModel):
    total: int
    limit: int
    offset: int
    results: list[EventList]


# Statistics schemas
class CoverageTier(BaseModel):
    confirmed: int
    developing: int
    unverified: int


class TopSource(BaseModel):
    domain: str
    article_count: int


class StatsResponse(BaseModel):
    total_events: int
    total_articles: int
    confirmed_events: int
    developing_events: int
    conflict_events: int
    avg_confidence_score: float
    last_ingestion: datetime | None
    sources_count: int
    coverage_by_tier: CoverageTier
    top_sources: list[TopSource]


# Health schema
class HealthResponse(BaseModel):
    status: str
    database: str
    worker_last_run: datetime | None
    total_events: int
    total_articles: int


# Polarizing sources schemas
class PolarizingExcerpt(BaseModel):
    """Excerpt from a polarizing news source"""

    title: str
    url: str
    summary: str
    timestamp: datetime
    polarization_score: float  # 0-100 score for this specific excerpt
    highlighted_keywords: list[str]  # Polarizing words found
    topic_tags: list[str]  # "Trump", "Congress", etc.


class PolarizingSource(BaseModel):
    """News source with polarization metrics"""

    domain: str
    polarization_score: float
    political_bias: dict[str, float]
    tone_bias: dict[str, float]
    article_count: int
    sample_excerpts: list[PolarizingExcerpt]


class PolarizingSourcesResponse(BaseModel):
    """Response for polarizing sources endpoint"""

    total_sources: int
    sources: list[PolarizingSource]
    methodology: str


# Error schema
class ErrorResponse(BaseModel):
    detail: str
