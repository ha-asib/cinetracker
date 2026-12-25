
-- 1. Inception
INSERT INTO Media (title, description)
SELECT 'Inception', 'A skilled thief who steals secrets from people''s dreams is offered a chance at redemption: plant an idea in a target''s mind instead.' FROM DUAL
-- from dual lets us use select to produce values which are not in the table 
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Inception');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 148, 'Christopher Nolan' FROM Media m
WHERE m.title = 'Inception'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 2. Your Name
INSERT INTO Media (title, description)
SELECT 'Your Name', 'Two teenagers, a country girl and a Tokyo boy, mysteriously begin swapping bodies and slowly build a bond across the distance.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Your Name');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 106, 'Makoto Shinkai' FROM Media m
WHERE m.title = 'Your Name'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 3. A Silent Voice
INSERT INTO Media (title, description)
SELECT 'A Silent Voice', 'A former bully tries to make amends with the deaf classmate he tormented as a child, while facing his own guilt.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'A Silent Voice');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 130, 'Naoko Yamada' FROM Media m
WHERE m.title = 'A Silent Voice'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 4. Call Me by Your Name
INSERT INTO Media (title, description)
SELECT 'Call Me by Your Name', 'In 1980s Italy, a teenager and a visiting graduate student share an intense, life-changing summer romance.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Call Me by Your Name');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 132, 'Luca Guadagnino' FROM Media m
WHERE m.title = 'Call Me by Your Name'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 5. The Social Network
INSERT INTO Media (title, description)
SELECT 'The Social Network', 'The story of how a Harvard student built Facebook, and the friendships and lawsuits that followed.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'The Social Network');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 120, 'David Fincher' FROM Media m
WHERE m.title = 'The Social Network'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 6. Parasite
INSERT INTO Media (title, description)
SELECT 'Parasite', 'A struggling family schemes its way into the lives of a wealthy household, with consequences nobody saw coming.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Parasite');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 132, 'Bong Joon-ho' FROM Media m
WHERE m.title = 'Parasite'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 7. Top Gun
INSERT INTO Media (title, description)
SELECT 'Top Gun', 'A talented but reckless naval aviator competes at an elite flight school while falling for his instructor.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Top Gun');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 110, 'Tony Scott' FROM Media m
WHERE m.title = 'Top Gun'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 8. The Batman
INSERT INTO Media (title, description)
SELECT 'The Batman', 'In his second year as Gotham''s vigilante, Batman hunts a serial killer targeting the city''s elite and uncovers corruption tied to his own family''s past.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'The Batman');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 176, 'Matt Reeves' FROM Media m
WHERE m.title = 'The Batman'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 9. Chungking Express
INSERT INTO Media (title, description)
SELECT 'Chungking Express', 'Two lovelorn Hong Kong policemen cross paths with unusual women in a pair of stories about longing and missed chances.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Chungking Express');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 102, 'Wong Kar-wai' FROM Media m
WHERE m.title = 'Chungking Express'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);

-- 10. Before Sunset
INSERT INTO Media (title, description)
SELECT 'Before Sunset', 'Nine years after one night in Vienna, two people meet again in Paris and have one afternoon to talk before a flight.' FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM Media WHERE title = 'Before Sunset');
INSERT INTO Movies (media_id, runtime, director_name)
SELECT m.media_id, 80, 'Richard Linklater' FROM Media m
WHERE m.title = 'Before Sunset'
AND NOT EXISTS (SELECT 1 FROM Movies mv WHERE mv.media_id = m.media_id);