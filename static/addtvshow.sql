-- 1. Breaking Bad
INSERT INTO Media (title, description, avg_rating) VALUES ('Breaking Bad', 'A high school chemistry teacher diagnosed with inoperable lung cancer turns to manufacturing and selling methamphetamine.', 9.50);
SET @id1 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id1, 2008, 2013, 5);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id1, 'Drama'), (@id1, 'Crime');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id1, 'S1E1: Pilot', 58),
(@id1, 'S1E2: Cat\'s in the Bag...', 48),
(@id1, 'S5E14: Ozymandias', 55);

-- 2. Stranger Things
INSERT INTO Media (title, description, avg_rating) VALUES ('Stranger Things', 'A small town uncovers a mystery involving secret experiments and terrifying supernatural forces.', 8.70);
SET @id2 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id2, 2016, NULL, 4);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id2, 'Sci-Fi'), (@id2, 'Horror');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id2, 'S1E1: Chapter One: The Vanishing of Will Byers', 48),
(@id2, 'S4E7: Chapter Seven: The Massacre at Hawkins Lab', 98);

-- 3. The Office
INSERT INTO Media (title, description, avg_rating) VALUES ('The Office', 'A mockumentary on a group of typical office workers at Dunder Mifflin in Scranton, Pennsylvania.', 8.90);
SET @id3 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id3, 2005, 2013, 9);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id3, 'Comedy');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id3, 'S1E1: Pilot', 22),
(@id3, 'S1E2: Diversity Day', 22),
(@id3, 'S2E1: The Dundies', 22);

-- 4. Game of Thrones
INSERT INTO Media (title, description, avg_rating) VALUES ('Game of Thrones', 'Nine noble families fight for control over the lands of Westeros, while an ancient enemy returns.', 9.20);
SET @id4 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id4, 2011, 2019, 8);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id4, 'Action'), (@id4, 'Adventure'), (@id4, 'Drama');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id4, 'S1E1: Winter Is Coming', 62),
(@id4, 'S6E9: Battle of the Bastards', 60);

-- 5. Friends
INSERT INTO Media (title, description, avg_rating) VALUES ('Friends', 'Follows the personal and professional lives of six twenty to thirty-something friends living in Manhattan.', 8.90);
SET @id5 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id5, 1994, 2004, 10);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id5, 'Comedy'), (@id5, 'Romance');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id5, 'S1E1: The One Where Monica Gets a Roommate', 22),
(@id5, 'S4E12: The One with the Embryos', 22);

-- 6. The Crown
INSERT INTO Media (title, description, avg_rating) VALUES ('The Crown', 'Follows the political rivalries and romance of Queen Elizabeth II\'s reign and the events that shaped the second half of the twentieth century.', 8.60);
SET @id6 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id6, 2016, 2023, 6);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id6, 'Biography'), (@id6, 'Drama'), (@id6, 'History');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id6, 'S1E1: Wolferton Splash', 57),
(@id6, 'S3E3: Aberfan', 60);

-- 7. Succession
INSERT INTO Media (title, description, avg_rating) VALUES ('Succession', 'The Roy family is known for controlling the biggest media and entertainment company in the world. However, their world changes when their father steps down.', 8.90);
SET @id7 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id7, 2018, 2023, 4);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id7, 'Drama');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id7, 'S1E1: Celebration', 60),
(@id7, 'S4E3: Connor\'s Wedding', 62);

-- 8. Sherlock
INSERT INTO Media (title, description, avg_rating) VALUES ('Sherlock', 'A modern update finds the famous sleuth and his doctor partner solving crime in 21st-century London.', 9.10);
SET @id8 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id8, 2010, 2017, 4);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id8, 'Crime'), (@id8, 'Drama'), (@id8, 'Mystery');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id8, 'S1E1: A Study in Pink', 88),
(@id8, 'S2E1: A Scandal in Belgravia', 89);

-- 9. The Mandalorian
INSERT INTO Media (title, description, avg_rating) VALUES ('The Mandalorian', 'The travels of a lone bounty hunter in the outer reaches of the galaxy, far from the authority of the New Republic.', 8.70);
SET @id9 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id9, 2019, NULL, 3);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id9, 'Action'), (@id9, 'Adventure'), (@id9, 'Sci-Fi');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id9, 'S1E1: Chapter 1: The Mandalorian', 39),
(@id9, 'S2E8: Chapter 16: The Rescue', 47);

-- 10. Better Call Saul
INSERT INTO Media (title, description, avg_rating) VALUES ('Better Call Saul', 'The trials and tribulations of criminal lawyer Jimmy McGill in the time leading up to his establishing his strip-mall law office in Albuquerque, New Mexico.', 9.00);
SET @id10 = LAST_INSERT_ID();
INSERT INTO TV_Shows (media_id, year_started, year_ended, number_of_seasons) VALUES (@id10, 2015, 2022, 6);
INSERT INTO Media_Genre (media_id, genre) VALUES (@id10, 'Crime'), (@id10, 'Drama');
INSERT INTO Episodes (tv_show_id, episode_name, runtime) VALUES 
(@id10, 'S1E1: Uno', 53),
(@id10, 'S3E5: Chicanery', 48),
(@id10, 'S6E7: Plan and Execution', 50);
