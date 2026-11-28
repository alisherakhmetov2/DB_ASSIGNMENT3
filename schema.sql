DROP TABLE IF EXISTS
	APP_USER, AUTHOR, AUTHOR_RESEARCH_AREA, REVIEWER, REVIEWER_EXPERTISE,
	CONFERENCE, CONFERENCE_HOST, CONFERENCE_REVIEWER, TRACK, CONFERENCE_SESSION,
	PAPER, PAPER_KEYWORD, PAPER_AUTHOR, PAPER_VERSION, REVIEW CASCADE;

CREATE TABLE APP_USER(
	user_id SERIAL PRIMARY KEY,
	given_name TEXT NOT NULL, 
	surname TEXT NOT NULL,
	email TEXT NOT NULL UNIQUE,
	affiliation TEXT NOT NULL,
	country TEXT NOT NULL,
	phone_number TEXT NOT NULL
);
CREATE TABLE CONFERENCE(
	conference_id SERIAL PRIMARY KEY,
	name TEXT NOT NULL,
	acronym TEXT NOT NULL,
	description TEXT NOT NULL,
	city TEXT NOT NULL,
	country TEXT NOT NULL,
	start_date DATE NOT NULL,
	end_date DATE NOT NULL,
	submission_deadline DATE NOT NULL,
	review_deadline DATE NOT NULL,
	CHECK (end_date >= start_date)
);
CREATE TABLE AUTHOR(
	author_id INT PRIMARY KEY,
	orcid TEXT,
	FOREIGN KEY (author_id) REFERENCES APP_USER(user_id)
);
CREATE TABLE REVIEWER(
	reviewer_id INT PRIMARY KEY,
	years_experience INT NOT NULL,
	FOREIGN KEY (reviewer_id) REFERENCES APP_USER(user_id),
	CHECK (years_experience >= 0)
);
CREATE TABLE CONFERENCE_HOST(
	conference_id INT NOT NULL,
	host_name TEXT NOT NULL,
	PRIMARY KEY (conference_id, host_name),
	FOREIGN KEY (conference_id) REFERENCES CONFERENCE(conference_id) ON DELETE CASCADE
);
CREATE TABLE CONFERENCE_REVIEWER(
	conference_id INT NOT NULL,
	reviewer_id INT NOT NULL,
	PRIMARY KEY (conference_id, reviewer_id),
	FOREIGN KEY (conference_id) REFERENCES CONFERENCE(conference_id) ON DELETE CASCADE,
	FOREIGN KEY (reviewer_id) REFERENCES REVIEWER(reviewer_id)
);
CREATE TABLE AUTHOR_RESEARCH_AREA(
	author_id INT NOT NULL,
	area_label TEXT NOT NULL,
	PRIMARY KEY (author_id, area_label),
	FOREIGN KEY (author_id) REFERENCES AUTHOR(author_id) ON DELETE CASCADE
);
CREATE TABLE REVIEWER_EXPERTISE(
	reviewer_id INT NOT NULL,
	area_label TEXT NOT NULL,
	PRIMARY KEY (reviewer_id, area_label),
	FOREIGN KEY (reviewer_id) REFERENCES REVIEWER(reviewer_id) ON DELETE CASCADE
);
CREATE TABLE TRACK(
	track_id SERIAL PRIMARY KEY,
	conference_id INT NOT NULL,
	name TEXT NOT NULL,
	description TEXT NOT NULL,
	research_area TEXT NOT NULL,
	coordinator_id INT NOT NULL,
	FOREIGN KEY (conference_id) REFERENCES CONFERENCE(conference_id) ON DELETE CASCADE,
	FOREIGN KEY (coordinator_id) REFERENCES REVIEWER(reviewer_id) 
);
CREATE TABLE CONFERENCE_SESSION(
	session_id SERIAL PRIMARY KEY,
	conference_id INT NOT NULL,
	title TEXT NOT NULL,
	session_date DATE NOT NULL,
	start_time TIME NOT NULL,
	end_time TIME NOT NULL,
	room_label TEXT NOT NULL,
	chair_id INT NOT NULL,
	FOREIGN KEY (conference_id) REFERENCES CONFERENCE(conference_id) ON DELETE CASCADE,
	FOREIGN KEY (chair_id) REFERENCES REVIEWER(reviewer_id),
	CHECK (end_time > start_time)
);
CREATE TABLE PAPER(
	paper_id SERIAL PRIMARY KEY,
	track_id INT NOT NULL,
	title TEXT NOT NULL,
	abstract TEXT NOT NULL,
	submission_date DATE NOT NULL,
	status TEXT NOT NULL,
	session_id INT,
	FOREIGN KEY (track_id) REFERENCES TRACK(track_id),
	FOREIGN KEY (session_id) REFERENCES CONFERENCE_SESSION(session_id) ON DELETE SET NULL,
	CHECK (status IN ('submitted', 'under review', 'accepted', 'rejected', 'withdrawn'))
);
CREATE TABLE PAPER_KEYWORD(
	paper_id INT NOT NULL,
	keyword TEXT NOT NULL,
	PRIMARY KEY (paper_id, keyword),
	FOREIGN KEY (paper_id) REFERENCES PAPER(paper_id) ON DELETE CASCADE
);
CREATE TABLE PAPER_AUTHOR(
	paper_id INT NOT NULL,
	author_id INT NOT NULL,
	author_position INT NOT NULL,
	is_corresponding BOOLEAN NOT NULL,
	PRIMARY KEY (paper_id, author_id),
	FOREIGN KEY (paper_id) REFERENCES PAPER(paper_id) ON DELETE CASCADE,
	FOREIGN KEY (author_id) REFERENCES AUTHOR(author_id),
	UNIQUE (paper_id, author_position),
	CHECK (author_position > 0)
);
CREATE TABLE PAPER_VERSION(
	paper_id INT NOT NULL,
	version_no INT NOT NULL,
	file_location TEXT NOT NULL,
	uploaded_at TIMESTAMP NOT NULL,
	change_note TEXT,
	PRIMARY KEY (paper_id, version_no),
	FOREIGN KEY (paper_id) REFERENCES PAPER(paper_id) ON DELETE CASCADE,
	CHECK (version_no > 0)
);
CREATE TABLE REVIEW(
	review_id SERIAL PRIMARY KEY,
	paper_id INT NOT NULL,
	reviewer_id INT NOT NULL,
	overall_score INT NOT NULL,
	recommendation TEXT NOT NULL,
	comments_for_authors TEXT NOT NULL,
	confidential_comments TEXT,
	review_submission_date DATE NOT NULL,
	FOREIGN KEY (paper_id) REFERENCES PAPER(paper_id) ON DELETE CASCADE,
	FOREIGN KEY (reviewer_id) REFERENCES REVIEWER(reviewer_id),
	UNIQUE (paper_id, reviewer_id),
	CHECK (overall_score BETWEEN 1 AND 5),
	CHECK (recommendation IN ('accept', 'reject'))
);