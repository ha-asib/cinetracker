-- MySQL Database Schema with User Authentication
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS Comments_On;
DROP TABLE IF EXISTS Episodes;
DROP TABLE IF EXISTS Log_Entry;
DROP TABLE IF EXISTS List_Items;
DROP TABLE IF EXISTS User_Lists;
DROP TABLE IF EXISTS User_Watches;
DROP TABLE IF EXISTS User_Follows;
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS Sings_In;
DROP TABLE IF EXISTS Singer;
DROP TABLE IF EXISTS Acts_In;
DROP TABLE IF EXISTS Actor;
DROP TABLE IF EXISTS TV_Shows;
DROP TABLE IF EXISTS Movies;
DROP TABLE IF EXISTS Media_Genre;
DROP TABLE IF EXISTS Media;
DROP TABLE IF EXISTS Director;
DROP VIEW IF EXISTS User_Stats;

SET FOREIGN_KEY_CHECKS = 1;

-- Director Table
CREATE TABLE Director (
    director_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Media Supertype Table
CREATE TABLE Media (
    media_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    trailer_link VARCHAR(500),
    avg_rating DECIMAL(3,2) CHECK (avg_rating >= 0.0 AND avg_rating <= 10.0),
    director_id INT,
    CONSTRAINT fk_media_director FOREIGN KEY (director_id) REFERENCES Director(director_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Genre Table
CREATE TABLE Media_Genre (
    media_id INT NOT NULL,
    genre VARCHAR(100) NOT NULL,
    PRIMARY KEY (media_id, genre),
    CONSTRAINT fk_genre_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Movies Table
CREATE TABLE Movies (
    media_id INT PRIMARY KEY,
    runtime INT CHECK (runtime > 0),
    cast TEXT,
    director_name VARCHAR(255),
    CONSTRAINT fk_movies_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- TV Shows Table
CREATE TABLE TV_Shows (
    media_id INT PRIMARY KEY,
    year_started INT CHECK (year_started >= 1880),
    year_ended INT CHECK (year_ended >= year_started OR year_ended IS NULL),
    number_of_seasons INT CHECK (number_of_seasons >= 1),
    CONSTRAINT fk_tvshows_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Actor Table
CREATE TABLE Actor (
    actor_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    biography TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Acts_In Table
CREATE TABLE Acts_In (
    actor_id INT NOT NULL,
    media_id INT NOT NULL,
    character_name VARCHAR(255),
    PRIMARY KEY (actor_id, media_id),
    CONSTRAINT fk_actsin_actor FOREIGN KEY (actor_id) REFERENCES Actor(actor_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_actsin_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Singer Table
CREATE TABLE Singer (
    singer_id INT AUTO_INCREMENT PRIMARY KEY,
    singer_name VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Sings_In Table
CREATE TABLE Sings_In (
    singer_id INT NOT NULL,
    movie_id INT NOT NULL,
    track_name VARCHAR(255) NOT NULL,
    PRIMARY KEY (singer_id, movie_id, track_name),
    CONSTRAINT fk_singsin_singer FOREIGN KEY (singer_id) REFERENCES Singer(singer_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_singsin_movie FOREIGN KEY (movie_id) REFERENCES Movies(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- User Table (With Password Hash & Salt for Authentication)
CREATE TABLE User (
    username VARCHAR(100) PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(64) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    movie_diary TEXT,
    tv_shows_diary TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- User Follows Table
CREATE TABLE User_Follows (
    follower_username VARCHAR(100) NOT NULL,
    following_username VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (follower_username, following_username),
    CONSTRAINT fk_follows_follower FOREIGN KEY (follower_username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_follows_following FOREIGN KEY (following_username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_no_self_follow CHECK (follower_username <> following_username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- User Watches Table
CREATE TABLE User_Watches (
    username VARCHAR(100) NOT NULL,
    media_id INT NOT NULL,
    status VARCHAR(50) DEFAULT 'watching' CHECK (status IN ('watching', 'finished', 'plan_to_watch')),
    user_id_link VARCHAR(500),
    PRIMARY KEY (username, media_id),
    CONSTRAINT fk_watches_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_watches_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- User Lists Table
CREATE TABLE User_Lists (
    list_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    list_name VARCHAR(255) NOT NULL,
    is_watchlist BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_lists_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- List Items Table
CREATE TABLE List_Items (
    list_id INT NOT NULL,
    media_id INT NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (list_id, media_id),
    CONSTRAINT fk_listitems_list FOREIGN KEY (list_id) REFERENCES User_Lists(list_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_listitems_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Log Entry Table
CREATE TABLE Log_Entry (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    media_id INT NOT NULL,
    rating DECIMAL(3,1) CHECK (rating >= 0.0 AND rating <= 10.0),
    review TEXT,
    movie_link VARCHAR(500),
    tv_show_link VARCHAR(500),
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_log_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_log_media FOREIGN KEY (media_id) REFERENCES Media(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Episodes Table
CREATE TABLE Episodes (
    episode_id INT AUTO_INCREMENT PRIMARY KEY,
    tv_show_id INT NOT NULL,
    episode_name VARCHAR(255) NOT NULL,
    runtime INT CHECK (runtime > 0),
    comments_summary TEXT,
    CONSTRAINT fk_episodes_tvshow FOREIGN KEY (tv_show_id) REFERENCES TV_Shows(media_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Comments_On Table
CREATE TABLE Comments_On (
    comment_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    episode_id INT NOT NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_comments_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_comments_episode FOREIGN KEY (episode_id) REFERENCES Episodes(episode_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- View for User Statistics
CREATE OR REPLACE VIEW User_Stats AS
SELECT 
    u.username,
    u.email,
    COUNT(DISTINCT CASE WHEN uw.status = 'finished' AND mov.media_id IS NOT NULL THEN uw.media_id END) AS films_watched_number,
    COUNT(DISTINCT CASE WHEN uw.status = 'finished' AND tv.media_id IS NOT NULL THEN uw.media_id END) AS shows_watched_number
FROM User u
LEFT JOIN User_Watches uw ON u.username = uw.username
LEFT JOIN Movies mov ON uw.media_id = mov.media_id
LEFT JOIN TV_Shows tv ON uw.media_id = tv.media_id
GROUP BY u.username, u.email;

\-- Feature 8: Episode Comments Table 
CREATE TABLE IF NOT EXISTS Episode_Comment (
    comment_id INT AUTO_INCREMENT PRIMARY KEY,
    episode_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_epcomment_episode FOREIGN KEY (episode_id) REFERENCES Episodes(episode_id) ON DELETE CASCADE,
    CONSTRAINT fk_epcomment_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    
     -- Feature 5: List Likes Table 
    CREATE TABLE IF NOT EXISTS List_Like (
        list_id INT NOT NULL,
        username VARCHAR(100) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (list_id, username),
        CONSTRAINT fk_listlike_list FOREIGN KEY (list_id) REFERENCES User_List(list_id) ON DELETE CASCADE,
        CONSTRAINT fk\_listlike\_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE 
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        
         -- Feature 5: List Comments Table 
        CREATE TABLE IF NOT EXISTS List_Comment (
            comment_id INT AUTO_INCREMENT PRIMARY KEY,
            list_id INT NOT NULL,
            username VARCHAR(100) NOT NULL,
            comment_text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_listcomment_list FOREIGN KEY (list_id) REFERENCES User_List(list_id) ON DELETE CASCADE,
            CONSTRAINT fk_listcomment_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
