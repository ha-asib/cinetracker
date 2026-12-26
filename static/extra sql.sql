CREATE TABLE IF NOT EXISTS User_Episode (
    username VARCHAR(100) NOT NULL,
    episode_id INT NOT NULL,
    watched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rating DECIMAL(3,1) DEFAULT NULL,
    PRIMARY KEY (username, episode_id),
    CONSTRAINT fk_userep_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_userep_episode FOREIGN KEY (episode_id) REFERENCES Episodes(episode_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS List_Like (
    list_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (list_id, username),
    CONSTRAINT fk_listlike_list FOREIGN KEY (list_id) REFERENCES User_Lists(list_id) ON DELETE CASCADE,
    CONSTRAINT fk_listlike_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS List_Comment (
    comment_id INT AUTO_INCREMENT PRIMARY KEY,
    list_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_listcomment_list FOREIGN KEY (list_id) REFERENCES User_Lists(list_id) ON DELETE CASCADE,
    CONSTRAINT fk_listcomment_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;