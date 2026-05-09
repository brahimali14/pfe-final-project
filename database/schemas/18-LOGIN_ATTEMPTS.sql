-- User Login Attempt Tracking Table
-- Records successful and failed login attempts for audit and security monitoring

CREATE TABLE IF NOT EXISTS user_login_attempts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,  -- NULL for failed logins where user was not found
    email VARCHAR(255) NOT NULL,  -- Email attempted in login
    role_name VARCHAR(100),  -- Role of user (for successful logins)
    login_status VARCHAR(50) NOT NULL,  -- 'success', 'failed_password', 'failed_user_not_found', 'failed_account_locked'
    ip_address VARCHAR(64),
    user_agent TEXT,
    device_name VARCHAR(255),
    attempt_reason VARCHAR(255),  -- e.g. "Invalid password", "User account inactive"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Indexes for efficient filtering
CREATE INDEX idx_login_attempts_user_id ON user_login_attempts(user_id);
CREATE INDEX idx_login_attempts_email ON user_login_attempts(email);
CREATE INDEX idx_login_attempts_status ON user_login_attempts(login_status);
CREATE INDEX idx_login_attempts_created_at ON user_login_attempts(created_at);
CREATE INDEX idx_login_attempts_ip_address ON user_login_attempts(ip_address);
