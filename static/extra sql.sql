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

CREATE OR REPLACE VIEW User_Stats AS
SELECT 
    u.username,
    u.email,
    COUNT(DISTINCT CASE WHEN uw.status = 'finished' AND mov.media_id IS NOT NULL THEN uw.media_id END) AS films_watched_number,
    COUNT(DISTINCT completed_shows.tv_show_id) AS shows_watched_number
FROM User u
LEFT JOIN User_Watches uw ON u.username = uw.username
LEFT JOIN Movies mov ON uw.media_id = mov.media_id
LEFT JOIN (
    SELECT ue.username, e.tv_show_id
    FROM User_Episode ue
    JOIN Episodes e ON ue.episode_id = e.episode_id
    GROUP BY ue.username, e.tv_show_id
    HAVING COUNT(DISTINCT ue.episode_id) = (
        SELECT COUNT(*) 
        FROM Episodes e2 
        WHERE e2.tv_show_id = e.tv_show_id
    )
) completed_shows ON completed_shows.username = u.username
GROUP BY u.username, u.email;


CREATE TABLE IF NOT EXISTS List_Comment (
    comment_id INT AUTO_INCREMENT PRIMARY KEY,
    list_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_listcomment_list FOREIGN KEY (list_id) REFERENCES User_Lists(list_id) ON DELETE CASCADE,
    CONSTRAINT fk_listcomment_user FOREIGN KEY (username) REFERENCES User(username) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

