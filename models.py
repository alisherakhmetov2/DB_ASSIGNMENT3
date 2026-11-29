from sqlalchemy import Column, Integer, Text, Date, Time, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class AppUser(Base):
    __tablename__ = "app_user"
    user_id = Column(Integer, primary_key=True)
    given_name = Column(Text, nullable=False)
    surname = Column(Text, nullable=False)
    email = Column(Text, nullable=False, unique=True)
    affiliation = Column(Text, nullable=False)
    country = Column(Text, nullable=False)
    phone_number = Column(Text, nullable=False)

class Conference(Base):
    __tablename__ = "conference"
    conference_id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    acronym = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    city = Column(Text, nullable=False)
    country = Column(Text, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    submission_deadline = Column(Date, nullable=False)
    review_deadline = Column(Date, nullable=False)

class Author(Base):
    __tablename__ = "author"
    author_id = Column(Integer, ForeignKey("app_user.user_id"), primary_key=True)
    orcid = Column(Text)

class Reviewer(Base):
    __tablename__ = "reviewer"
    reviewer_id = Column(Integer, ForeignKey("app_user.user_id"), primary_key=True)
    years_experience = Column(Integer, nullable=False)

class ConferenceHost(Base):
    __tablename__ = "conference_host"
    conference_id = Column(Integer, ForeignKey("conference.conference_id", ondelete="CASCADE"), primary_key=True)
    host_name = Column(Text, primary_key=True)

class ConferenceReviewer(Base):
    __tablename__ = "conference_reviewer"
    conference_id = Column(Integer, ForeignKey("conference.conference_id", ondelete="CASCADE"), primary_key=True)
    reviewer_id = Column(Integer, ForeignKey("reviewer.reviewer_id"), primary_key=True)

class AuthorResearchArea(Base):
    __tablename__ = "author_research_area"
    author_id = Column(Integer, ForeignKey("author.author_id", ondelete="CASCADE"), primary_key=True)
    area_label = Column(Text, primary_key=True)

class ReviewerExpertise(Base):
    __tablename__ = "reviewer_expertise"
    reviewer_id = Column(Integer, ForeignKey("reviewer.reviewer_id", ondelete="CASCADE"), primary_key=True)
    area_label = Column(Text, primary_key=True)

class Track(Base):
    __tablename__ = "track"
    track_id = Column(Integer, primary_key=True)
    conference_id = Column(Integer, ForeignKey("conference.conference_id", ondelete="CASCADE"), nullable=False)
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    research_area = Column(Text, nullable=False)
    coordinator_id = Column(Integer, ForeignKey("reviewer.reviewer_id"), nullable=False)

class ConferenceSession(Base):
    __tablename__ = "conference_session"
    session_id = Column(Integer, primary_key=True)
    conference_id = Column(Integer, ForeignKey("conference.conference_id", ondelete="CASCADE"), nullable=False)
    title = Column(Text, nullable=False)
    session_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    room_label = Column(Text, nullable=False)
    chair_id = Column(Integer, ForeignKey("reviewer.reviewer_id"), nullable=False)

class Paper(Base):
    __tablename__ = "paper"
    paper_id = Column(Integer, primary_key=True)
    track_id = Column(Integer, ForeignKey("track.track_id"), nullable=False)
    title = Column(Text, nullable=False)
    abstract = Column(Text, nullable=False)
    submission_date = Column(Date, nullable=False)
    status = Column(Text, nullable=False)
    session_id = Column(Integer, ForeignKey("conference_session.session_id", ondelete="SET NULL"))

class PaperKeyword(Base):
    __tablename__ = "paper_keyword"
    paper_id = Column(Integer, ForeignKey("paper.paper_id", ondelete="CASCADE"), primary_key=True)
    keyword = Column(Text, primary_key=True)

class PaperAuthor(Base):
    __tablename__ = "paper_author"
    paper_id = Column(Integer, ForeignKey("paper.paper_id", ondelete="CASCADE"), primary_key=True)
    author_id = Column(Integer, ForeignKey("author.author_id"), primary_key=True)
    author_position = Column(Integer, nullable=False)
    is_corresponding = Column(Boolean, nullable=False)

class PaperVersion(Base):
    __tablename__ = "paper_version"
    paper_id = Column(Integer, ForeignKey("paper.paper_id", ondelete="CASCADE"), primary_key=True)
    version_no = Column(Integer, primary_key=True)
    file_location = Column(Text, nullable=False)
    uploaded_at = Column(TIMESTAMP, nullable=False)
    change_note = Column(Text)

class Review(Base):
    __tablename__ = "review"
    review_id = Column(Integer, primary_key=True)
    paper_id = Column(Integer, ForeignKey("paper.paper_id", ondelete="CASCADE"), nullable=False)
    reviewer_id = Column(Integer, ForeignKey("reviewer.reviewer_id"), nullable=False)
    overall_score = Column(Integer, nullable=False)
    recommendation = Column(Text, nullable=False)
    comments_for_authors = Column(Text, nullable=False)
    confidential_comments = Column(Text)
    review_submission_date = Column(Date, nullable=False)
