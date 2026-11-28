INSERT INTO APP_USER (given_name, surname, email, affiliation, country, phone_number) VALUES
('Arman', 'Armanov', 'arman.armanov@example.com', 'NU', 'KZ', '+7'),
('Amina', 'Aminova', 'amina.aminova@example.com', 'NU', 'KZ', '+7'),
('Alisher', 'Akhmetov', 'a@example.com', 'NU', 'KZ', '+7'),
('Men', 'Menov', 'b@example.com', 'test', 'test', '+7'),
('Sen', 'Senov', 'c@example.com', 'test', 'test', '+7'),
('Biz', 'Bizov', 'd@example.com', 'test', 'test', '+7'),
('Ok', 'Okay', 'e@example.com', 'test', 'test', '+7'),
('Hi', 'Bye', 'f@example.com', 'test', 'test', '+7'),
('Cup', 'Cake', 'g@example.com', 'test', 'test', '+7'),
('Bot', 'Tle', 'h@example.com', 'test', 'test', '+7');

INSERT INTO AUTHOR (author_id, orcid) VALUES
(2, NULL),
(3, NULL),
(4, NULL);

INSERT INTO AUTHOR_RESEARCH_AREA(author_id, area_label) VALUES
(2, 'Databases'),
(2, 'Cloud Computing'),
(3, 'Machine learning'),
(4, 'Natural Language Processing');

INSERT INTO REVIEWER (reviewer_id, years_experience) VALUES
(1, 7),
(2, 10),
(3, 8),
(5, 3),
(6, 3),
(7, 3),
(8, 3),
(9, 3),
(10, 3);

INSERT INTO REVIEWER_EXPERTISE (reviewer_id, area_label) VALUES
(1, 'Everything'),
(2, 'Databases'),
(2, 'Cloud Computing'),
(3, 'Machine Learning'),
(5, 'Computer Vision'),
(6, 'Computer Vision'),
(7, 'Computer Vision'),
(8, 'Computer Vision'),
(9, 'Computer Vision'),
(10, 'Computer Vision');

INSERT INTO CONFERENCE (name, acronym, description, city, country, start_date, end_date, submission_deadline, review_deadline) VALUES
('KZ Conference', 'KZC', 'nope', 'Astana', 'Kazakhstan', '2026-10-15', '2026-10-17', '2026-08-01', '2026-09-01'),
('World Conference', 'WC', 'nope', 'Almaty', 'Kazakhstan', '2026-11-10', '2026-11-12', '2026-08-20', '2026-09-20');

INSERT INTO CONFERENCE_HOST (conference_id, host_name) VALUES
(1, 'Nazarbayev Universty'),
(2, 'KBTU');

INSERT INTO CONFERENCE_REVIEWER (conference_id, reviewer_id) VALUES 
(1, 5),
(1, 1),
(1, 2),
(1, 3),
(1, 6),
(2, 7),
(2, 8);

INSERT INTO TRACK (conference_id, name, description, research_area, coordinator_id) VALUES
(1, 'Ok', 'nope', 'nope', 1),
(1, 'Aha', 'nope', 'nope', 5),
(2, 'Okay', 'nope', 'nope', 8);

INSERT INTO CONFERENCE_SESSION (conference_id, title, session_date, start_time, end_time, room_label, chair_id) VALUES
(1, 'A',   '2026-10-15', '09:00', '11:00', 'A', 1),
(1, 'B',     '2026-10-16', '14:00', '16:00', 'B', 5),
(2, 'C',   '2026-11-10', '10:00', '12:00', 'C', 7);

INSERT INTO PAPER (track_id, title, abstract, submission_date, status, session_id) VALUES
(1, 'A', 'Machine Learning', '2026-07-10', 'accepted', 1),
(1, 'A', 'B', '2026-07-11', 'accepted', 1),
(1, 'A', 'B', '2026-07-12', 'accepted', NULL),
(1, 'A', 'B', '2026-07-13', 'rejected', NULL),
(1, 'A', 'B', '2026-07-14', 'rejected', NULL),
(1, 'A', 'Machine Learning', '2026-07-15', 'under review', NULL),
(1, 'A', 'B', '2026-07-16', 'under review', NULL),
(1, 'A', 'B', '2026-07-17', 'submitted', NULL),
(1, 'A', 'B', '2026-07-18', 'withdrawn', NULL),
(1, 'A', 'B', '2026-07-19', 'withdrawn', NULL);

INSERT INTO PAPER_KEYWORD (paper_id, keyword) VALUES
(1, 'Hello'),
(1, 'Bye'),
(2, 'Nope'),
(3, 'Okay'),
(4, 'Aha'),
(5, 'Oh'),
(6, 'Fine'),
(7, 'Lets go'),
(8, 'Thanks'),
(9, 'Here you go'),
(10, 'Kk');

INSERT INTO PAPER_AUTHOR (paper_id, author_id, author_position, is_corresponding) VALUES
(1,  4, 1, TRUE),
(1,  2, 2, FALSE),
(2,  3, 1, TRUE),
(2,  4, 2, FALSE),
(3,  4, 1, TRUE),
(4,  3, 1, TRUE),
(5,  4, 1, TRUE),
(6,  2, 1, TRUE),
(6,  3, 2, FALSE),
(7,  4, 1, TRUE),
(8,  3, 1, TRUE),
(9,  2, 1, TRUE),
(9,  4, 2, FALSE),
(10, 2, 1, TRUE);

INSERT INTO PAPER_VERSION (paper_id, version_no, file_location, uploaded_at, change_note) VALUES
(1,  1, '1', '2026-07-10 10:00', 'Ok'),
(1,  2, '2', '2026-07-20 12:30', 'Ok'),
(1,  4, '3', '2026-09-05 15:45', 'Ok'),
(2,  1, '4', '2026-07-11 11:00', 'Ok'),
(3,  1, '5', '2026-07-12 09:15', 'Ok'),
(4,  1, '6', '2026-07-13 14:20', 'Ok'),
(5,  1, '7', '2026-07-14 16:00', 'Ok'),
(6,  1, '8', '2026-07-15 08:45', 'Ok'),
(7,  1, '9', '2026-07-16 17:10', 'Ok'),
(8,  1, '10', '2026-07-17 13:00', 'Ok'),
(9,  1, '11', '2026-07-18 10:30', 'Ok'),
(10, 1, '12','2026-07-19 11:50', 'Ok');

INSERT INTO REVIEW (paper_id, reviewer_id, overall_score, recommendation, comments_for_authors, confidential_comments, review_submission_date) VALUES
(1,  1, 5, 'accept', 'Good', 'Fine', '2026-08-15'),
(1,  5, 4, 'accept', 'No', NULL, '2026-08-16'),
(2,  1, 5, 'accept', 'Try better', 'Nope', '2026-08-17'),
(2,  6, 4, 'accept', 'I dunno', NULL, '2026-08-18'),
(3,  5, 4, 'accept', 'Ok', NULL, '2026-08-19'),
(3,  7, 5, 'accept', 'Nice', 'Yes', '2026-08-20'),
(4,  1, 2, 'reject', 'Bad', NULL, '2026-08-21'),
(4,  2, 2, 'reject', 'Weak', 'No', '2026-08-22'),
(5,  5, 1, 'reject', 'Poor', NULL, '2026-08-23'),
(5,  7, 2, 'reject', 'Redo', NULL, '2026-08-24'),
(9,  6, 3, 'reject', 'Wait', NULL, '2026-08-25'),
(10, 3, 3, 'reject', 'Meh', NULL, '2026-08-26');






