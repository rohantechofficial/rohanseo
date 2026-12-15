from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, Float
from sqlalchemy.orm import relationship
from .core.db import Base
def now(): return datetime.now(timezone.utc)
class User(Base):
    __tablename__="users"
    id=Column(Integer, primary_key=True); email=Column(String(255), unique=True, nullable=False, index=True)
    name=Column(String(255), nullable=False); password_hash=Column(String(255), nullable=False)
    role=Column(String(20), default="user"); is_active=Column(Boolean, default=True)
    plan=Column(String(20), default="free"); daily_limit=Column(Integer, default=10)
    reset_token=Column(String(255), nullable=True); reset_expires=Column(DateTime, nullable=True)
    created_at=Column(DateTime, default=now); updated_at=Column(DateTime, default=now, onupdate=now)
class Website(Base):
    __tablename__="websites"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=True)
    domain=Column(String(255), nullable=False, index=True); created_at=Column(DateTime, default=now)
class Project(Base):
    __tablename__="projects"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=False)
    name=Column(String(255), nullable=False); domain=Column(String(255), nullable=False)
    created_at=Column(DateTime, default=now)
class Backlink(Base):
    __tablename__="backlinks"
    id=Column(Integer, primary_key=True); target_domain=Column(String(255), nullable=False, index=True)
    source_url=Column(Text, nullable=False); destination_url=Column(Text, nullable=False)
    anchor_text=Column(Text, default=""); link_type=Column(String(20), default="dofollow")  # dofollow|nofollow|sponsored|ugc
    status_code=Column(Integer, nullable=True); is_broken=Column(Boolean, default=False)
    source="crawled"  # placeholder replaced below
    first_seen=Column(DateTime, default=now); last_checked=Column(DateTime, default=now)
    # source column defined after class to avoid name clash
class ReferringDomain(Base):
    __tablename__="referring_domains"
    id=Column(Integer, primary_key=True); target_domain=Column(String(255), nullable=False, index=True)
    domain=Column(String(255), nullable=False); link_count=Column(Integer, default=0)
    country=Column(String(10), nullable=True); first_seen=Column(DateTime, default=now); last_checked=Column(DateTime, default=now)
class BacklinkHistory(Base):
    __tablename__="backlink_history"
    id=Column(Integer, primary_key=True); target_domain=Column(String(255), nullable=False, index=True)
    date=Column(DateTime, default=now); total_backlinks=Column(Integer, default=0)
    referring_domains=Column(Integer, default=0); dofollow=Column(Integer, default=0); nofollow=Column(Integer, default=0)
    new_links=Column(Integer, default=0); lost_links=Column(Integer, default=0); broken_links=Column(Integer, default=0)
class CrawlJob(Base):
    __tablename__="crawl_jobs"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=True)
    kind=Column(String(50), nullable=False); target=Column(String(512), nullable=False)
    status=Column(String(20), default="pending"); pages_crawled=Column(Integer, default=0)
    error=Column(Text, nullable=True); created_at=Column(DateTime, default=now); finished_at=Column(DateTime, nullable=True)
class CrawlResult(Base):
    __tablename__="crawl_results"
    id=Column(Integer, primary_key=True); job_id=Column(Integer, ForeignKey("crawl_jobs.id"))
    url=Column(Text, nullable=False); status_code=Column(Integer, nullable=True); title=Column(Text, nullable=True)
    links_found=Column(Integer, default=0); created_at=Column(DateTime, default=now)
class Keyword(Base):
    __tablename__="keywords"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=False)
    keyword=Column(String(255), nullable=False); domain=Column(String(255), nullable=False)
    location=Column(String(100), default="US"); created_at=Column(DateTime, default=now)
class RankingHistory(Base):
    __tablename__="ranking_history"
    id=Column(Integer, primary_key=True); keyword_id=Column(Integer, ForeignKey("keywords.id"), nullable=False)
    position=Column(Integer, nullable=True); provider=Column(String(50), default=""); checked_at=Column(DateTime, default=now)
class Competitor(Base):
    __tablename__="competitors"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=False)
    domain=Column(String(255), nullable=False); competitor_domain=Column(String(255), nullable=False)
    created_at=Column(DateTime, default=now)
class ApiIntegration(Base):
    __tablename__="api_integrations"
    id=Column(Integer, primary_key=True); provider=Column(String(100), unique=True, nullable=False)
    is_configured=Column(Boolean, default=False); last_error=Column(Text, nullable=True)
    last_checked=Column(DateTime, nullable=True); updated_at=Column(DateTime, default=now, onupdate=now)
class UsageRecord(Base):
    __tablename__="usage_records"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=False)
    action=Column(String(100), nullable=False); count=Column(Integer, default=1); date=Column(DateTime, default=now)
class AuditLog(Base):
    __tablename__="audit_logs"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, ForeignKey("users.id"), nullable=True)
    action=Column(String(255), nullable=False); detail=Column(Text, nullable=True); created_at=Column(DateTime, default=now)
# Add source column to Backlink properly (avoids attribute clash above)
from sqlalchemy import Column as _C
Backlink.__table__.append_column(_C("source", String(20), default="crawled"))
