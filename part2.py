import os
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:admin123@localhost:5432/conference_db"
)

engine = create_engine(DB_URL)

TABLES = [
    "app_user", "author", "author_research_area", "reviewer", "reviewer_expertise",
    "conference", "conference_host", "conference_reviewer", "track", "conference_session",
    "paper", "paper_keyword", "paper_author", "paper_version", "review"
]

#TASK 1 Create Statements
print("TASK 1: CREATE STATEMENTS")

with open("schema.sql", "r", encoding="utf-8") as f:
    schema = f.read()

print(schema)

with engine.begin() as c:
    c.execute(text(schema))

print("TABLES ARE CREATED")

#TASK 2 INSERT STATEMENTS
print("TASK 2: INSERT STATEMENTS")
with open("seed.sql", "r", encoding="utf-8") as f:
    seed = f.read()

print(seed)

with engine.begin() as c:
    c.execute(text(seed))
    print("NUMBER OF ROWS:\n")
    for t in TABLES:
        cnt = c.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
        print(f"{t.upper()}: {cnt}")

#TASK 3 UPDATE STATEMENTS
print("TASK 3: UPDATE STATEMENTS")
#TASK 3.1
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT user_id, email, phone_number
        FROM app_user
        WHERE email = :email
    """
    update_sql = """
        UPDATE app_user
        SET phone_number = :nw_phone
        WHERE email = :email
    """
    p = {
        "email": "arman.armanov@example.com",
        "nw_phone": "+77773414141"
    }
    print("TASK 3.1")
    print("SQL:\n", select_sql.strip())
    print("RESULT BEFORE:\n", c.execute(text(select_sql), {"email": p["email"]}).fetchall())
    print("SQL UPDATE:\n", update_sql.strip())
    print("PARAMETERS:", p)
    c.execute(text(update_sql), p)
    print("RESULTS AFTER:\n", c.execute(text(select_sql), {"email" : p["email"]}).fetchall())
    t.rollback()
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT conference_id, city, review_deadline
        FROM conference
        ORDER BY conference_id
    """
    update_sql = """
        UPDATE conference
        SET review_deadline = review_deadline + CASE
        WHEN city = :city THEN (:astana)
        ELSE (:other)
        END
    """
    p = {
        "city": "Astana",
        "astana": 7,
        "other": 3
    }
    print("TASK 3.2")
    print("SQL:\n", select_sql.strip())
    print("RESULT BEFORE\n:", c.execute(text(select_sql)).fetchall())
    print("UPDATE SQL:\n", update_sql.strip())
    print("PARAMETERS:", p)
    c.execute(text(update_sql), p)
    print("RESULTS AFTER:\n", c.execute(text(select_sql)).fetchall())
    t.rollback()

#TASK 4 DELETE STATEMENTS
print("TASK 4: DELETE STATEMENTS")
#TASK 4.1
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT p.paper_id, p.status
        FROM paper p
        JOIN paper_author pa ON p.paper_id = pa.paper_id
        JOIN app_user u ON pa.author_id = u.user_id
        WHERE u.email = :email
            AND pa.is_corresponding = TRUE
            AND p.status = :status
    """
    delete_sql = """
        DELETE FROM paper
        WHERE paper_id IN (
            SELECT p.paper_id
            FROM paper p
            JOIN paper_author pa ON p.paper_id = pa.paper_id
            JOIN app_user u ON pa.author_id = u.user_id
            WHERE u.email = :email
              AND pa.is_corresponding = TRUE
              AND p.status = :status
        )
    """
    p = {
        "email": "amina.aminova@example.com",
        "status": "withdrawn"  
    }
    print("TASK 4.1")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULTS BEFORE:", c.execute(text(select_sql), p).fetchall())
    print("DELETE SQL:\n", delete_sql.strip())
    c.execute(text(delete_sql), p)
    print("RESULTS AFTER:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 4.2
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT cs.session_id, c.city
        FROM conference_session cs
        JOIN conference c ON cs.conference_id = c.conference_id
        WHERE c.city = :city
            AND NOT EXISTS(
                SELECT 1 FROM paper p WHERE p.session_id = cs.session_id
            )
    """
    delete_sql = """
        DELETE FROM conference_session cs
        USING conference c
        WHERE cs.conference_id = c.conference_id
            AND c.city = :city
            AND NOT EXISTS (
                SELECT 1 FROM paper p WHERE p.session_id = cs.session_id
            )
    """
    p = {
        "city": "Astana"
    }
    print("TASK 4.2")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULTS BEFORE:", c.execute(text(select_sql), p).fetchall())
    print("DELETE SQL:\n", delete_sql.strip())
    c.execute(text(delete_sql), p)
    print("RESULTS AFTER:", c.execute(text(select_sql), p).fetchall())
    t.rollback()

#TASK 5 SIMPLE QUERIES
print("TASK 5: SIMPLE QUERIES")
#TASK 5.1
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT
            p.paper_id, 
            p.title,
            u.given_name || ' ' || u.surname AS full_name,
            u.email,
            t.name,
            conf.conference_id,
            conf.acronym
        FROM paper p
        JOIN paper_author pa ON p.paper_id = pa.paper_id AND pa.is_corresponding = TRUE
        JOIN app_user u ON pa.author_id = u.user_id
        JOIN track t ON p.track_id = t.track_id
        JOIN conference conf ON t.conference_id = conf.conference_id
        WHERE p.status = :status
        ORDER BY p.paper_id  
    """
    p = {
        "status": "accepted"
    }
    print("TASK 5.1")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULT:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 5.2
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT paper_id, title
        FROM paper
        WHERE abstract ILIKE :phrase
        ORDER by paper_id
    """
    p = {
        "phrase": "%machine learning%"
    }
    print("TASK 5.2")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULT:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 5.3
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT version_no, file_location, uploaded_at
        FROM paper_version
        WHERE paper_id = :paper_id
        ORDER BY version_no DESC
    """
    p = {
        "paper_id": 1
    }
    print("TASK 5.3")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULT:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 5.4
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT DISTINCT
            u.user_id,
            u.given_name || ' ' || u.surname AS full_name,
            u.email
        FROM conference_reviewer cr
        JOIN reviewer r ON cr.reviewer_id = r.reviewer_id
        JOIN app_user u ON r.reviewer_id = u.user_id
        JOIN reviewer_expertise re ON r.reviewer_id = re.reviewer_id
        WHERE cr.conference_id = :conference_id
            AND re.area_label = :expertise
            AND r.years_experience >= :mn_years
        ORDER BY u.user_id
    """
    p = {
        "conference_id": 1,
        "expertise": "Databases",
        "mn_years": 3
    }
    print("TASK 5.4")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULTS:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 6 COMPLEX QUERIES
print("TASK 6: COMPLEX QUERIES")
#TASK 6.1
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT 
            t.track_id,
            t.name,
            t.conference_id,
            COUNT(DISTINCT p.paper_id) AS paper_count,
            COUNT(DISTINCT pa.author_id) AS author_count
        FROM track t
        LEFT JOIN paper p ON t.track_id = p.track_id
        LEFT JOIN paper_author pa ON p.paper_id = pa.paper_id
        GROUP BY t.track_id, t.name, t.conference_id
        ORDER BY t.track_id
    """
    print("TASK 6.1")
    print("SQL:\n", select_sql.strip())
    print("RESULT:\n", c.execute(text(select_sql)).fetchall())
    t.rollback()
#TASK 6.2
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT
            r.reviewer_id,
            u.given_name || ' ' || u.surname AS full_name,
            COUNT(rev.review_id),
            ROUND(AVG(rev.overall_score), 2)
        FROM reviewer r
        JOIN app_user u ON r.reviewer_id = u.user_id
        LEFT JOIN review rev ON r.reviewer_id = rev.reviewer_id
        GROUP BY r.reviewer_id, u.given_name, u.surname
        ORDER BY r.reviewer_id
    """
    print("TASK 6.2")
    print("SQL:\n", select_sql.strip())
    print("RESULT:\n", c.execute(text(select_sql)).fetchall())
    t.rollback()
#TASK 6.3
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT
            conf.conference_id,
            conf.acronym,
            COUNT(DISTINCT p.paper_id),
            COUNT(DISTINCT p.paper_id) FILTER(WHERE p.status = :accepted),
            ROUND(AVG(rev.overall_score), 2) 
        FROM conference conf
        LEFT JOIN track t ON conf.conference_id = t.conference_id
        LEFT JOIN paper p ON t.track_id = p.track_id
        LEFT JOIN review rev ON p.paper_id = rev.paper_id
        GROUP BY conf.conference_id, conf.acronym
        ORDER BY conf.conference_id
    """
    p = {
        "accepted": "accepted"
    }
    print("TASK 6.3")
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULT:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 6.4
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        WITH reviewer_counts AS (
            SELECT 
                r.reviewer_id,
                u.given_name || ' ' || u.surname as full_name,
                COUNT(rev.review_id) AS review_count
            FROM reviewer r
            JOIN app_user u ON r.reviewer_id = u.user_id
            LEFT JOIN review rev ON r.reviewer_id = rev.reviewer_id
            GROUP BY r.reviewer_id, u.given_name, u.surname
        )
        SELECT
            reviewer_id,
            full_name,
            review_count,
            ROUND((SELECT AVG(review_count) FROM reviewer_counts), 2)
        FROM reviewer_counts
        WHERE review_count > (SELECT AVG(review_count) FROM reviewer_counts)
    """
    print("TASK 6.4")
    print("SQL:\n", select_sql.strip())
    print("RESULT:\n", c.execute(text(select_sql)).fetchall())
    t.rollback()
#TASK 7 QUERY WITH A DERIVED ATTRIBUTE
print("TASK 7: QUERY WITH A DERIVED ATTRIBUTE")
#TASK 7.1
with engine.connect() as c:
    t = c.begin()
    select_sql = """
        SELECT
            conf.conference_id,
            conf.acronym,
            COUNT(p.paper_id) FILTER(WHERE p.status = :accepted),
            COUNT(p.paper_id) FILTER(WHERE p.status = :rejected),
            ROUND(
                100.0 * COUNT(p.paper_id) FILTER(WHERE p.status = :accepted)
                / NULLIF(COUNT(p.paper_id) FILTER(WHERE p.status IN (:accepted, :rejected)), 0),
                2
            )
        FROM conference conf
        LEFT JOIN track t ON conf.conference_id = t.conference_id
        LEFT JOIN paper p ON t.track_id = p.track_id
        GROUP BY conf.conference_id, conf.acronym
        ORDER BY conf.conference_id
    """
    p = {
        "accepted": "accepted",
        "rejected": "rejected"
    }
    print("SQL:\n", select_sql.strip())
    print("PARAMETERS:", p)
    print("RESULT:\n", c.execute(text(select_sql), p).fetchall())
    t.rollback()
#TASK 8 VIEW OPERATION
print("TASK 8: VIEW OPERATION")
view_sql = """
    CREATE OR REPLACE VIEW accepted_paper_schedule AS
    SELECT
        p.paper_id,
        p.title AS paper_title,
        conf.conference_id,
        conf.acronym,
        t.name,
        cs.session_id,
        cs.title AS session_title,
        cs.session_date,
        cs.start_time,
        cs.end_time,
        cs.room_label,
        chair_u.given_name || ' ' || chair_u.surname AS chair_full_name,
        auth_u.given_name || ' ' || auth_u.surname AS auth_full_name,
        auth_u.email 
    FROM paper p
    JOIN conference_session cs ON p.session_id = cs.session_id
    JOIN track t ON p.track_id = t.track_id
    JOIN conference conf ON t.conference_id = conf.conference_id
    JOIN app_user chair_u ON cs.chair_id = chair_u.user_id
    JOIN paper_author pa ON p.paper_id = pa.paper_id AND pa.is_corresponding = TRUE
    JOIN app_user auth_u ON pa.author_id = auth_u.user_id
    WHERE p.status = 'accepted'
"""
select_sql = """
    SELECT * 
    FROM accepted_paper_schedule
    ORDER BY conference_id, session_date, start_time, session_id, paper_id
"""
with engine.begin() as c:
    print("VIEW SQL:\n", view_sql.strip())
    c.execute(text(view_sql))
    print("SELECT SQL:\n", select_sql.strip())
    print("RESULT:\n", c.execute(text(select_sql)).fetchall())