from datetime import datetime
from fastapi import Body, Depends, FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from database import SessionLocal
import models

app = FastAPI(title="CSCI 341 Conference System")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save(db: Session, obj=None):
    try:
        db.commit()
        if obj is not None:
            db.refresh(obj)
        return obj
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e.orig))

def check_self_review(db: Session, paper_id: int, reviewer_id: int):
    if db.query(models.PaperAuthor).filter_by(paper_id=paper_id, author_id=reviewer_id).first():
        raise HTTPException(status_code=400, detail="Cannot review their own paper")

def check_session(db: Session, status: str, track_id: int, session_id):
    if session_id is None:
        return
    if status != "accepted":
        raise HTTPException(status_code=400, detail="Not an accepted paper")
    t = db.query(models.Track).filter_by(track_id=track_id).first()
    s = db.query(models.ConferenceSession).filter_by(session_id=session_id).first()
    if not t or not s or t.conference_id != s.conference_id:
        raise HTTPException(status_code=400, detail="Track and session not in the same conference")

@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    return db.query(models.AppUser).order_by(models.AppUser.user_id).all()

@app.post("/users")
def create_user(data: dict = Body(...), db: Session = Depends(get_db)):
    a_data = data.pop("author", None)
    r_data = data.pop("reviewer", None)
    u = models.AppUser(**data)
    db.add(u)
    db.flush()
    if a_data:
        areas = a_data.pop("areas", [])
        db.add(models.Author(author_id=u.user_id, **a_data))
        for a in areas:
            db.add(models.AuthorResearchArea(author_id=u.user_id, area_label=a))
    if r_data:
        areas = r_data.pop("areas", [])
        db.add(models.Reviewer(reviewer_id=u.user_id, **r_data))
        for a in areas:
            db.add(models.ReviewerExpertise(reviewer_id=u.user_id, area_label=a))
    return save(db, u)

@app.put("/users/{user_id}")
def update_user(user_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    u = db.query(models.AppUser).filter_by(user_id=user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    has_author = "author" in data
    a_data = data.pop("author", None)
    has_reviewer = "reviewer" in data
    r_data = data.pop("reviewer", None)

    for k, v in data.items():
        setattr(u, k, v)

    if has_author:
        existing_author = db.query(models.Author).filter_by(author_id=user_id).first()
        if a_data is None:
            if existing_author:
                db.query(models.AuthorResearchArea).filter_by(author_id=user_id).delete()
                db.delete(existing_author)
        else:
            has_areas = "areas" in a_data
            areas = a_data.pop("areas", [])
            if existing_author:
                for k, v in a_data.items():
                    setattr(existing_author, k, v)
            else:
                db.add(models.Author(author_id=user_id, **a_data))
                db.flush()
            if has_areas:
                db.query(models.AuthorResearchArea).filter_by(author_id=user_id).delete()
                for a in areas:
                    db.add(models.AuthorResearchArea(author_id=user_id, area_label=a))

    if has_reviewer:
        existing_reviewer = db.query(models.Reviewer).filter_by(reviewer_id=user_id).first()
        if r_data is None:
            if existing_reviewer:
                db.query(models.ReviewerExpertise).filter_by(reviewer_id=user_id).delete()
                db.delete(existing_reviewer)
        else:
            has_areas = "areas" in r_data
            areas = r_data.pop("areas", [])
            if existing_reviewer:
                for k, v in r_data.items():
                    setattr(existing_reviewer, k, v)
            else:
                db.add(models.Reviewer(reviewer_id=user_id, **r_data))
                db.flush()
            if has_areas:
                db.query(models.ReviewerExpertise).filter_by(reviewer_id=user_id).delete()
                for a in areas:
                    db.add(models.ReviewerExpertise(reviewer_id=user_id, area_label=a))

    return save(db, u)

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    u = db.query(models.AppUser).filter_by(user_id=user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(u)
    save(db)
    return {"deleted": user_id}

@app.get("/papers")
def get_papers(db: Session = Depends(get_db)):
    return db.query(models.Paper).order_by(models.Paper.paper_id).all()

@app.post("/papers")
def create_paper(data: dict = Body(...), db: Session = Depends(get_db)):
    a = data.pop("authors", [])
    k = data.pop("keywords", [])
    v = data.pop("version", None)
    check_session(db, data.get("status", "submitted"), data["track_id"], data.get("session_id"))
    p = models.Paper(**data)
    db.add(p)
    db.flush()
    for au in a:
        db.add(models.PaperAuthor(paper_id=p.paper_id, **au))
    for kw in k:
        db.add(models.PaperKeyword(paper_id=p.paper_id, keyword=kw))
    if v:
        db.add(models.PaperVersion(paper_id=p.paper_id, uploaded_at=datetime.now(), **v))
    return save(db, p)

@app.put("/papers/{paper_id}")
def update_paper(paper_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    p = db.query(models.Paper).filter_by(paper_id=paper_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paper not found")

    has_authors = "authors" in data
    authors = data.pop("authors", [])
    has_keywords = "keywords" in data
    keywords = data.pop("keywords", [])
    v = data.pop("version", None)

    nw_status = data.get("status", p.status)
    nw_track = data.get("track_id", p.track_id)
    nw_session = data["session_id"] if "session_id" in data else (None if nw_status != "accepted" else p.session_id)
    check_session(db, nw_status, nw_track, nw_session)

    if has_authors:
        existing_reviewer_ids = {
            r.reviewer_id for r in db.query(models.Review).filter_by(paper_id=paper_id).all()
        }
        for au in authors:
            if au["author_id"] in existing_reviewer_ids:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot assign a reviewer of this paper as an author"
                )
        db.query(models.PaperAuthor).filter_by(paper_id=paper_id).delete()
        db.flush()
        for au in authors:
            db.add(models.PaperAuthor(paper_id=paper_id, **au))

    if has_keywords:
        db.query(models.PaperKeyword).filter_by(paper_id=paper_id).delete()
        db.flush()
        for kw in keywords:
            db.add(models.PaperKeyword(paper_id=paper_id, keyword=kw))

    if v:
        db.add(models.PaperVersion(paper_id=paper_id, uploaded_at=datetime.now(), **v))

    for k, val in data.items():
        setattr(p, k, val)
    p.session_id = nw_session
    return save(db, p)

@app.delete("/papers/{paper_id}")
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Paper).filter_by(paper_id=paper_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paper not found")
    db.delete(p)
    save(db)
    return {"deleted": paper_id}

@app.get("/reviews")
def get_reviews(db: Session = Depends(get_db)):
    return db.query(models.Review).order_by(models.Review.review_id).all()

@app.post("/reviews")
def create_review(data: dict = Body(...), db: Session = Depends(get_db)):
    check_self_review(db, data["paper_id"], data["reviewer_id"])
    r = models.Review(**data)
    db.add(r)
    return save(db, r)

@app.put("/reviews/{review_id}")
def update_review(review_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    r = db.query(models.Review).filter_by(review_id=review_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Review not found")
    nw_paper_id = data.get("paper_id", r.paper_id)
    nw_reviewer_id = data.get("reviewer_id", r.reviewer_id)
    check_self_review(db, nw_paper_id, nw_reviewer_id)
    for k, v in data.items():
        setattr(r, k, v)
    return save(db, r)

@app.delete("/reviews/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db)):
    r = db.query(models.Review).filter_by(review_id=review_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Review not found")
    db.delete(r)
    save(db)
    return {"deleted": review_id}

@app.get("/sessions")
def get_sessions(db: Session = Depends(get_db)):
    return db.query(models.ConferenceSession).order_by(models.ConferenceSession.session_id).all()

@app.post("/sessions")
def create_session(data: dict = Body(...), db: Session = Depends(get_db)):
    s = models.ConferenceSession(**data)
    db.add(s)
    return save(db, s)

@app.put("/sessions/{session_id}")
def update_session(session_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    s = db.query(models.ConferenceSession).filter_by(session_id=session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")

    if "conference_id" in data and data["conference_id"] != s.conference_id:
        assigned_papers = db.query(models.Paper).filter_by(session_id=session_id).all()
        for p in assigned_papers:
            t = db.query(models.Track).filter_by(track_id=p.track_id).first()
            if not t or t.conference_id != data["conference_id"]:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot change session conference while papers from another conference are assigned"
                )

    for k, v in data.items():
        setattr(s, k, v)
    return save(db, s)

@app.delete("/sessions/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    s = db.query(models.ConferenceSession).filter_by(session_id=session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(s)
    save(db)
    return {"deleted": session_id}
