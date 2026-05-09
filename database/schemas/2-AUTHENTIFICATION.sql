DROP TABLE IF EXISTS password_reset_tokens CASCADE;
DROP TABLE IF EXISTS user_sessions CASCADE;
DROP TABLE IF EXISTS user_roles CASCADE;
DROP TABLE IF EXISTS roles CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE roles (
 id SERIAL PRIMARY KEY,
 name VARCHAR(50) UNIQUE NOT NULL,
 description_fr VARCHAR(150),
 description_ar VARCHAR(150)
);

CREATE TABLE users (
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(100) NOT NULL,
 nom_ar VARCHAR(100),
 prenom_fr VARCHAR(100) NOT NULL,
 prenom_ar VARCHAR(100),
 email VARCHAR(150) UNIQUE NOT NULL,
 password_hash TEXT NOT NULL,
 tel VARCHAR(30),
 status BOOLEAN DEFAULT TRUE,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_sessions (
 id VARCHAR(36) PRIMARY KEY,
 user_id INT NOT NULL,
 refresh_token_hash VARCHAR(128) UNIQUE NOT NULL,
 refresh_token_expires_at TIMESTAMP NOT NULL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
 last_used_at TIMESTAMP,
 revoked_at TIMESTAMP,
 ip_address VARCHAR(64),
 user_agent TEXT,
 device_name VARCHAR(150),
 is_active BOOLEAN DEFAULT TRUE NOT NULL,

 CONSTRAINT fk_session_user
 FOREIGN KEY(user_id)
 REFERENCES users(id)
 ON DELETE CASCADE
);

CREATE INDEX idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX idx_user_sessions_is_active ON user_sessions(is_active);

CREATE TABLE password_reset_tokens (
 id VARCHAR(36) PRIMARY KEY,
 user_id INT NOT NULL,
 token_hash VARCHAR(128) UNIQUE NOT NULL,
 expires_at TIMESTAMP NOT NULL,
 used_at TIMESTAMP,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
 ip_address VARCHAR(64),

 CONSTRAINT fk_password_reset_user
 FOREIGN KEY(user_id)
 REFERENCES users(id)
 ON DELETE CASCADE
);

CREATE INDEX idx_password_reset_tokens_user_id ON password_reset_tokens(user_id);
CREATE INDEX idx_password_reset_tokens_expires_at ON password_reset_tokens(expires_at);

CREATE TABLE user_roles (
 user_id INT NOT NULL,
 role_id INT NOT NULL,

 PRIMARY KEY (user_id, role_id),

 CONSTRAINT fk_user
 FOREIGN KEY(user_id)
 REFERENCES users(id)
 ON DELETE CASCADE,

 CONSTRAINT fk_role
 FOREIGN KEY(role_id)
 REFERENCES roles(id)
 ON DELETE CASCADE
);

INSERT INTO roles(name,description_fr,description_ar) VALUES
('admin','Administrateur système','مدير النظام'),
('supervisor','Contrôleur','مراقب'),
('controleur','Contrôleur validation','مراقب التحقق'),
('agent','Agent recenseur','عون الإحصاء');

INSERT INTO users(
 nom_fr,
 nom_ar,
 prenom_fr,
 prenom_ar,
 email,
 password_hash,
 tel
)
VALUES
(
 'Admin',
 'المدير',
 'System',
 'النظام',
 'admin@agri.dz',
 '$pbkdf2-sha256$29000$7p0zRui99z7nXGtNCYFwjg$YhuSMvhbwDyKkp/AXQQ6z67..iBRiVD9CmBBwVebWBU', -- Admin123!Aa
 '0550000000'
);

UPDATE users
SET
 password_hash = CASE email
	 WHEN 'admin@agri.dz' THEN '$pbkdf2-sha256$29000$7p0zRui99z7nXGtNCYFwjg$YhuSMvhbwDyKkp/AXQQ6z67..iBRiVD9CmBBwVebWBU' -- Admin123!Aa
	 WHEN 'ali@agri.dz' THEN '$pbkdf2-sha256$29000$FKLU2vvfu9caA2BMifG.dw$NIA4k9IKelnq.4IGa4.FcSsupaQIiMTzCtyQQcksuX0' -- Ali123!Aa
	 WHEN 'karim@agri.dz' THEN '$pbkdf2-sha256$29000$JGQsRYgRwhgjpDQGwJiztg$ZDXG4WCfvyL/PKWfwoaAcBYcI04O8nqmZXiOiSUPHvo' -- Karim123!Aa
	 ELSE password_hash
 END,
 status = TRUE
WHERE email IN ('admin@agri.dz', 'ali@agri.dz', 'karim@agri.dz');

INSERT INTO user_roles(user_id,role_id)
VALUES (1,1);

INSERT INTO users(
 nom_fr, nom_ar,
 prenom_fr, prenom_ar,
 email, password_hash, tel
)
VALUES
('Benamar','بن عمر','Ali','علي','ali@agri.dz','$pbkdf2-sha256$29000$FKLU2vvfu9caA2BMifG.dw$NIA4k9IKelnq.4IGa4.FcSsupaQIiMTzCtyQQcksuX0','0551111111'), -- Ali123!Aa
('Brahimi','براهيمي','Karim','كريم','karim@agri.dz','$pbkdf2-sha256$29000$JGQsRYgRwhgjpDQGwJiztg$ZDXG4WCfvyL/PKWfwoaAcBYcI04O8nqmZXiOiSUPHvo','0552222222'); -- Karim123!Aa

INSERT INTO user_roles(user_id,role_id)
VALUES
(2,3),
(3,3);

CREATE OR REPLACE FUNCTION get_users(lang TEXT)
RETURNS TABLE(

 id INT,
 nom TEXT,
 prenom TEXT,
 email VARCHAR,
 role TEXT

)
LANGUAGE SQL
AS
$$

SELECT

u.id,

CASE WHEN lang='ar' THEN u.nom_ar ELSE u.nom_fr END,
CASE WHEN lang='ar' THEN u.prenom_ar ELSE u.prenom_fr END,

u.email,

r.name

FROM users u
LEFT JOIN user_roles ur ON ur.user_id=u.id
LEFT JOIN roles r ON r.id=ur.role_id

ORDER BY u.id;

$$;

SELECT * FROM get_users('ar');